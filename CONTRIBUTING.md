# Contributing

Read AGENTS.md and docs/DEVELOPMENT.md. Work on a feature branch; submit small reviewable changes with the problem, resulting behavior and actual validation results. Do not bundle game assets or live datasets into fixtures. Original contributions are licensed AGPL-3.0-only.

Use synthetic labeled fixtures or appropriately licensed minimal source samples. Cite exact source revisions and units for normalization changes. A data source is not executable authority. A mechanics change needs a versioned rule, references, assumptions, exceptions and meaningful regression tests; independent testing must be distinguished from documentation.

Run backend pytest/Ruff, frontend Vitest/build and applicable Playwright/Docker checks. Update migrations for schema changes and the cumulative handoff. Do not rewrite an applied migration; add a new one. See docs/DATA_SOURCES.md before introducing network requests.
