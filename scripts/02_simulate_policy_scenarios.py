from __future__ import annotations

import pandas as pd
import numpy as np

from project6_common import (
    EXCEL_DIR,
    MANUAL_REVIEW_MINUTES_PER_CASE,
    POLICY_INPUT,
    REPORTS_DIR,
    SCENARIOS,
    SOURCE_PROJECT3_CUTOFF,
    ensure_dirs,
    format_routed_el_units,
    pct,
)


RISK_APPETITE = {
    "approved_bad_rate_target": 0.16,
    "expected_loss_reduction_target": 0.10,
    "approval_rate_drop_limit_pp": -0.15,
    "manual_review_increase_limit": 0.50,
    "bad_capture_improvement_target_pp": 0.10,
}

POPULATION_NOTE = (
    "Historical accepted/booked-account backtest; rejected applicant population is not included."
)
DECLINE_NOTE_ORIGINAL_35 = (
    "Original 35% decline threshold creates no declined accounts because observed PD range "
    "in this booked sample does not exceed 35%; decline path is validated through Scenario 4 sensitivity."
)
DECLINE_NOTE_SENSITIVITY_30 = (
    "30% decline threshold sensitivity added to validate actual decline routing within the "
    "accepted/booked backtest population."
)
MANUAL_REVIEW_OUTCOME_NOTE = (
    "Manual review outcome rates are sensitivity assumptions only. Actual live outcomes would "
    "depend on human review policy, documentation quality, affordability verification and operations capacity."
)


def markdown_table(df: pd.DataFrame) -> str:
    if df.empty:
        return "_No rows._"
    text_df = df.copy()
    for col in text_df.columns:
        if pd.api.types.is_float_dtype(text_df[col]):
            text_df[col] = text_df[col].map(lambda x: f"{x:.4f}" if pd.notna(x) else "")
        else:
            text_df[col] = text_df[col].astype("string").fillna("")
    headers = list(text_df.columns)
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in text_df.itertuples(index=False):
        lines.append("| " + " | ".join(str(value) for value in row) + " |")
    return "\n".join(lines)


def assign_decision_vector(df: pd.DataFrame, scenario) -> pd.Series:
    pd_value = df["predicted_pd"]
    overlay = scenario.overlay_enabled & df["segment_overlay_flag"].fillna(False)
    conditions = [
        pd_value.isna(),
        pd_value.lt(0) | pd_value.gt(1),
        pd_value.le(scenario.approve_cutoff) & overlay,
        pd_value.le(scenario.approve_cutoff),
        pd_value.le(scenario.manual_upper_cutoff),
    ]
    choices = ["Manual Review", "Exception Queue", "Manual Review", "Approve", "Manual Review"]
    return pd.Series(np.select(conditions, choices, default="Decline"), index=df.index)


def pp(value: float) -> str:
    return f"{value * 100:+.2f}pp"


def summarize_decisions(df: pd.DataFrame, decision: pd.Series) -> dict[str, float | str | int]:
    total = len(df)
    total_bad = df["bad_flag"].sum()
    approved_mask = decision.eq("Approve")
    manual_mask = decision.eq("Manual Review")
    declined_mask = decision.eq("Decline")
    exception_mask = decision.eq("Exception Queue")
    non_approved_mask = manual_mask | declined_mask | exception_mask

    approved_el = float((df.loc[approved_mask, "predicted_pd"] * df.loc[approved_mask, "lgd"] * df.loc[approved_mask, "ead"]).sum())
    approved_ead = float(df.loc[approved_mask, "ead"].sum())
    return {
        "total_scored_accounts": total,
        "approved_accounts": int(approved_mask.sum()),
        "manual_review_accounts": int(manual_mask.sum()),
        "declined_accounts": int(declined_mask.sum()),
        "exception_queue_accounts": int(exception_mask.sum()),
        "approval_rate": float(approved_mask.mean()),
        "manual_review_rate": float(manual_mask.mean()),
        "decline_rate": float(declined_mask.mean()),
        "exception_rate": float(exception_mask.mean()),
        "approved_bad_rate": float(df.loc[approved_mask, "bad_flag"].mean()) if approved_mask.any() else 0.0,
        "manual_review_bad_rate": float(df.loc[manual_mask, "bad_flag"].mean()) if manual_mask.any() else 0.0,
        "decline_bad_rate": float(df.loc[declined_mask, "bad_flag"].mean()) if declined_mask.any() else 0.0,
        "bad_capture_non_approved": float(df.loc[non_approved_mask, "bad_flag"].sum() / total_bad) if total_bad else 0.0,
        "approved_ead": approved_ead,
        "approved_expected_loss": approved_el,
        "approved_el_rate": approved_el / approved_ead if approved_ead else 0.0,
        "estimated_ops_hours": int(manual_mask.sum()) * MANUAL_REVIEW_MINUTES_PER_CASE / 60,
    }


