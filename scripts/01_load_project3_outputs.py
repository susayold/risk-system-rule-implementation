from __future__ import annotations

import pandas as pd

from project6_common import (
    HIGH_DTI_THRESHOLD,
    LOW_FICO_THRESHOLD,
    POLICY_INPUT,
    PROJECT,
    REPORTS_DIR,
    SOURCE_ACCOUNT_BASE,
    SOURCE_PROJECT3_CUTOFF,
    SOURCE_PROJECT3_EL,
    SOURCE_PROJECT3_OVERRIDE,
    SOURCE_WOE,
    add_project3_formula_score,
    ensure_dirs,
)


def build_policy_input() -> pd.DataFrame:
    usecols = [
        "loan_id",
        "application_month",
        "matured_flag",
        "monitor_only_flag",
        "bad_flag",
        "target_population",
        "annual_income",
        "income_band",
        "income_missing_or_invalid_bin",
        "dti",
        "dti_band",
        "dti_extreme_or_missing_bin",
        "loan_amount",
        "fico_score",
        "fico_band",
        "purpose",
        "home_ownership",
        "state",
        "high_dti_flag",
        "high_amount_flag",
        "ead_proxy",
        "lgd_assumption",
        "pd_proxy",
    ]
    base = pd.read_csv(
        SOURCE_ACCOUNT_BASE,
        compression="gzip",
        usecols=usecols,
        parse_dates=["application_month"],
    )
    base = base.rename(
        columns={
            "annual_income": "annual_inc",
            "fico_score": "fico",
            "ead_proxy": "ead",
            "lgd_assumption": "lgd",
            "pd_proxy": "project0_pd_proxy",
        }
    )
    base["term"] = "not_available_in_project3_base"
    base["dti"] = pd.to_numeric(base["dti"], errors="coerce")
    base["fico"] = pd.to_numeric(base["fico"], errors="coerce")
    base["annual_inc"] = pd.to_numeric(base["annual_inc"], errors="coerce")
    base["loan_amount"] = pd.to_numeric(base["loan_amount"], errors="coerce")
    base["ead"] = pd.to_numeric(base["ead"], errors="coerce").fillna(0).clip(lower=0)
    base["lgd"] = pd.to_numeric(base["lgd"], errors="coerce").fillna(0.70).clip(0, 1)

    woe = pd.read_csv(SOURCE_WOE)
    scored = add_project3_formula_score(base, woe)
    scored["high_dti_indicator"] = scored["dti"].ge(HIGH_DTI_THRESHOLD).fillna(False)
    scored["low_fico_indicator"] = scored["fico"].lt(LOW_FICO_THRESHOLD).fillna(False)
    scored["segment_overlay_flag"] = scored["high_dti_indicator"] | scored["low_fico_indicator"]
    scored["input_population_note"] = (
        "Historical accepted/booked account base. Policy impact is not full applicant-level simulation."
    )

    output_cols = [
        "loan_id",
        "application_month",
        "matured_flag",
        "monitor_only_flag",
        "bad_flag",
        "target_population",
        "predicted_pd",
        "scorecard_points",
        "risk_decile",
        "risk_grade",
        "ead",
        "lgd",
        "expected_loss",
        "dti",
        "dti_band",
        "dti_extreme_or_missing_bin",
        "fico",
        "fico_band",
        "annual_inc",
        "income_band",
        "loan_amount",
        "term",
        "purpose",
        "home_ownership",
        "state",
        "high_dti_indicator",
        "low_fico_indicator",
        "segment_overlay_flag",
        "project0_pd_proxy",
        "input_population_note",
    ]
    return scored[output_cols]


def write_input_contract(policy_input: pd.DataFrame) -> None:
    required = [
        ("loan_id", "Required", "Unique loan/account identifier", "Project 0 gold account base", "Available"),
        ("predicted_pd", "Required", "Project 3 formula-first PD rebuilt at account level", "WOE/IV decile mapping", "Available"),
        ("bad_flag", "Required", "Observed matured good/bad target", "Project 0 gold account base", "Available"),
        ("ead", "Required", "Exposure at default proxy", "ead_proxy", "Available"),
        ("lgd", "Required", "LGD assumption", "lgd_assumption", "Available"),
        ("risk_grade", "Required", "PD band / risk grade", "Project 3 scorecard mapping", "Available"),
        ("dti", "Required", "Debt-to-income ratio", "Project 0 gold account base", "Available"),
        ("fico", "Required", "FICO score", "Project 0 gold account base", "Available"),
        ("annual_inc", "Required", "Annual income", "Project 0 gold account base", "Available"),
        ("loan_amount", "Required", "Original loan amount", "Project 0 gold account base", "Available"),
        ("term", "Optional / not used in MVP impact", "Loan term retained as a descriptive placeholder only", "Not exposed reliably in current Project 3 account base", "Not used in policy impact simulation"),
        ("purpose", "Required", "Loan purpose", "Project 0 gold account base", "Available"),
    ]
    pd.DataFrame(
        required,
        columns=["field", "mvp_requirement_status", "definition", "source_or_fallback", "availability_status"],
    ).to_csv(REPORTS_DIR / "input_contract.csv", index=False)

    source_rows = [
        ("project3_credit_risk_account_base.csv.gz", "<PROJECT_0_DATA_CORE>/data/gold/project3/project3_credit_risk_account_base.csv.gz", "Primary account-level input"),
        ("project3_woe_iv_ready_table.csv", "<PROJECT_0_DATA_CORE>/data/gold/project3/project3_woe_iv_ready_table.csv", "WOE/IV mapping to rebuild Project 3 formula PD"),
        ("08_cutoff_strategy.csv", "inputs/reference_project3/08_cutoff_strategy.csv", "Packaged reconciliation benchmark"),
        ("09_expected_loss_by_risk_grade.csv", "inputs/reference_project3/09_expected_loss_by_risk_grade.csv", "Packaged risk-grade EL context"),
        ("27_override_policy_simulation.csv", "inputs/reference_project3/27_override_policy_simulation.csv", "Packaged override policy context"),
    ]
    pd.DataFrame(source_rows, columns=["source_name", "source_path", "usage"]).to_csv(
        REPORTS_DIR / "source_files_used.csv", index=False
    )


def main() -> None:
    ensure_dirs()
    policy_input = build_policy_input()
    policy_input.to_csv(POLICY_INPUT, index=False, compression="gzip")
    write_input_contract(policy_input)
    matured_count = int(policy_input["matured_flag"].eq(1).sum())
    print(f"Project 6 input written: {POLICY_INPUT}")
    print(f"Rows: {len(policy_input):,}; matured rows used for impact: {matured_count:,}")
    print(f"Average rebuilt PD: {policy_input['predicted_pd'].mean():.4f}")
    print(f"Project folder: {PROJECT}")


if __name__ == "__main__":
    main()
