# Day 06 Evidence Notes

## Learning references
- Pandas GroupBy guide: reviewed grouping and aggregation; used in `run_scoring.py` to calculate count, mean, max and min score by industry.
- Scikit-learn text analytics tutorial: reviewed tokenization and feature extraction concepts only; no model training is used in this rule-based assignment.

## Implementation
- Industry mapping is keyword-based using `config/categories.json`.
- Binary scoring components are industry (40), product/service (30), geography (20), and contact (10).
- Each component stores a reason and awarded points.
- Unknown industry receives no industry or product/service points.
- The score is a rule-based matching/completeness score, not a conversion probability.

## Evidence to complete
- Record actual run date and hours spent.
- Record test output and commit hash after committing.
- Confirm the proposed 40/30/20/10 weights with the mentor before integration.
- Record blockers and next steps.
