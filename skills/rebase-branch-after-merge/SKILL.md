---
name: rebase-branch-after-merge
description: >
  Clean up a feature branch that has accumulated merge commits, package-lock churn,
  and unrelated diffs from merging main/development. Creates a fresh branch from the
  PR's base branch and copies over only the actual feature files, producing a minimal
  diff. Use this skill whenever the user says things like "clean up the PR diff",
  "too many changes in the PR", "rebase after merge", "PR has too many lines changed",
  "remove merge artifacts from branch", or when a PR shows thousands of lines of
  unrelated changes from merge commits.
---

# Rebase Branch After Merge

Cleans up a feature branch that accumulated bloat from merge commits (package-lock.json churn, formatting changes, CI config diffs, etc.) by recreating it cleanly on top of the base branch with only the actual feature files.

## When to use

- PR diff shows thousands of lines from `package-lock.json`, `Dockerfile`, CI configs, etc. that aren't part of the feature
- Branch has many merge commits pulling in unrelated changes from main/development
- User wants a minimal, review-friendly PR diff

## Workflow

### 1. Identify the base branch

```bash
gh pr view --json baseRefName --jq '.baseRefName'
```

If no PR exists, ask the user which branch to rebase onto. Fall back to `development` or `main` if they're unsure.

### 2. Fetch and show current bloat

```bash
git fetch origin <base>
git diff origin/<base> --stat
```

Show the user the full diff stat so they can see the problem.

### 3. Identify actual feature files

Feature files are those changed in non-merge commits authored by the current git user:

```bash
git log --no-merges --author="$(git config user.name)" --diff-filter=ACMR --name-only --pretty=format: origin/<base>..HEAD | sort -u | grep -v '^$'
```

Show this list to the user. Ask them to confirm these are the files they want to keep. They may want to exclude some (e.g., formatting-only changes they made) or include others.

### 4. Stash uncommitted work

```bash
git stash -u
```

This preserves any work-in-progress. If the rebase fails for any reason, the stash is still safe.

### 5. Create clean branch

```bash
# Rename current branch to preserve it
git branch -m <branch> <branch>-old

# Create fresh branch from base
git checkout -b <branch> origin/<base>

# Copy only feature files from old branch
git checkout <branch>-old -- <file1> <file2> ...
```

### 6. Commit

Create a single clean commit with a meaningful message that covers all the feature changes. Use the original commit messages for context.

### 7. Show result and confirm

```bash
git diff origin/<base> --stat
```

Show the before/after comparison so the user can verify the diff is now minimal.

### 8. Push (only after user confirms)

Ask the user explicitly before force pushing. This is destructive to remote history.

```bash
git push --force-with-lease origin <branch>
```

Always use `--force-with-lease`, never `--force`.

### 9. Clean up

```bash
git branch -D <branch>-old
git stash pop  # if we stashed earlier
```

## Important safety rules

- **Always `git stash -u` before starting** — preserves uncommitted work including untracked files
- **Always use `--force-with-lease`** — prevents overwriting commits someone else pushed
- **Always show the file list and ask for confirmation** before creating the clean branch
- **Always show the final diff stat** before pushing
- **Always ask before force pushing** — never auto-push
- **Keep the `-old` branch** until the push succeeds — delete it only after confirmation
- If anything goes wrong, the user can recover from `<branch>-old` and `git stash pop`
