# Executive Summary

## Decision supported

Translate frozen credit-risk PD/cutoff outputs into governed policy scenarios, select a candidate within risk appetite and operational capacity, and turn it into traceable business requirements, rules, tests, release controls and rollback criteria.

## Scenario design

- Current policy: approve at PD up to 25%, manual review above 25% through 35%, decline above 35%.
- Candidate: tighten approval cutoff to 20%.
- Conservative sensitivity: tighten to 15%.
- Segment overlay: start from 20% and route high-DTI or low-FICO approvals to manual review.
- Missing PD routes to manual review; invalid PD blocks the decision and enters the exception queue.

## Recommendation logic

Select the scenario that reduces approved bad rate and expected loss, improves bad capture, remains within the 15 percentage-point approval-drop limit, respects review capacity and passes UAT/SIT and release governance.

## Boundary

The impact is a historical accepted/booked-account simulation. It is not a true applicant-level approval simulation and no real LOS configuration or production release is claimed.
