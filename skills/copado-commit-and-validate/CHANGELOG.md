# Changelog

All notable changes to this skill are recorded here. Versions follow Semantic Versioning and release as `copado-commit-and-validate-v<version>`.

## Unreleased

## 0.1.0 - 2026-12-11

- Introduced the commit-and-validate chain: commit a user story, wait for the commit job and automated quality gates, then run a validation-only promotion.
- Validation never deploys. A failed gate stops the chain.
