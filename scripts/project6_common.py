from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT = Path(__file__).resolve().parents[1]
PORTFOLIO_ROOT = PROJECT.parents[0]
DATA_CORE = Path(os.environ.get("FINANCIAL_RISK_DATA_CORE", "<PROJECT_0_DATA_CORE>"))
PROJECT3 = PORTFOLIO_ROOT / "03_CreditRiskDecisionEngine"

DATA_DIR = PROJECT / "data"
INPUTS_DIR = PROJECT / "inputs"
REPORTS_DIR = PROJECT / "reports"
DOCS_DIR = PROJECT / "docs"
EXCEL_DIR = PROJECT / "excel"
VALIDATION_DIR = PROJECT / "validation"
LOCAL_P3_REFERENCE = INPUTS_DIR / "reference_project3"

PROJECT3_GOLD = DATA_CORE / "data" / "gold" / "project3"
SOURCE_ACCOUNT_BASE = PROJECT3_GOLD / "project3_credit_risk_account_base.csv.gz"
SOURCE_WOE = PROJECT3_GOLD / "project3_woe_iv_ready_table.csv"
SOURCE_PROJECT3_CUTOFF = (
    LOCAL_P3_REFERENCE / "08_cutoff_strategy.csv"
    if (LOCAL_P3_REFERENCE / "08_cutoff_strategy.csv").exists()
    else PROJECT3 / "reports" / "08_cutoff_strategy.csv"
)
SOURCE_PROJECT3_EL = (
    LOCAL_P3_REFERENCE / "09_expected_loss_by_risk_grade.csv"
    if (LOCAL_P3_REFERENCE / "09_expected_loss_by_risk_grade.csv").exists()
    else PROJECT3 / "reports" / "09_expected_loss_by_risk_grade.csv"
)
SOURCE_PROJECT3_OVERRIDE = (
    LOCAL_P3_REFERENCE / "27_override_policy_simulation.csv"
    if (LOCAL_P3_REFERENCE / "27_override_policy_simulation.csv").exists()
    else PROJECT3 / "reports" / "27_override_policy_simulation.csv"
)

POLICY_INPUT = DATA_DIR / "project6_policy_input.csv.gz"

BASE_SCORE = 600
BASE_GOOD_ODDS = 20
PDO = 50
MANUAL_REVIEW_UPPER_PD = 0.35
HIGH_DTI_THRESHOLD = 35.0
LOW_FICO_THRESHOLD = 660.0
MANUAL_REVIEW_MINUTES_PER_CASE = 10

WOE_VARIABLES = [
    "fico_band",
    "dti_extreme_or_missing_bin",
    "income_missing_or_invalid_bin",
    "purpose",
    "home_ownership",
    "high_dti_flag",
    "high_amount_flag",
]


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    scenario_name: str
    approve_cutoff: float
    manual_upper_cutoff: float = MANUAL_REVIEW_UPPER_PD
    overlay_enabled: bool = False
    is_baseline: bool = False


SCENARIOS = [
    Scenario(
        scenario_id="baseline_current_25",
        scenario_name="Baseline Current Policy 25%",
        approve_cutoff=0.25,
        is_baseline=True,
    ),
    Scenario(
        scenario_id="scenario_1_recommended_20",
        scenario_name="Scenario 1 Recommended Candidate 20%",
        approve_cutoff=0.20,
    ),
    Scenario(
        scenario_id="scenario_2_conservative_15",
        scenario_name="Scenario 2 Conservative Sensitivity 15%",
        approve_cutoff=0.15,
    ),
    Scenario(
        scenario_id="scenario_3_overlay_20",
        scenario_name="Scenario 3 20% + High DTI / Low FICO Overlay",
        approve_cutoff=0.20,
        overlay_enabled=True,
    ),
    Scenario(
        scenario_id="scenario_4_decline_threshold_30",
        scenario_name="Scenario 4 20% + 30% Decline Threshold Sensitivity",
        approve_cutoff=0.20,
        manual_upper_cutoff=0.30,
    ),
]


def ensure_dirs() -> None:
    for folder in [DATA_DIR, INPUTS_DIR, REPORTS_DIR, DOCS_DIR, EXCEL_DIR, VALIDATION_DIR]:
        folder.mkdir(parents=True, exist_ok=True)


def normalize_key(series: pd.Series) -> pd.Series:
    return series.astype("string").fillna("Missing").str.strip()


