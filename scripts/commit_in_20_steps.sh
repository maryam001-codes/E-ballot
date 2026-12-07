#!/usr/bin/env bash
set -euo pipefail

BRANCH="$(git branch --show-current)"
if [[ -z "$BRANCH" || "$BRANCH" == "main" || "$BRANCH" == "master" ]]; then
  echo "Stop: switch to a feature branch before creating these commits. Current branch: ${BRANCH:-detached HEAD}" >&2
  exit 1
fi
if ! git diff --cached --quiet; then
  echo "Stop: the Git index already contains staged changes. Commit or unstage them first." >&2
  exit 1
fi
if [[ -z "$(git config user.name || true)" || -z "$(git config user.email || true)" ]]; then
  echo "Set your Git author name and email before running this script." >&2
  exit 1
fi

START="$(git rev-parse HEAD)"
commit() {
  local message="$1"; shift
  git add -- "$@"
  git commit -m "$message"
}

echo "Creating 20 feature commits on ${BRANCH}..."

commit "docs: document Stitch design system and MVP requirements" \
  docs/design-reference.md docs/requirements.md design/stitch-reference.zip
commit "chore: configure dependencies and environment" \
  requirements.txt .env.example .gitignore
commit "feat: configure SQLite and SQLAlchemy database" app/database.py
commit "feat: define voter election candidate and ballot models" app/models.py
commit "feat: add password hashing and receipt generation" app/security.py
commit "feat: seed role-based demonstration accounts and election" app/seed.py
commit "feat: implement role-based application workflows" app/main.py
commit "feat: add shared responsive page shell and navigation" templates/base.html
commit "feat: build Stitch-inspired public landing page" templates/index.html
commit "feat: implement sign-in and voter registration pages" templates/auth/login.html templates/auth/register.html
commit "feat: add eligible elections screen" templates/voter/elections.html
commit "feat: add election details and candidate list" templates/voter/election.html
commit "feat: implement ballot selection screen" templates/voter/ballot.html
commit "feat: add ballot review and final confirmation screen" templates/voter/review.html
commit "feat: add blinded vote receipt screen" templates/voter/receipt.html
commit "feat: display published election results" templates/voter/results.html
commit "feat: add candidate status and manifesto portal" templates/candidate/dashboard.html
commit "feat: add administrator election overview and creation" templates/admin/overview.html templates/admin/create_election.html
commit "feat: add voter candidate and results administration screens" templates/admin/voters.html templates/admin/candidates.html templates/admin/results.html

# The final commit includes presentation, tests, documentation, and removal of the old starter routes.
git add -- static/css/style.css static/js/app.js tests README.md scripts/commit_in_20_steps.sh
git add -u -- app templates
git commit -m "test: verify workflows and finish responsive Stitch implementation"

COUNT="$(git rev-list --count "${START}..HEAD")"
if [[ "$COUNT" != "20" ]]; then
  echo "Expected 20 new commits, but created ${COUNT}." >&2
  exit 1
fi

echo "Created exactly 20 commits on ${BRANCH}. Review with: git log --oneline -20"
echo "No push was performed. Push only after reviewing your branch."
