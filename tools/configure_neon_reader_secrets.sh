#!/usr/bin/env bash
# Do not paste credentials into chat or commit them. gh reads them via stdin.
set -euo pipefail
set +x # Prevent trace logging of credentials even if invoked with bash -x.
repo=alexoaraujo/lotogames-next
[[ "$(gh api "repos/$repo" --jq '.private and (.full_name == "alexoaraujo/lotogames-next")')" == true ]]
[[ "$(gh api "repos/$repo/actions/permissions" --jq .enabled)" == false ]] || { echo 'Disable Actions while configuring secrets'; exit 1; }
read -rs -p 'Password of loto_lab_reader (Neon etapa-11 only): ' password; printf '\n'
[[ -n "$password" ]] || { echo 'Missing password'; exit 1; }
trap 'unset password connection' EXIT
# Npgsql connection string quoting: double quoted value with doubled quotes.
escaped=${password//\"/\"\"}
connection="Host=ep-morning-feather-b6tdnerz.c-2.sa-east-1.aws.neon.tech;Database=loto_audit;Username=loto_lab_reader;Password=\"$escaped\";SSL Mode=VerifyFull"
printf %s "$password" | gh secret set LOTO_NEON_READER_PASSWORD --repo "$repo"
printf %s "$connection" | gh secret set LOTO_NEON_LAB_DB_READER --repo "$repo"
unset escaped password connection
echo 'Both reader secrets configured. Actions remains disabled.'