def build_woe_maps(woe: pd.DataFrame) -> tuple[dict[str, dict[str, float]], dict[str, float]]:
    woe = woe.copy()
    woe["bin_key"] = normalize_key(woe["bin"])
    variable_iv = (
        woe.groupby("variable", as_index=False)["iv_variable_smoothed"]
        .max()
        .rename(columns={"iv_variable_smoothed": "iv"})
    )
    variable_iv["iv_weight"] = variable_iv["iv"] / variable_iv["iv"].sum()
    maps: dict[str, dict[str, float]] = {}
    weights: dict[str, float] = {}
    for row in variable_iv.itertuples(index=False):
        rows = woe[woe["variable"] == row.variable]
        maps[row.variable] = dict(zip(rows["bin_key"], rows["woe_smoothed"]))
        weights[row.variable] = float(row.iv_weight)
    return maps, weights


def add_project3_formula_score(base: pd.DataFrame, woe: pd.DataFrame) -> pd.DataFrame:
    """Rebuild the Project 3 formula-first PD layer so P6 has account-level decisions."""
    out = base.copy()
    woe_maps, weights = build_woe_maps(woe)
    out["good_woe_score"] = 0.0
    for variable in WOE_VARIABLES:
        key = normalize_key(out[variable])
        woe_value = key.map(woe_maps.get(variable, {})).astype(float).fillna(0.0)
        out["good_woe_score"] += weights.get(variable, 0.0) * woe_value

    out["risk_score_raw"] = -out["good_woe_score"]
    ranks = out["risk_score_raw"].rank(method="first")
    out["risk_decile"] = pd.qcut(ranks, 10, labels=False) + 1
    out["risk_decile"] = out["risk_decile"].astype(int)

    matured = out.loc[out["matured_flag"] == 1, ["risk_decile", "bad_flag"]]
    decile_pd = (
        matured.groupby("risk_decile")
        .agg(observed_pd=("bad_flag", "mean"))
        .reset_index()
    )
    portfolio_pd = float(matured["bad_flag"].mean())
    pd_map = dict(zip(decile_pd["risk_decile"], decile_pd["observed_pd"]))
    out["predicted_pd"] = out["risk_decile"].map(pd_map).fillna(portfolio_pd).clip(0.0001, 0.9999)

    good_odds = (1 - out["predicted_pd"]) / out["predicted_pd"]
    factor = PDO / np.log(2)
    offset = BASE_SCORE - factor * np.log(BASE_GOOD_ODDS)
    out["scorecard_points"] = offset + factor * np.log(good_odds)
    out["expected_loss"] = out["predicted_pd"] * out["lgd"] * out["ead"]
    out["risk_grade"] = pd.cut(
        out["predicted_pd"],
        bins=[-np.inf, 0.10, 0.15, 0.20, 0.25, np.inf],
        labels=["A - Low", "B - Moderate", "C - Watch", "D - High", "E - Very High"],
    ).astype("string")
    return out


def classify_decision(row: pd.Series, scenario: Scenario) -> tuple[str, str]:
    pd_value = row.get("predicted_pd")
    if pd.isna(pd_value):
        return "Manual Review", "Data exception - missing PD score"
    if pd_value < 0 or pd_value > 1:
        return "Exception Queue", "Invalid score outside 0-1 range"

    overlay_hit = bool(row.get("segment_overlay_flag", False))
    if scenario.overlay_enabled and pd_value <= scenario.approve_cutoff and overlay_hit:
        return "Manual Review", "Segment overlay - high DTI or low FICO"
    if pd_value <= scenario.approve_cutoff:
        return "Approve", f"PD <= {scenario.approve_cutoff:.0%}"
    if pd_value <= scenario.manual_upper_cutoff:
        return "Manual Review", (
            f"{scenario.approve_cutoff:.0%} < PD <= {scenario.manual_upper_cutoff:.0%}"
        )
    return "Decline", f"PD > {scenario.manual_upper_cutoff:.0%}"


def assign_decisions(df: pd.DataFrame, scenario: Scenario) -> pd.DataFrame:
    out = df.copy()
    decisions = out.apply(lambda row: classify_decision(row, scenario), axis=1)
    out["decision"] = [decision for decision, _ in decisions]
    out["decision_reason"] = [reason for _, reason in decisions]
    out["scenario_id"] = scenario.scenario_id
    out["scenario_name"] = scenario.scenario_name
    return out


def format_money(value: float) -> str:
    if abs(value) >= 1_000_000_000:
        return f"${value / 1_000_000_000:.2f}B"
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:.1f}M"
    if abs(value) >= 1_000:
        return f"${value / 1_000:.1f}K"
    return f"${value:,.0f}"


def format_routed_el_units(value: float) -> str:
    if abs(value) >= 1_000_000_000:
        return f"{value / 1_000_000_000:.3f}B routed EL units"
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.1f}M routed EL units"
    if abs(value) >= 1_000:
        return f"{value / 1_000:.1f}K routed EL units"
    return f"{value:,.0f} routed EL units"


def pct(value: float) -> str:
    return f"{value:.2%}"
