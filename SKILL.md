---
name: develop-skill
description: Turn a requirement or reviewed OpenSpec change in the AI coding workspace into a reviewer technical design, test-first implementation in child worktrees, and verified dev or test delivery.
---

Use the control repository to coordinate the change and the affected child worktrees to implement it. Read the control workspace's `AGENTS.md`, `repositories/index.md`, and `knowledge/technology/multi-repo-change-workflow.md`. Resolve inventory checkouts from the primary control checkout and OpenSpec artifacts and knowledge from the control worktree. Read `knowledge/technology/develop/index.md` when present for workspace development materials.


## Check the environment

Before planning, run `python3 <skill-dir>/scripts/check_environment.py` from the AI coding control checkout or worktree. Use the directory that contains this `SKILL.md` for `<skill-dir>`. Pass `--change <id>` when resuming a change. When creating a control worktree, run the check there before drafting artifacts.

Resolve a failed check before creating artifacts or editing code. If the recorded schema lacks the technical design gate, agree on a migration before editing it. If the check finds no project coding rules, report that and use the child repository's instructions and tooling. Read any discovered rules that apply to the affected repositories. Use the technical design template reported for the control worktree.

## Plan and review

1. For a new requirement, create the control worktree and use the OpenSpec schema verified by the environment check. For an existing change, inspect its status and preserve its artifacts.
2. Inspect affected child primary checkouts read-only. Read applicable project Markdown under the control worktree's `knowledge/technology/develop/coding-rules/` recursively, skipping its root README. If the folder has no project rule files, use `knowledge/technology/coding-rules/`. Also read each affected repository's instructions. Use the rule files' declared scopes. Files without a scope apply across repositories. Resolve material conflicts before the affected edit.
3. For `tech-design`, read `openspec instructions tech-design --change <id> --json` and its completed dependencies. Use the first available Markdown outline in the control worktree at `knowledge/technology/develop/tech-design.md` or `knowledge/technology/templates/tech-design.md`. Use the CLI template if both overrides are absent. Report an unreadable or empty override. Write at the resolved OpenSpec path. Explain the proposed flow, decisions, repository and contract impact, acceptance tests, and rollout and rollback. Link the standard artifacts for supporting detail.
4. Confirm the design and affected repository set through the workspace review. Explicit authorization already given for the reviewed scope carries forward. If the scope changes materially, return to that review before adding another child.

## Program slices

When delivery.md identifies a program, read its linked program.md, slices.md and decisions.md before design and again before implementation. Match the approved scope, prerequisite evidence, slice ID and shared contract versions to the design. A missing plan decision, blocked slice or mismatch pauses affected work. Return a proposed contract change with owner, consumers and dependent IDs to program planning before editing. Resume only after applicable program and slice reviews. Keep ordinary changes on the existing path.

## Implement with TDD

1. Create or reuse a child worktree for each reviewed repository. Check the recorded branch, exact base commit, and requested worktree path against Git before creating or reusing it. Record the repository, base revision, change branch, worktree path, responsibilities, and OpenSpec tasks in the control change. Read the child worktree's own instructions before editing.
2. For each testable behavior change, use the child's existing runner and fixtures. Write a focused unit test first and run it against the current code. Record the expected behavior-related failure. Fix setup issues if they prevent that check. Implement the smallest change that passes, rerun the test, and refactor with tests green. For a task with no unit-testable behavior, record the appropriate verification instead.
3. Run the relevant child and cross-repository checks, including contract compatibility where applicable. Update tasks with evidence and retain remaining failures or blockers.

## Publish and verify

Use the child's documented release command or CI workflow for the authorized dev or test target. Resolve the actual target and source revision before invoking it. For a triggered build or deploy, wait for its result, run the documented smoke checks, and record the environment, deployed revision, run or release reference, and smoke outcome in the control change. Use the service's documented recovery path if needed and authorized.

If target, access, authorization, or prerequisite checks are missing, record the concrete blocker and leave deployment pending. Keep publication scoped to dev and test. Hand back the worktree and verification state with the OpenSpec change.
