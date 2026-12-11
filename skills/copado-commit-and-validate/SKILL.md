---
name: copado-commit-and-validate
description: "After committing changes to a Copado user story, wait for the commit job and pipeline automated quality gates to finish, then run a validation-only promotion. Load whenever the user asks to commit metadata or changes to a user story, or mentions commit, validation, or quality gates. Validation never deploys."
license: MIT
compatibility: "Requires Copado CI/CD access for the user story's pipeline. Validation promotions do not deploy. Do not print credentials or tokens."
metadata:
  author: "Austin Rose"
  version: "0.1.0"
  domain: "copado-cicd"
---

# Commit and Validate

Every time the user commits changes to a user story, finish the full chain below without asking for further prompting. Validation never deploys.

## Workflow

1. **Identify the story.** Get the user story ID (US-XXXXXXX) from the request. If it is missing, ask once.
2. **Commit.** Run `copado_cicd_commit_metadata` for the story with the requested changes. Capture the commit job execution ID.
3. **Wait for the commit job.** Use `copado_cicd_wait_for_job_execution`. If it fails, run `copado_cicd_analyze_job_execution`, report the root cause, and stop. Do not promote.
4. **Complete automated quality gates.** Read the pipeline for the story's project and its source environment (`copado_cicd_list_pipelines`, `copado_cicd_get_record_information`). Identify the automated quality gates configured (for example static code analysis, Apex tests, and automated test steps). Make sure each gate finishes and passes. Wait on any gate job with `copado_cicd_wait_for_job_execution`. If a gate fails, analyze it, report it, and stop.
5. **Run a validation promotion.** Use `copado_cicd_promote_user_story` with validation only (deployment disabled) to the next environment in the pipeline. Wait for the job and report the result.
6. **Report.** Give a short summary: commit result, each quality gate and its status, validation result, and links or IDs. On failure, give the cause and a suggested fix.

## Rules

- Never perform a real deployment. Validation only. A deploying promotion needs a separate explicit request.
- Stop at the first failing step. Never skip a failed gate to reach validation.
- Do not create duplicate promotions. Check for an existing in-progress promotion for the story first.
- Do not retry a failed step automatically more than once, and only for clearly transient errors.
- Never expose credentials or tokens in output.
- If the pipeline has no automated quality gates, say so and continue to validation.

## Output format

Use a canvas summary table with columns Step, Status, Details for the commit, gates, and validation. Keep prose brief.
