# Linked ecosystem registry / 卒中生态登记系统

Draft architecture for #76–81. Existing catalog and manifest remain authoritative. This schema is a proposal for a derived linked view, not a second maintained source database. No public routes consume it yet.

## Integration
Map existing catalog IDs and structured hospital, benefit and research records into stable typed IDs; retain source IDs and explicit evidence for relationships. Add type-specific validation before publishing. Unknown geographic coverage is not nationwide coverage. Never infer professional eligibility from a degree or benefit eligibility from a category.

## Coverage
Track region × domain × roster source, expected count only where a dated authoritative denominator exists, discovered/reviewed counts, missing fields and review dates. Use manual checks for CAPTCHA or restricted portals. No patient data.

## Next
Implement deterministic adapter, referential integrity checks, type-specific schemas, career prerequisite graph and benefit rules with unknown outcomes, then bilingual static routes. Coordinate open PRs before integration. No deployment.
