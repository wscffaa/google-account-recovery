# Changelog

All notable changes to this project are documented in this file. The format follows Keep a Changelog and Semantic Versioning.

## [1.0.0] - 2026-12-08

### Added

- Cross-host Agent Skill `skills/google-account-recovery/SKILL.md` with three progressive references covering HK/TW/SG proxy isolation and Cloud Shell risk-downgrade, differentiated disabled-account appeals, and post-submission cooling and pitfalls.
- Pure Python 3 standard-library read-only appeal linter `skills/google-account-recovery/scripts/check_appeal_text.py` with length bounds, forbidden network/proxy vocabulary checks, COPPA age-risk guards (`--family-link` opt-in), placeholder checks, redacted email-in-body warnings, and multi-appeal similarity comparison (`--compare`), plus JSON schema v1 output.
- Unit and repository-hygiene test suite `tests/test_check_appeal_text.py` and SHA-pinned GitHub Actions workflow `.github/workflows/test-skill.yml`.
- Dual-theme SVG hero and workflow diagrams, animated macOS terminal demo GIF, GitHub Social Preview PNG, Claude Code `.claude-plugin/` marketplace and plugin manifests, community health files, and `release-overlay/` templates.
