# Business Requirement Document

## Change Request

Implement a candidate credit decision rule change based on Project 3 PD scorecard output.

## Background

Project 3 produced a formula-first credit risk scorecard and cutoff analysis. Current policy simulation at a 25% PD approval cutoff produces an approved bad rate of 17.64%, above the draft appetite target of 16%.

## Proposed Rule Change

Current policy:

```text
PD <= 25%        -> Approve
25% < PD <= 35% -> Manual Review
PD > 35%         -> Decline
```

Recommended candidate:

```text
PD <= 20%        -> Approve
20% < PD <= 35% -> Manual Review
PD > 35%         -> Decline
```

Conservative sensitivity:

```text
PD <= 15%        -> Approve
15% < PD <= 35% -> Manual Review
PD > 35%         -> Decline
```

Segment overlay sensitivity:

```text
Start from 20% policy.
If PD <= 20% and (DTI >= 35% or FICO < 660), route to Manual Review instead of Approve.
```

Decline-threshold sensitivity:

```text
PD <= 20%        -> Approve
20% < PD <= 30% -> Manual Review
PD > 30%         -> Decline
```

## Business Impact

- Current approval rate: 79.79%.
- Candidate approval rate: 49.47%.
- Current approved bad rate: 17.64%.
- Candidate approved bad rate: 14.64%.
- Current approved expected loss: $1.02B.
- Candidate approved expected loss: $511.3M.

The 20% candidate is not approved for immediate full rollout because it breaches approval-drop and manual-review capacity appetite. It is a controlled pilot candidate.

## Acceptance Criteria

- Rule matrix reviewed by Risk.
- UAT boundary cases pass.
- SIT data mapping and reporting feed pass.
- Rollback trigger and post-implementation monitoring are approved.
- Operations signs off manual review capacity or phased rollout plan.

## Out Of Scope

- Real LOS configuration.
- Full applicant-level simulation including rejected applicants.
- Production model validation or model recalibration.