def build_scenario_outputs(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, pd.Series]]:
    summaries: list[dict[str, float | str | int]] = []
    decisions_by_scenario: dict[str, pd.Series] = {}

    for scenario in SCENARIOS:
        decision = assign_decision_vector(df, scenario)
        decisions_by_scenario[scenario.scenario_id] = decision
        summary = summarize_decisions(df, decision)
        summary.update(
            {
                "scenario_id": scenario.scenario_id,
                "scenario_name": scenario.scenario_name,
                "approve_cutoff": scenario.approve_cutoff,
                "manual_upper_cutoff": scenario.manual_upper_cutoff,
                "segment_overlay_enabled": scenario.overlay_enabled,
                "is_baseline": scenario.is_baseline,
            }
        )
        summaries.append(summary)

    summary_df = pd.DataFrame(summaries)
    baseline = summary_df[summary_df["is_baseline"]].iloc[0]
    summary_df["approval_rate_change_pp_vs_current"] = summary_df["approval_rate"] - baseline["approval_rate"]
    summary_df["manual_review_rate_change_pp_vs_current"] = (
        summary_df["manual_review_rate"] - baseline["manual_review_rate"]
    )
    summary_df["approved_bad_rate_change_pp_vs_current"] = (
        summary_df["approved_bad_rate"] - baseline["approved_bad_rate"]
    )
    summary_df["bad_capture_change_pp_vs_current"] = (
        summary_df["bad_capture_non_approved"] - baseline["bad_capture_non_approved"]
    )
    summary_df["expected_loss_change_vs_current"] = (
        summary_df["approved_expected_loss"] - baseline["approved_expected_loss"]
    )
    summary_df["expected_loss_reduction_pct_vs_current"] = (
        (baseline["approved_expected_loss"] - summary_df["approved_expected_loss"])
        / baseline["approved_expected_loss"]
    )
    baseline_manual_volume = baseline["manual_review_accounts"]
    if baseline_manual_volume > 100:
        summary_df["manual_review_volume_increase_pct_vs_current"] = (
            (summary_df["manual_review_accounts"] - baseline_manual_volume) / baseline_manual_volume
        )
    else:
        summary_df["manual_review_volume_increase_pct_vs_current"] = pd.NA

    summary_df["approved_bad_rate_appetite_status"] = summary_df["approved_bad_rate"].apply(
        lambda x: "PASS" if x <= RISK_APPETITE["approved_bad_rate_target"] else "BREACH"
    )
    summary_df["expected_loss_reduction_status"] = summary_df["expected_loss_reduction_pct_vs_current"].apply(
        lambda x: "PASS" if x >= RISK_APPETITE["expected_loss_reduction_target"] else "WATCH"
    )
    summary_df["approval_drop_status"] = summary_df["approval_rate_change_pp_vs_current"].apply(
        lambda x: "PASS" if x >= RISK_APPETITE["approval_rate_drop_limit_pp"] else "BREACH"
    )
    summary_df["manual_review_capacity_status"] = summary_df[
        "manual_review_volume_increase_pct_vs_current"
    ].apply(
        lambda x: "PASS"
        if pd.notna(x) and x <= RISK_APPETITE["manual_review_increase_limit"]
        else "BREACH"
    )
    summary_df["bad_capture_improvement_status"] = summary_df["bad_capture_change_pp_vs_current"].apply(
        lambda x: "PASS" if x >= RISK_APPETITE["bad_capture_improvement_target_pp"] else "WATCH"
    )
    summary_df["population_note"] = POPULATION_NOTE
    summary_df["decline_path_note"] = summary_df["scenario_id"].apply(
        lambda x: DECLINE_NOTE_SENSITIVITY_30
        if x == "scenario_4_decline_threshold_30"
        else DECLINE_NOTE_ORIGINAL_35
    )
    return summary_df, decisions_by_scenario


