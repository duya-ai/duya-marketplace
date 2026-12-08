---
name: github-workflows
description: Review GitHub pull requests, inspect CI, and prepare repository updates with tools already authorized by the user.
---

# GitHub workflows

Identify the repository and the exact branch, pull request, or commit before
making changes. Use the GitHub connector or `gh` only if already available in
the authorized environment. Do not request a raw token in chat or copy secrets
into a repository.

For reviews, inspect the diff and the checks for the reviewed commit. Report
concrete findings with paths or links and distinguish a failed check from one
that has not run. For CI failures, identify the failing job and the first
actionable error before recommending a fix. Confirm the destination branch
before publishing work and keep unrelated local edits out of commits.

This is workflow guidance, not a GitHub connection. Installation does not open
an account, authorize a connector, or start a service.
