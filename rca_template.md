# RCA Template

## Incident Summary

Incident ID:
Date:
Severity:
Detected by:

## What Happened

Describe the exact rule, data or reporting issue.

## Impact

- Accounts affected:
- Decision impact:
- Financial impact:
- Customer impact:

## Root Cause

- People:
- Process:
- System:
- Data:

## Corrective Action

Action:
Owner:
Due date:

## Preventive Action

Action:
Owner:
Due date:

## Sample RCA 1 — Manual Review Capacity Breach

Issue: Manual review volume exceeded expected range after policy release.
Root cause: Operations capacity assumption did not include weekend backlog.
Corrective action: Add temporary reviewer capacity and throttle rollout.
Preventive action: Add release calendar and staffing capacity check to pre-release checklist.

## Sample RCA 2 — PD Boundary Rule Logic Error

Incident ID: INC-002
Date Detected: YYYY-MM-DD
Detected By: UAT boundary test
Severity: High

### Description

Applications with PD exactly equal to 20.00% were routed to Manual Review instead of Approve under the 20% cutoff rule.

### Expected Behavior

PD <= 20% should be routed to Approve.

### Actual Behavior

PD = 20.00% was routed to Manual Review.

### Impact

Boundary applicants were incorrectly moved from Approve to Manual Review, increasing queue volume and creating inconsistent treatment around the cutoff.

### Root Cause Analysis

Level 1 — What happened?

The rule engine used `PD < 20%` instead of `PD <= 20%`.

Level 2 — Why did it happen?

The rule matrix and implementation logic were not reconciled during test case design.

Level 3 — Root cause

Process control failure: boundary condition was not explicitly reviewed during rule configuration sign-off.

### Immediate Action

Correct rule operator from `<` to `<=`.

### Preventive Actions

- Add exact-boundary UAT cases for every cutoff.
- Require rule matrix vs code logic reconciliation before SIT sign-off.
- Add automated validation for boundary conditions.

### Status

Closed after UAT retest passed.

## Sample RCA 3 — PD Data Mapping Failure

Incident ID: INC-003
Date Detected: YYYY-MM-DD
Detected By: SIT input mapping test
Severity: Critical

### Description

The scoring feed sent PD values in percentage format, for example `20` instead of decimal format `0.20`.

### Expected Behavior

The decision engine expects PD in decimal scale between 0 and 1.

### Actual Behavior

PD values greater than 1 were detected and routed to Exception Queue.

### Impact

If not detected, the release could incorrectly classify a large number of valid applications as invalid or high risk. The issue could lead to mass exception routing and operational backlog.

### Root Cause Analysis

Level 1 — What happened?

PD scale mismatch between scoring output and decision engine input.

Level 2 — Why did it happen?

Input contract did not enforce scale validation during upstream feed generation.

Level 3 — Root cause

System integration control gap: missing data contract validation between scoring engine and rule engine.

### Immediate Action

Block release and route affected records to Exception Queue.

### Preventive Actions

- Add PD range validation before rule execution.
- Add input contract sign-off between Risk and IT.
- Add SIT case for PD scale mismatch.
- Add automated data quality check: PD must be between 0 and 1.

### Status

Closed after scoring feed validation was added.
