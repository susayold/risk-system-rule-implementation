from __future__ import annotations

from pathlib import Path

import pandas as pd

from project6_common import (
    POLICY_INPUT,
    PROJECT,
    REPORTS_DIR,
    SOURCE_PROJECT3_CUTOFF,
    SOURCE_PROJECT3_EL,
    SOURCE_PROJECT3_OVERRIDE,
    VALIDATION_DIR,
    ensure_dirs,
)


REQUIRED_FILES = [
    "README.md",
    "DATA_ACCESS.md",
    "business_requirement_document.md",
    "management_summary.md",
    "policy_recommendation_memo.md",
    "recruiter_summary.md",
    "limitation_note.md",
    "assumption_register.csv",
    "reports/input_contract.csv",
    "reports/policy_scenario_impact_summary.csv",
    "excel/policy_change_impact_assessment.xlsx",
    "reports/segment_policy_impact_report.md",
    "reports/operations_workload_impact.csv",
    "reports/manual_review_outcome_sensitivity.csv",
    "reports/customer_experience_tradeoff_note.md",
    "reports/override_policy_demo_cases.csv",
    "reports/traceability_matrix.csv",
    "inputs/reference_project3/08_cutoff_strategy.csv",
    "inputs/reference_project3/09_expected_loss_by_risk_grade.csv",
    "inputs/reference_project3/27_override_policy_simulation.csv",
    "credit_decision_rule_matrix.csv",
    "uat_test_cases.csv",
    "sit_test_cases.csv",
    "test_evidence_log.csv",
    "release_checklist.csv",
    "rollback_plan.md",
    "post_implementation_monitoring.md",
    "incident_management_playbook.md",
    "rca_template.md",
    "change_log.csv",
    "audit_evidence_checklist.csv",
    "scripts/01_load_project3_outputs.py",
    "scripts/02_simulate_policy_scenarios.py",
    "scripts/03_generate_rule_matrix.py",
    "scripts/04_generate_uat_sit_cases.py",
    "scripts/05_validate_outputs.py",
]

REQUIRED_INPUT_COLUMNS = [
    "loan_id",
    "predicted_pd",
    "bad_flag",
    "ead",
    "lgd",
    "risk_grade",
    "dti",
    "fico",
    "annual_inc",
    "loan_amount",
    "purpose",
]


def add_check(rows: list[dict], check_name: str, status: str, detail: str) -> None:
    rows.append({"check_name": check_name, "status": status, "detail": detail})


def public_path(path: Path) -> str:
    try:
        return path.relative_to(PROJECT).as_posix()
    except ValueError:
        return f"<EXTERNAL_SOURCE>/{path.name}"


def validate_required_files(rows: list[dict]) -> None:
    for rel in REQUIRED_FILES:
        path = PROJECT / rel
        add_check(
            rows,
            f"required_file::{rel}",
            "PASS" if path.exists() and path.stat().st_size > 0 else "FAIL",
            public_path(path),
        )


def validate_sources(rows: list[dict]) -> None:
    for path in [SOURCE_PROJECT3_CUTOFF, SOURCE_PROJECT3_EL, SOURCE_PROJECT3_OVERRIDE]:
        add_check(rows, f"source_exists::{path.name}", "PASS" if path.exists() else "FAIL", public_path(path))


def validate_policy_input(rows: list[dict]) -> None:
    if not POLICY_INPUT.exists():
        add_check(rows, "policy_input_exists", "FAIL", public_path(POLICY_INPUT))
        return
    df = pd.read_csv(POLICY_INPUT, compression="gzip")
    missing = [col for col in REQUIRED_INPUT_COLUMNS if col not in df.columns]
    add_check(
        rows,
        "input_contract_required_columns",
        "PASS" if not missing else "FAIL",
        "Missing: " + ", ".join(missing) if missing else "All required columns present",
    )
    matured = df[df["matured_flag"] == 1]
    add_check(rows, "policy_input_row_count", "PASS" if len(df) > 100_000 else "FAIL", f"Rows={len(df):,}")
    add_check(rows, "matured_population_row_count", "PASS" if len(matured) > 100_000 else "FAIL", f"Rows={len(matured):,}")
    add_check(
        rows,
        "pd_range_between_0_and_1",
        "PASS" if df["predicted_pd"].between(0, 1).all() else "FAIL",
        f"min={df['predicted_pd'].min():.6f}; max={df['predicted_pd'].max():.6f}",
    )
    bad_values = set(df["bad_flag"].dropna().unique())
    add_check(
        rows,
        "bad_flag_binary",
        "PASS" if bad_values.issubset({0, 1}) else "FAIL",
        f"values={sorted(bad_values)}",
    )
    add_check(
        rows,
        "ead_non_negative",
        "PASS" if df["ead"].ge(0).all() else "FAIL",
        f"min={df['ead'].min():.2f}",
    )


