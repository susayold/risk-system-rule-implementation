# Data Access And Rebuild Modes

## Quick Validation Mode

This package includes the generated Project 6 outputs and Project 3 reference reports under:

```text
inputs/reference_project3/
```

To validate the package artifacts:

```text
python scripts/05_validate_outputs.py
```

Quick validation checks required files, scenario math, UAT/SIT results, traceability and reconciliation against the included Project 3 cutoff reference.

## Full Rebuild Mode

To rerun the full account-level rebuild from Project 0 and Project 3 source data, run:

```text
python scripts/01_load_project3_outputs.py
python scripts/02_simulate_policy_scenarios.py
python scripts/03_generate_rule_matrix.py
python scripts/04_generate_uat_sit_cases.py
python scripts/05_validate_outputs.py
```

Full rebuild requires the local Project 0 Data Core:

```text
<PROJECT_0_DATA_CORE>
```

Set the portable environment variable before a full rebuild:

```powershell
$env:FINANCIAL_RISK_DATA_CORE = '<PROJECT_0_DATA_CORE>'
```

This dependency is intentional because raw/source data is managed centrally in Project 0, while Project 6 is the rule implementation and governance pack.

## Scope Note

Policy impact is simulated on historical accepted/booked accounts. It is not a full applicant-level production approval simulation because rejected applicants do not have observed repayment outcomes.

The `term` field is retained only as an optional descriptive placeholder. It is not used in the MVP policy impact simulation because the current Project 3 account base does not expose reliable term values.