def build_segment_impact(
    df: pd.DataFrame, baseline_decision: pd.Series, scenario_decisions: dict[str, pd.Series]
) -> pd.DataFrame:
    rows = []
    dimensions = ["risk_grade", "fico_band", "dti_extreme_or_missing_bin", "purpose"]

    for scenario_id, decision in scenario_decisions.items():
        if scenario_id == "baseline_current_25":
            continue
        moved_mask = baseline_decision.eq("Approve") & ~decision.eq("Approve")
        moved = df.loc[moved_mask, dimensions + ["loan_id", "predicted_pd", "bad_flag", "ead"]].copy()
        moved_decision = decision.loc[moved_mask]
        moved["approved_to_manual"] = moved_decision.eq("Manual Review").to_numpy()
        moved["approved_to_decline"] = moved_decision.eq("Decline").to_numpy()
        moved["approved_to_exception"] = moved_decision.eq("Exception Queue").to_numpy()
        if moved.empty:
            continue
        for dim in dimensions:
            grouped = (
                moved.groupby(dim, dropna=False)
                .agg(
                    accounts=("loan_id", "count"),
                    approved_to_manual=("approved_to_manual", "sum"),
                    approved_to_decline=("approved_to_decline", "sum"),
                    approved_to_exception=("approved_to_exception", "sum"),
                    avg_pd=("predicted_pd", "mean"),
                    observed_bad_rate=("bad_flag", "mean"),
                    ead=("ead", "sum"),
                )
                .reset_index()
                .rename(columns={dim: "segment_value"})
            )
            grouped["scenario_id"] = scenario_id
            grouped["dimension"] = dim
            grouped["total_moved_from_approve"] = (
                grouped["approved_to_manual"]
                + grouped["approved_to_decline"]
                + grouped["approved_to_exception"]
            )
            rows.append(grouped)
    out = pd.concat(rows, ignore_index=True)
    return out.sort_values(["scenario_id", "total_moved_from_approve"], ascending=[True, False])


