# Git Workflow Skill

## Keywords

feature branch, git branch, commit, push, PR, merge, squash merge, conflict, rebase, Jira, branch protection

## Overview

Use for git operations: branching, commits, push, PR, merge, conflict resolution, and post-merge cleanup. Customize `config/git_config.yaml` for base_branch and protected_branches. Workflow stops at feature-branch push; user creates PR manually.

## When to use

- Creating or switching branches
- Commit and push
- PR creation (output markdown; user creates manually)
- Merge conflicts or rebase
- Parallel branch workflows
- Post-merge cleanup

## Workflow

### Feature branch flow

1. Start from fresh base: `git checkout <base_branch> && git fetch origin && git reset --hard origin/<base_branch>`
2. Create branch: `git checkout -b <branch_name>` (e.g. `ESSCOM-15xxxx-create-post-xxxxx-xxxx-api`)
3. Make changes, commit, push: `git push -u origin <branch_name>`
4. Create PR: output markdown per `config/pr_template.md`; user creates PR manually
5. After merge: cleanup per "Squash merge behavior" below

### Jira conventions

- **Branch name**: `{jira_ticket}-{short_description_slug}` — ticket keeps case; slug = lowercase, spaces → hyphens
- **First commit**: `{jira_ticket}: {short_description}` — preserve case
- **Follow-up commits**: `{type}: {short description}` — types: Minor Changes, Bug fix, PR feedback, Refactor, Docs, Test

### Conflict resolution

1. `git fetch origin && git rebase origin/<base_branch>`
2. Resolve conflicts or `git rebase --skip` for already-applied commits
3. Verify: `git diff origin/<base_branch>...HEAD --stat`
4. Force push: `git push --force-with-lease origin <branch_name>`

### Post-merge (squash merge)

1. Delete feature branch: `git branch -D <branch_name> && git push origin --delete <branch_name>`
2. Reset base: `git fetch origin && git reset --hard origin/<base_branch>`
3. Never use `git pull` after squash merge

## Output format

- **PR body**: Use `config/pr_template.md` (Summary, Changes, Testing, Checklist)
- **Commit message**: `{jira_ticket}: {short_description}` for first; `{type}: {short description}` for follow-ups

## Examples

| Scenario | Action |
|----------|--------|
| New feature | Create branch, commit, push; output PR markdown |
| PR conflicts | Rebase onto base; resolve; force push |
| After squash merge | Delete branch; reset base; fetch |
| Parallel engineers | Each on separate branch; merge PRs one at a time on GitHub |

## Edge cases

| Case | Handling |
|------|----------|
| No jira_ticket | Ask user for jira_ticket and short_description |
| Protected branch push | Blocked; use feature branch + PR |
| Cherry-pick done | Never merge after cherry-pick; duplicate content |
| Rebase "no changes" | Run `git rebase --skip` if commit already in base |

## When NOT to use

- Approving PRs (user does manually)
- Merging PRs (user does manually)
- General project status (use get_workspace_status)

## Rules reference

See `.cursor/rules/git-workflow.mdc` for full rules.

## Completion criteria

- Feature branches deleted (local + remote)
- Local base matches origin/<base_branch>
- `git status` shows clean working tree
