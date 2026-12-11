---
name: copado-back-deploy-analysis
description: "Process for back deploying (back promoting) changes from higher environments such as main or production down to lower environments such as dev or integration, and cleaning up lower environments. Use whenever the user mentions back deploy, back promotion, syncing or refreshing dev or sandbox branches from main, drift between environments, or cleaning up lower environments. Analyzes the real branch delta before any promotion is created."
license: MIT
compatibility: "Requires Git, Python 3, and read access to the pipeline repository. Analysis is read-only until the user approves a back promotion. Do not print credentials."
metadata:
  author: "Austin Rose"
  version: "0.1.0"
  domain: "copado-cicd"
---

# Back Deploy Analysis

Analyze the real difference between a lower and a higher environment branch before back promoting, so the user knows what will land, what conflicts, and what must be cleaned up. Never promote on assumption.

## Process

1. **Identify the environments and branches.** Use the pipeline (`copado_cicd_list_pipelines`, load `copado-release`) to map each environment to its Git branch. Confirm the lower and upper pair with the user if more than one lower environment exists.
2. **Fetch real branches.** Clone or use the connected repo, then `git fetch origin <lower> <upper>`. Work from the actual remote refs, not from memory or Copado record data alone. Everything in this analysis is read-only.
3. **Run the delta script.** The helper is [scripts/branch_delta.py](scripts/branch_delta.py). Run it from the skill directory:
   `python3 scripts/branch_delta.py <repo_dir> origin/<lower> origin/<upper>`
   Add `--story-regex` if story IDs are not `US-\d+`, and `--json` for machine output. It reports:
   - commits on the upper branch missing from the lower, attributed to user stories
   - components per story, and stories that share components (conflict risk)
   - custom fields that exist only on the upper branch, and changed files that reference them (dependency risk)
   - the reverse delta: commits only on the lower branch, which a back promotion does not carry
4. **Verify the script's hints (REQUIRED, never skip).** The script only does text matching, so its dependency output is a list of leads, not findings. Do not group stories until this step is complete.
   - For every changed file flagged "verify object", open it with `git show <upper>:<path>` and confirm which object each field reference belongs to (for example `Egg__c.Expiration_Date__c` versus a field of the same name on another object). Record the result as confirmed or false positive.
   - Open the metadata of each story in a shared-component overlap and confirm what actually overlaps (for example, which profile permissions, layout sections, or flow elements), not just the file name.
   - Look for dependencies the script cannot see: Apex or flow references to custom objects, LWC imports of Apex methods or fields, permission sets and profiles granting access to new fields, validation rules and layouts using new fields, and lookup or parent-child relationships.
   - Check for deleted and renamed components (`git diff --name-status <lower>...<upper>`, status `D` or `R`), since the script only inspects added and modified files.
   - Produce a verification table with columns: file, referenced component, verified object, owning story, result. Anything you cannot resolve goes under "Unverified" in the report.
5. **Cross-check Copado (REQUIRED).** For each story found, use `copado_query_cicd_data` or `copado_cicd_get_record_information` to get its status, environment, and whether it is already in a promotion (which one, and its status). Flag status values that disagree with Git (for example a story with commits on the upper branch that is still To Do). Flag commits with no story (hotfixes made directly on a branch) and list them explicitly in the report.
6. **Report findings before acting.** Do not report until steps 4 and 5 are complete. Include the verification table from step 4. Lead with the deployment plan table described under "Deployment plan format" below, then summarize: overlaps, missing dependencies (include the story that owns a referenced field), lower-only work that will remain or be at risk, and a recommendation.
7. **Get explicit approval,** then follow `copado-release` to create the back promotion. Validate before deploying, and prefer one promotion per dependency group when stories overlap.
8. **Clean up lower environments** only after the back promotion succeeds and the user confirms the list. Candidates: stale feature branches, stories already merged upstream, orphaned or abandoned stories, and lower-only metadata superseded by the upper branch. Do not delete anything unconfirmed. List each item and its evidence first.
9. **Re-run the script** after the back promotion. The forward delta should be empty or only contain items intentionally held back.

## Deployment plan format

The user wants to see, at a glance, which stories belong together and in what order to act, in case they do not deploy everything at once. Always deliver this as a real table filled with actual data, never a mock layout or placeholders, and never only a prose list.

- Build the table from verified data only. If the data from a previous run is gone (compaction, new session), re-run steps 2 to 5 instead of reconstructing from memory.
- One row per user story. Columns: Step, Group, User story (ID), What it does (Copado title), Key metadata, Why it goes here.
- Show the Step and Group value only on the first row of each group and leave it blank on the rest, since markdown cannot merge cells. Bold the group label. If the UI supports it, a canvas table with merged group cells is also fine.
- Always include the story ID and its title so the user never has to look up what an ID refers to.
- Number steps by deployment order. Order stories inside a group by dependency (for example the story that creates a field before the flow or layout that uses it, and the story that creates a component before stories that edit it). Mark groups that do not depend on each other as independent so the user can deploy them in any order or separately.
- Put stories with no overlap in a Standalone group, one promotion each.
- Under the table add: how to read it, shared components that need careful merging (for example profiles touched by many stories), Copado status mismatches against Git, lower-only work that a back promotion will not carry, and any verification gaps. Label groups provisional where hints remain unverified.
- Do not create promotions until the user approves.

## Rules

- Analysis is read-only. Creating promotions, deploying, or deleting branches needs user confirmation.
- Report what the real branches show. State plainly anything you could not verify.
- Never present dependency groups or deployment ordering that rest on unverified "verify object" hints. Either verify them or label the affected groups as provisional.
- Noting in the report that something was not verified does not replace verifying it. Verify first, and list only what remains impossible to verify.
- Lower-only commits are the user's in-flight work. Highlight them rather than overwriting.