def validate_scenarios(rows: list[dict]) -> None:
    summary_path = REPORTS_DIR / "policy_scenario_impact_summary.csv"
    if not summary_path.exists():
        add_check(rows, "scenario_summary_exists", "FAIL", public_path(summary_path))
        return
    summary = pd.read_csv(summary_path)
    add_check(rows, "scenario_count", "PASS" if len(summary) == 5 else "FAIL", f"Rows={len(summary)}")
    for col in ["population_note", "decline_path_note"]:
        add_check(
            rows,
            f"scenario_summary_has::{col}",
            "PASS" if col in summary.columns else "FAIL",
            f"columns={list(summary.columns)}",
        )
    if {"population_note", "decline_path_note"}.issubset(summary.columns):
        add_check(
            rows,
            "scenario_decline_notes_populated",
            "PASS" if summary["population_note"].notna().all() and summary["decline_path_note"].notna().all() else "FAIL",
            "population_note and decline_path_note populated for all scenarios",
        )
    for row in summary.itertuples(index=False):
        total_rate = row.approval_rate + row.manual_review_rate + row.decline_rate + row.exception_rate
        add_check(
            rows,
            f"decision_rate_sum::{row.scenario_id}",
            "PASS" if abs(total_rate - 1.0) < 1e-9 else "FAIL",
            f"sum={total_rate:.12f}",
        )
        add_check(
            rows,
            f"expected_loss_non_negative::{row.scenario_id}",
            "PASS" if row.approved_expected_loss >= 0 else "FAIL",
            f"approved_expected_loss={row.approved_expected_loss:.2f}",
        )
    scenario4 = summary[summary["scenario_id"] == "scenario_4_decline_threshold_30"]
    if scenario4.empty:
        add_check(rows, "scenario_4_decline_sensitivity_exists", "FAIL", "Scenario 4 missing")
    else:
        decline_rate = float(scenario4.iloc[0]["decline_rate"])
        add_check(
            rows,
            "scenario_4_decline_rate_positive",
            "PASS" if decline_rate > 0 else "FAIL",
            f"decline_rate={decline_rate:.6f}",
        )


def validate_v16_outputs(rows: list[dict]) -> None:
    mr_path = REPORTS_DIR / "manual_review_outcome_sensitivity.csv"
    if mr_path.exists():
        mr = pd.read_csv(mr_path)
        add_check(rows, "manual_review_sensitivity_non_empty", "PASS" if not mr.empty else "FAIL", f"Rows={len(mr)}")
        expected_rates = {0.2, 0.3, 0.4}
        actual_rates = set(round(float(x), 2) for x in mr["assumed_manual_review_decline_rate"].dropna().unique())
        add_check(
            rows,
            "manual_review_sensitivity_rates",
            "PASS" if expected_rates.issubset(actual_rates) else "FAIL",
            f"rates={sorted(actual_rates)}",
        )
    else:
        add_check(rows, "manual_review_sensitivity_exists", "FAIL", public_path(mr_path))

    release = pd.read_csv(PROJECT / "release_checklist.csv")
    add_check(
        rows,
        "release_checklist_has_sample_evidence",
        "PASS" if {"sample_evidence", "evidence_owner"}.issubset(release.columns) else "FAIL",
        f"columns={list(release.columns)}",
    )

    assumptions = pd.read_csv(PROJECT / "assumption_register.csv")
    add_check(
        rows,
        "assumption_register_has_justification",
        "PASS" if {"justification", "limitation"}.issubset(assumptions.columns) else "FAIL",
        f"columns={list(assumptions.columns)}",
    )

    change_log = pd.read_csv(PROJECT / "change_log.csv")
    add_check(rows, "change_log_version_history", "PASS" if len(change_log) >= 5 else "FAIL", f"Rows={len(change_log)}")

    sit = pd.read_csv(PROJECT / "sit_test_cases.csv")
    sit_ids = set(sit["sit_id"])
    add_check(rows, "sit_case_count_at_least_9", "PASS" if len(sit) >= 9 else "FAIL", f"Rows={len(sit)}")
    add_check(
        rows,
        "sit_negative_cases_exist",
        "PASS" if {"SIT008", "SIT009"}.issubset(sit_ids) else "FAIL",
        f"sit_ids={sorted(sit_ids)}",
    )

    rca_text = (PROJECT / "rca_template.md").read_text(encoding="utf-8")
    add_check(
        rows,
        "rca_sample_cases_exist",
        "PASS" if "Sample RCA 2" in rca_text and "Sample RCA 3" in rca_text else "FAIL",
        "RCA samples 2 and 3 present",
    )

    override_path = REPORTS_DIR / "override_policy_demo_cases.csv"
    if override_path.exists():
        override = pd.read_csv(override_path)
        add_check(rows, "override_demo_cases_non_empty", "PASS" if len(override) >= 5 else "FAIL", f"Rows={len(override)}")
    else:
        add_check(rows, "override_demo_cases_exists", "FAIL", public_path(override_path))


