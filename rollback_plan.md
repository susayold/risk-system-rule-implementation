# Rollback Plan

## Rollback Triggers

Rollback should be considered if any trigger occurs:

- Approval rate deviates more than 5pp from expected in the first 7 days.
- Manual review volume exceeds 150% of expected.
- System exception rate exceeds 1% of processed applications.
- Critical rule-mapping defect is found in production monitoring.
- Operations cannot meet manual review SLA.

## Rollback Steps

1. Risk owner notifies IT, Operations and Product.
2. Freeze new rule promotion.
3. Revert rule version to prior approved configuration.
4. Flag impacted applications processed under the new rule.
5. Reprocess or manually review impacted cases where required.
6. Open incident record and RCA.
7. Report issue and action plan to Risk Committee within 7 days.
