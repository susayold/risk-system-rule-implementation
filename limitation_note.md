# Limitation Note

Project 6 is a simulated risk-system implementation pack.

It does not claim:

- access to a real Loan Origination System;
- production rule deployment;
- independently validated production scorecard approval;
- full applicant-level approval simulation;
- real Operations SLA, complaint, churn or customer friction data.

The impact analysis uses historical accepted/booked accounts from Project 3. Rejected applicants do not have observed repayment outcomes, so approval-rate and bad-rate impacts should be interpreted as a booked-account backtest and policy simulation.

Customer experience impact is proxied by approval-rate drop, decline-rate increase and manual-review increase. Operations workload is proxied by manual-review volume and the configurable assumption of 10 minutes per case.

Loan term is retained only as an optional descriptive placeholder and is not used in the MVP policy impact simulation because reliable term values are not exposed in the current Project 3 account base.