def validate_cutoff_reconciliation(rows: list[dict]) -> None:
    summary = pd.read_csv(REPORTS_DIR / "policy_scenario_impact_summary.csv")
    p3 = pd.read_csv(SOURCE_PROJECT3_CUTOFF)
    mapping = {
        "baseline_current_25": 0.25,
        "scenario_1_recommended_20": 0.20,
        "scenario_2_conservative_15": 0.15,
    }
    fields = [
        ("approval_rate", "approval_rate"),
        ("approved_bad_rate", "approved_default_rate"),
        ("bad_capture_non_approved", "bad_capture_in_review_or_decline"),
        ("approved_ead", "approved_ead_proxy"),
        ("approved_expected_loss", "approved_expected_loss"),
    ]
    for scenario_id, cutoff in mapping.items():
        p3_row = p3[p3["pd_cutoff"].round(4) == cutoff].iloc[0]
        s_row = summary[summary["scenario_id"] == scenario_id].iloc[0]
        for ours, theirs in fields:
            diff = abs(float(s_row[ours]) - float(p3_row[theirs]))
            tolerance = 1e-8 if "rate" in ours or "capture" in ours else 1.0
            add_check(
                rows,
                f"p3_cutoff_reconcile::{scenario_id}::{ours}",
                "PASS" if diff <= tolerance else "FAIL",
                f"diff={diff:.10f}; p6={float(s_row[ours]):.10f}; p3={float(p3_row[theirs]):.10f}",
            )


def validate_tests_and_traceability(rows: list[dict]) -> None:
    uat = pd.read_csv(PROJECT / "uat_test_cases.csv")
    sit = pd.read_csv(PROJECT / "sit_test_cases.csv")
    trace = pd.read_csv(REPORTS_DIR / "traceability_matrix.csv")
    add_check(rows, "uat_all_pass", "PASS" if (uat["status"] == "PASS").all() else "FAIL", f"PASS={int((uat['status'] == 'PASS').sum())}/{len(uat)}")
    add_check(rows, "sit_all_pass", "PASS" if (sit["status"] == "PASS").all() else "FAIL", f"PASS={int((sit['status'] == 'PASS').sum())}/{len(sit)}")
    required_trace_cols = {
        "metric_name",
        "source_file",
        "source_columns",
        "script_name",
        "output_file",
        "reconciliation_check",
        "review_status",
    }
    add_check(
        rows,
        "traceability_columns",
        "PASS" if required_trace_cols.issubset(set(trace.columns)) else "FAIL",
        f"columns={list(trace.columns)}",
    )
    add_check(rows, "traceability_row_count", "PASS" if len(trace) >= 16 else "FAIL", f"Rows={len(trace)}")


def update_audit_evidence() -> None:
    path = PROJECT / "audit_evidence_checklist.csv"
    if not path.exists():
        return
    audit = pd.read_csv(path)
    audit["status"] = audit["status"].replace(
        {
            "Pending script 04": "Complete",
            "Pending script 05": "Complete",
        }
    )
    audit.to_csv(path, index=False)


def write_validation_report(checks: pd.DataFrame) -> None:
    failures = checks[checks["status"] != "PASS"]
    lines = [
        "# Project 6 Validation Report",
        "",
        f"Total checks: {len(checks)}",
        f"Passed: {(checks['status'] == 'PASS').sum()}",
        f"Failed: {len(failures)}",
        "",
        "## Result",
        "",
        "PASS" if failures.empty else "FAIL",
        "",
        "## Failed Checks",
        "",
    ]
    if failures.empty:
        lines.append("No failed checks.")
    else:
        for row in failures.itertuples(index=False):
            lines.append(f"- {row.check_name}: {row.detail}")
    lines.extend(
        [
            "",
            "## Scope Note",
            "",
            "Validation confirms Project 6 outputs reconcile to Project 3 cutoff reports for the 25%, 20% and 15% policy bands. Scenario 4 additionally validates a positive decline-rate sensitivity using a 30% decline threshold. v1.6 checks also verify decline-path notes, manual-review outcome sensitivity, release evidence columns, assumption justification, RCA samples and negative SIT cases. The scenario impact remains a historical accepted/booked-account simulation, not a production LOS result.",
        ]
    )
    (VALIDATION_DIR / "validation_report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    rows: list[dict] = []
    validate_required_files(rows)
    validate_sources(rows)
    validate_policy_input(rows)
    validate_scenarios(rows)
    validate_v16_outputs(rows)
    validate_cutoff_reconciliation(rows)
    validate_tests_and_traceability(rows)
    checks = pd.DataFrame(rows)
    checks.to_csv(VALIDATION_DIR / "validation_checks.csv", index=False)
    update_audit_evidence()
    write_validation_report(checks)
    failed = checks[checks["status"] != "PASS"]
    print(f"Validation checks: {len(checks)}; failed: {len(failed)}")
    if not failed.empty:
        print(failed[["check_name", "detail"]].to_string(index=False))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
