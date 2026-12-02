#!/usr/bin/env bash
# Rebuild docs/index.html from results/, commit it to main, and copy docs/ to the gh-pages branch.
set -euo pipefail
python3 scripts/build_demo.py
git add docs
git commit -qm "Rebuild the demo page from the latest results" || true
for i in 1 2 3; do git pull -q --rebase origin main && git push -q origin HEAD:main && break; sleep 5; done
git fetch -q origin gh-pages || true
parent=$(git rev-parse -q --verify origin/gh-pages || true)
c=$(git commit-tree "$(git rev-parse HEAD:docs)" ${parent:+-p "$parent"} -m "Publish the demo page")
git push -q origin "$c:refs/heads/gh-pages"