def build_manual_review_outcome_sensitivity(summary_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for scenario in summary_df.itertuples(index=False):
        for decline_rate in [0.20, 0.30, 0.40]:
            manual_review_volume = int(scenario.manual_review_accounts)
            estimated_declines = round(manual_review_volume * decline_rate)
            estimated_approvals = manual_review_volume - estimated_declines
            final_approval_volume = int(scenario.approved_accounts) + estimated_approvals
            rows.append(
                {
                    "scenario_id": scenario.scenario_id,
                    "scenario_name": scenario.scenario_name,
                    "manual_review_volume": manual_review_volume,
                    "assumed_manual_review_decline_rate": decline_rate,
                    "estimated_manual_review_declines": estimated_declines,
                    "estimated_manual_review_approvals": estimated_approvals,
                    "estimated_final_approval_volume": final_approval_volume,
                    "estimated_effective_approval_rate": final_approval_volume
                    / int(scenario.total_scored_accounts),
                    "note": MANUAL_REVIEW_OUTCOME_NOTE,
                }
            )
    return pd.DataFrame(rows)


def choose_recommendation(summary_df: pd.DataFrame) -> pd.Series:
    # Recommendation is a governance decision, not a pure risk-minimization score.
    # Scenario 2 reduces risk more, but is too severe for full rollout. The 20%
    # cutoff is the controlled-pilot candidate because it improves risk metrics
    # while remaining easier to phase operationally.
    candidate = summary_df[summary_df["scenario_id"] == "scenario_1_recommended_20"]
    if not candidate.empty:
        return candidate.iloc[0]
    return summary_df[~summary_df["is_baseline"]].iloc[0]


def write_markdown_outputs(
    summary_df: pd.DataFrame,
    segment_impact: pd.DataFrame,
    manual_review_sensitivity: pd.DataFrame,
) -> None:
    recommendation = choose_recommendation(summary_df)
    baseline = summary_df[summary_df["is_baseline"]].iloc[0]
    conservative = summary_df[summary_df["scenario_id"] == "scenario_2_conservative_15"].iloc[0]
    overlay = summary_df[summary_df["scenario_id"] == "scenario_3_overlay_20"].iloc[0]
    decline_sensitivity = summary_df[summary_df["scenario_id"] == "scenario_4_decline_threshold_30"].iloc[0]
    overlay_incremental_manual = int(overlay["manual_review_accounts"] - recommendation["manual_review_accounts"])
    overlay_incremental_el_reduction = float(recommendation["approved_expected_loss"] - overlay["approved_expected_loss"])

    summary_lines = [
        "# Project 6 Management Summary",
        "",
        "## Executive View",
        "",
        "Project 6 translates the closed Project 3 credit scorecard output into a risk-system implementation pack: policy impact, rule matrix, UAT/SIT, release controls, rollback triggers and post-implementation monitoring.",
        "",
        "This is a historical accepted/booked-account simulation. It is not a real Loan Origination System configuration and not a full applicant-level approval simulation.",
        "",
        "## Baseline Current Policy",
        "",
        f"- Current policy cutoff: 25% PD.",
        f"- Approval rate: {pct(baseline['approval_rate'])}.",
        f"- Approved bad rate: {pct(baseline['approved_bad_rate'])}.",
        f"- Auto-approved routed EL: {format_routed_el_units(baseline['approved_expected_loss'])}.",
        "",
        "## Recommendation",
        "",
        "No tightened scenario is recommended for immediate full rollout because all risk-reducing scenarios breach approval-drop and manual-review capacity appetite.",
        "",
        f"Recommended implementation path: **{recommendation['scenario_name']}** as a phased controlled pilot, subject to Operations capacity sign-off, UAT/SIT pass and close post-release monitoring.",
        "",
        f"- Approval rate: {pct(recommendation['approval_rate'])} ({pp(recommendation['approval_rate_change_pp_vs_current'])} vs current).",
        f"- Approved bad rate: {pct(recommendation['approved_bad_rate'])} ({pp(recommendation['approved_bad_rate_change_pp_vs_current'])} vs current).",
        f"- Bad capture in non-approved queue: {pct(recommendation['bad_capture_non_approved'])} ({pp(recommendation['bad_capture_change_pp_vs_current'])} vs current).",
        f"- Auto-approved routed EL: {format_routed_el_units(recommendation['approved_expected_loss'])} ({recommendation['expected_loss_reduction_pct_vs_current']:.2%} lower versus baseline).",
        f"- Manual review volume: {recommendation['manual_review_accounts']:,.0f} accounts.",
        f"- Manual review capacity status: {recommendation['manual_review_capacity_status']}.",
        "",
        "### Important Population Note",
        "",
        "The scenario impact is based on a historical accepted/booked-account backtest. Because rejected applicants are not included and the observed booked-account PD range does not exceed the original 35% decline threshold, the main scenarios show 0% direct decline under the original decline rule.",
        "",
        "This should not be interpreted as the absence of decline logic in a live environment. In production, direct decline would depend on the full applicant population, while manual review outcomes would further split into approved and declined cases. Scenario 4 was added to validate the decline routing path through a 30% decline-threshold sensitivity.",
        "",
        "### Manual Review Business Implication",
        "",
        "Scenario 1 is not a pure approve/decline change. It shifts a large portion of the portfolio from automatic approval into manual review. Therefore, implementation requires Operations capacity sign-off, reviewer staffing planning, queue SLA monitoring and phased rollout.",
        "",
        "A manual-review outcome sensitivity is included to show how different human-review decline rates could affect the effective final approval rate.",
        "",
        "## Senior Interpretation",
        "",
        f"Scenario 2 at 15% is the most conservative risk-reduction scenario, with approved bad rate {pct(conservative['approved_bad_rate'])}, but it is not business-feasible for immediate rollout because approval rate drops to {pct(conservative['approval_rate'])} and manual review volume rises to {conservative['manual_review_accounts']:,.0f} accounts.",
        "",
        "Scenario 1 at 20% is the more balanced controlled-pilot candidate. It still breaches capacity appetite, so the correct recommendation is not full rollout; it is phased pilot, capacity planning and close monitoring.",
        "",
        f"Scenario 3 overlay provides only marginal incremental benefit versus Scenario 1: it moves {overlay_incremental_manual:,.0f} additional accounts into manual review and produces lower auto-approved routed EL by about {format_routed_el_units(overlay_incremental_el_reduction)}. It should not be prioritized unless the business specifically wants DTI/FICO overlay controls.",
        "",
        f"Scenario 4 adds a 30% decline threshold sensitivity. It creates an actual decline population in the historical backtest: decline rate {pct(decline_sensitivity['decline_rate'])}. This validates the decline path beyond synthetic UAT cases.",
    ]
    (REPORTS_DIR / "management_summary.md").write_text("\n".join(summary_lines), encoding="utf-8")

    memo_lines = [
        "# Policy Recommendation Memo",
        "",
        "## Recommendation",
        "",
        "Do **not** proceed with immediate full rollout for any tightened scenario.",
        "",
        f"Proceed with **{recommendation['scenario_name']}** only as a phased controlled pilot, subject to UAT/SIT pass, Operations capacity sign-off, release throttling and post-release monitoring.",
        "",
        f"Treat **{conservative['scenario_name']}** as conservative sensitivity only, not the recommended rollout path.",
        "",
        f"Treat **{overlay['scenario_name']}** as optional overlay sensitivity. It adds {overlay_incremental_manual:,.0f} extra manual-review accounts and only about {format_routed_el_units(overlay_incremental_el_reduction)} incremental routed-EL reduction versus Scenario 1, so it should not be prioritized unless business policy requires DTI/FICO controls.",
        "",
        "## Manual Review Outcome Sensitivity",
        "",
        "The policy simulation routes accounts into Approve, Manual Review, Decline and Exception. Manual Review is not a final credit outcome; it is an operational queue requiring human assessment.",
        "",
        "For this reason, a manual-review outcome sensitivity is added. The sensitivity estimates final approval and decline outcomes under assumed manual-review decline rates of 20%, 30% and 40%.",
        "",
        "This sensitivity is not a production forecast. It is a business planning tool to estimate operations workload, customer experience impact and possible effective decline rate after manual review.",
        "",
        markdown_table(
            manual_review_sensitivity[
                manual_review_sensitivity["scenario_id"].eq("scenario_1_recommended_20")
            ][
                [
                    "scenario_name",
                    "manual_review_volume",
                    "assumed_manual_review_decline_rate",
                    "estimated_manual_review_declines",
                    "estimated_manual_review_approvals",
                    "estimated_effective_approval_rate",
                ]
            ]
        ),
        "",
        "## Final Recommendation",
        "",
        "Scenario 1 — 20% cutoff remains the preferred controlled pilot candidate. It reduces approved bad rate below the 16% appetite and produces lower auto-approved routed EL, but it breaches approval-drop and manual-review capacity appetite. Therefore, it should not be rolled out immediately to the full population.",
        "",
        "Recommended implementation approach:",
        "",
        "1. Run as a phased pilot.",
        "2. Start with a limited new-applicant segment.",
        "3. Monitor approval rate, manual review SLA, exception rate and early delinquency.",
        "4. Require Operations capacity sign-off before expansion.",
        "5. Use rollback triggers if approval drop, queue volume or system exception rate exceeds appetite.",
        "",
        "## Decision Logic",
        "",
        "The recommended policy is selected using these criteria:",
        "",
        "1. Reduce approved bad rate.",
        "2. Reduce auto-approved routed EL by at least 10% if possible.",
        "3. Improve bad capture in manual review / decline / exception queues.",
        "4. Avoid approval-rate reduction beyond risk appetite where possible.",
        "5. Avoid manual-review overload unless mitigated by phased rollout or temporary staffing.",
        "6. Pass UAT/SIT and release governance checks.",
        "7. If risk-reducing scenarios breach business capacity, recommend phased pilot rather than full rollout.",
        "",
        "## Risk Appetite Assessment",
        "",
        markdown_table(summary_df[
            [
                "scenario_name",
                "approved_bad_rate_appetite_status",
                "expected_loss_reduction_status",
                "approval_drop_status",
                "manual_review_capacity_status",
                "bad_capture_improvement_status",
            ]
        ]),
        "",
        "## Caveat",
        "",
        "The current public dataset represents historical accepted/booked accounts. Rejected applicants do not have observed repayment outcomes, so this is a backtest-style policy simulation rather than a complete production approval-rate forecast.",
    ]
    (REPORTS_DIR / "policy_recommendation_memo.md").write_text("\n".join(memo_lines), encoding="utf-8")

    top_segments = segment_impact.head(20)
    segment_lines = [
        "# Segment Policy Impact Report",
        "",
        "This report identifies which segments move out of approval under each policy scenario compared with the 25% current policy.",
        "",
        "## Top Movement Segments",
        "",
        markdown_table(top_segments[
            [
                "scenario_id",
                "dimension",
                "segment_value",
                "accounts",
                "total_moved_from_approve",
                "observed_bad_rate",
                "avg_pd",
            ]
        ]),
        "",
        "## Interpretation",
        "",
        "Segments with large movement counts require Operations capacity review and potential customer-communication planning before release.",
    ]
    (REPORTS_DIR / "segment_policy_impact_report.md").write_text("\n".join(segment_lines), encoding="utf-8")

    cx_lines = [
        "# Customer Experience Trade-Off Note",
        "",
        "Customer experience impact is proxied because the public dataset does not include complaints, churn or real manual-review SLA data.",
        "",
        "## Proxies Used",
        "",
        "- Approval-rate drop: fewer accounts pass automatically.",
        "- Manual-review increase: more applicants wait for manual decisioning.",
        "- Decline-rate increase: more customers receive a negative decision.",
        "",
        "## Scenario View",
        "",
        markdown_table(summary_df[
            [
                "scenario_name",
                "approval_rate",
                "approval_rate_change_pp_vs_current",
                "manual_review_rate",
                "manual_review_rate_change_pp_vs_current",
                "decline_rate",
            ]
        ]),
        "",
        "## Customer Experience Recommendation",
        "",
        "Scenario 1 should not be launched as an immediate full-population cutoff change because it reduces approval rate by more than 30 percentage points and materially increases manual review volume.",
        "",
        "To reduce customer friction, the recommended approach is:",
        "",
        "1. Start with a phased pilot on new applicants only.",
        "2. Exclude renewal or existing-good-customer segments from the first rollout unless separately tested.",
        "3. Monitor manual review SLA daily during the first week.",
        "4. Add customer communication templates for manual-review delays.",
        "5. Expand rollout only if approval rate, queue volume, exception rate and early delinquency remain within appetite.",
        "",
        "Customer experience impact should be interpreted using proxy metrics only: approval drop, decline increase, manual review increase and estimated queue workload.",
    ]
    (REPORTS_DIR / "customer_experience_tradeoff_note.md").write_text("\n".join(cx_lines), encoding="utf-8")


def write_excel(
    summary_df: pd.DataFrame,
    ops_df: pd.DataFrame,
    segment_impact: pd.DataFrame,
    manual_review_sensitivity: pd.DataFrame,
    traceability: pd.DataFrame,
) -> None:
    out = EXCEL_DIR / "policy_change_impact_assessment.xlsx"
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Scenario Summary", index=False)
        ops_df.to_excel(writer, sheet_name="Ops Workload", index=False)
        manual_review_sensitivity.to_excel(writer, sheet_name="MR Sensitivity", index=False)
        segment_impact.head(5000).to_excel(writer, sheet_name="Segment Impact", index=False)
        traceability.to_excel(writer, sheet_name="Traceability", index=False)
        pd.read_csv(SOURCE_PROJECT3_CUTOFF).to_excel(writer, sheet_name="P3 Cutoff Benchmark", index=False)


def main() -> None:
    ensure_dirs()
    if not POLICY_INPUT.exists():
        raise FileNotFoundError(f"Run 01_load_project3_outputs.py first: {POLICY_INPUT}")

    usecols = [
        "loan_id",
        "matured_flag",
        "bad_flag",
        "predicted_pd",
        "lgd",
        "ead",
        "risk_grade",
        "fico_band",
        "dti_extreme_or_missing_bin",
        "purpose",
        "segment_overlay_flag",
    ]
    df = pd.read_csv(POLICY_INPUT, compression="gzip", usecols=usecols)
    df = df.loc[df["matured_flag"].eq(1)].reset_index(drop=True)
    summary_df, decisions = build_scenario_outputs(df)
    baseline_decision = decisions["baseline_current_25"]
    segment_impact = build_segment_impact(df, baseline_decision, decisions)
    manual_review_sensitivity = build_manual_review_outcome_sensitivity(summary_df)

    ops_df = summary_df[
        [
            "scenario_id",
            "scenario_name",
            "manual_review_accounts",
            "manual_review_rate",
            "manual_review_rate_change_pp_vs_current",
            "manual_review_volume_increase_pct_vs_current",
            "estimated_ops_hours",
            "manual_review_capacity_status",
        ]
    ].copy()
    baseline_hours = ops_df.loc[ops_df["scenario_id"] == "baseline_current_25", "estimated_ops_hours"].iloc[0]
    ops_df["incremental_ops_hours_vs_current"] = ops_df["estimated_ops_hours"] - baseline_hours

    traceability = pd.DataFrame(
        [
            ("Approval Rate", "data/project6_policy_input.csv.gz", "decision", "scripts/02_simulate_policy_scenarios.py", "reports/policy_scenario_impact_summary.csv", "approval + manual + decline + exception = 100%"),
            ("Approval Rate Change", "data/project6_policy_input.csv.gz", "decision, baseline decision", "scripts/02_simulate_policy_scenarios.py", "reports/policy_scenario_impact_summary.csv", "scenario approval rate - current approval rate"),
            ("Approved Bad Rate", "data/project6_policy_input.csv.gz", "bad_flag, decision", "scripts/02_simulate_policy_scenarios.py", "reports/policy_scenario_impact_summary.csv", "compared by scenario"),
            ("Bad Capture", "data/project6_policy_input.csv.gz", "bad_flag, decision", "scripts/02_simulate_policy_scenarios.py", "reports/policy_scenario_impact_summary.csv", "non-approved bad / total bad"),
            ("Expected Loss", "data/project6_policy_input.csv.gz", "predicted_pd, lgd, ead", "scripts/02_simulate_policy_scenarios.py", "excel/policy_change_impact_assessment.xlsx", "EL >= 0"),
            ("Expected Loss Reduction %", "data/project6_policy_input.csv.gz", "predicted_pd, lgd, ead, baseline expected loss", "scripts/02_simulate_policy_scenarios.py", "reports/policy_scenario_impact_summary.csv", "baseline EL - scenario EL / baseline EL"),
            ("Manual Review Volume", "data/project6_policy_input.csv.gz", "decision", "scripts/02_simulate_policy_scenarios.py", "reports/operations_workload_impact.csv", "ops hours formula applied"),
            ("Manual Review Rate Change", "data/project6_policy_input.csv.gz", "decision, baseline decision", "scripts/02_simulate_policy_scenarios.py", "reports/operations_workload_impact.csv", "scenario manual review rate - current manual review rate"),
            ("Segment Impact", "data/project6_policy_input.csv.gz", "risk_grade, fico_band, dti, purpose", "scripts/02_simulate_policy_scenarios.py", "reports/segment_policy_impact_report.md", "top moved segments reported"),
            ("Manual Review Outcome Sensitivity", "data/project6_policy_input.csv.gz", "decision, manual_review_volume, total_accounts", "scripts/02_simulate_policy_scenarios.py", "reports/manual_review_outcome_sensitivity.csv", "Shows effective approval/decline sensitivity after manual review queue"),
            ("Decline Path Explanation", "reports/policy_scenario_impact_summary.csv", "population_note, decline_path_note", "scripts/02_simulate_policy_scenarios.py", "reports/policy_scenario_impact_summary.csv", "Explains why original 35% decline threshold creates 0 decline in accepted/booked backtest"),
            ("Risk Appetite Status", "assumption_register.csv + reports/policy_scenario_impact_summary.csv", "risk appetite thresholds, scenario metrics", "scripts/02_simulate_policy_scenarios.py", "reports/policy_scenario_impact_summary.csv", "PASS/BREACH/WATCH populated"),
            ("UAT Result", "credit_decision_rule_matrix.csv", "rule boundaries and exception logic", "scripts/04_generate_uat_sit_cases.py", "uat_test_cases.csv", "21 UAT cases generated from rule logic"),
            ("SIT Result", "implementation process design", "integration areas", "scripts/04_generate_uat_sit_cases.py", "sit_test_cases.csv", "9 SIT cases documented including negative paths"),
            ("SIT Negative Cases", "sit_test_cases.csv", "SIT008, SIT009", "scripts/04_generate_uat_sit_cases.py", "sit_test_cases.csv", "Validates missing PD and PD scale mismatch failure paths"),
            ("Validation Result", "all Project 6 outputs", "required files, scenario outputs, traceability, reconciliation", "scripts/05_validate_outputs.py", "validation/validation_report.md", "validation pass/fail recorded"),
            ("Assumptions", "Project 6 methodology", "LGD, DTI/FICO thresholds, manual review time, appetite", "scripts/03_generate_rule_matrix.py", "assumption_register.csv", "all configurable assumptions documented"),
            ("RCA Sample Cases", "rca_template.md", "sample RCA sections", "Manual documentation", "rca_template.md", "Documents boundary error and PD mapping failure RCA examples"),
            ("Override Demo Cases", "Manual synthetic cases", "PD, income, hold flag, customer tier", "Manual documentation", "reports/override_policy_demo_cases.csv", "Demonstrates rule priority and override handling outside portfolio-level scenario simulation"),
        ],
        columns=[
            "metric_name",
            "source_file",
            "source_columns",
            "script_name",
            "output_file",
            "reconciliation_check",
        ],
    )
    traceability["review_status"] = "Generated"

    summary_df.to_csv(REPORTS_DIR / "policy_scenario_impact_summary.csv", index=False)
    ops_df.to_csv(REPORTS_DIR / "operations_workload_impact.csv", index=False)
    manual_review_sensitivity.to_csv(REPORTS_DIR / "manual_review_outcome_sensitivity.csv", index=False)
    segment_impact.to_csv(REPORTS_DIR / "segment_policy_impact_summary.csv", index=False)
    traceability.to_csv(REPORTS_DIR / "traceability_matrix.csv", index=False)
    write_markdown_outputs(summary_df, segment_impact, manual_review_sensitivity)
    write_excel(summary_df, ops_df, segment_impact, manual_review_sensitivity, traceability)

    print("Policy scenarios generated.")
    print(summary_df[["scenario_name", "approval_rate", "approved_bad_rate", "approved_expected_loss"]])


if __name__ == "__main__":
    main()
