#!/usr/bin/env bash
# Run on a trusted workstation, with GitHub CLI authenticated to the owner account.
# Never modifies billing, legacy repo, or remote refs via force push.
set -euo pipefail
repo=alexoaraujo/lotogames-next
url=https://github.com/$repo.git
: "${LOTO_PUBLISH_CONFIRM:?Set LOTO_PUBLISH_CONFIRM=publish-private-with-actions-disabled}"
[[ "$LOTO_PUBLISH_CONFIRM" == publish-private-with-actions-disabled ]]
command -v gh >/dev/null && command -v git >/dev/null
cd "$(dirname "$0")/.."
[[ -z "$(git status --porcelain)" ]] || { echo 'Working tree must be clean'; exit 1; }
[[ "$(git branch --show-current)" == modernizacao/etapa-14 ]] || { echo 'Wrong branch'; exit 1; }
[[ "$(gh api "repos/$repo" --jq '.private and (.full_name == "alexoaraujo/lotogames-next")')" == true ]] || { echo 'Private target not confirmed'; exit 1; }
# Earlier commits include push triggers. Do not accidentally spend Actions quota.
[[ "$(gh api "repos/$repo/actions/permissions" --jq .enabled)" == false ]] || { echo 'Disable repository Actions in Settings before publishing historical branches.'; exit 1; }
base12=6f5d48c5c8486c96d61c0d629ce08bf5c2d4d21b
base13=6d6d39650e1c5725fc0c36650661b19948bebd45
head=$(git rev-parse HEAD)
git merge-base --is-ancestor "$base12" "$base13"
git merge-base --is-ancestor "$base13" "$head"
# Refuse an existing divergent history, or any unfamiliar branches.
remote_refs=$(git ls-remote --heads "$url")
while read -r sha ref; do
  [[ -z "$sha" ]] && continue
  case "$ref" in
    refs/heads/modernizacao/etapa-12) expected=$base12;;
    refs/heads/modernizacao/etapa-13) expected=$base13;;
    refs/heads/modernizacao/etapa-14|refs/heads/main) expected=$head;;
    *) echo "Unrecognized remote ref: $ref"; exit 1;;
  esac
  [[ "$sha" == "$expected" ]] || { echo "Divergent remote ref: $ref"; exit 1; }
done <<< "$remote_refs"
git push --atomic "$url" \
  "$base12:refs/heads/modernizacao/etapa-12" \
  "$base13:refs/heads/modernizacao/etapa-13" \
  "$head:refs/heads/modernizacao/etapa-14" \
  "$head:refs/heads/main"
git ls-remote --heads "$url"
echo 'History sent. Actions remains disabled. Verify billing before enabling it.'
