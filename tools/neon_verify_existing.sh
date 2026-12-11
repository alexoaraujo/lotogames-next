#!/usr/bin/env bash
# Separate from fresh installation; never replay migrations on an installed branch.
set -euo pipefail
: "${PGHOST:?Dedicated direct endpoint required}"
: "${PGDATABASE:?Database required}"
: "${PGUSER:?Role required}"
: "${PGPASSWORD:?Password required}"
: "${LOTO_NEON_LAB_CONFIRM:?Confirmation required}"
[[ "$LOTO_NEON_LAB_CONFIRM" == 'verify-lotogames-etapa11' && "$PGDATABASE" == 'loto_audit' && "$PGHOST" == 'ep-morning-feather-b6tdnerz.c-2.sa-east-1.aws.neon.tech' ]] || { echo 'Target rejected'; exit 1; }
export PGSSLMODE=verify-full
cd "$(dirname "$0")/.."
[[ "$(psql -X -v ON_ERROR_STOP=1 -Atc "SELECT current_database()='loto_audit' AND current_setting('server_version_num')::int/10000=18")" == t ]]
psql -X -v ON_ERROR_STOP=1 -AtF '|' -c "SELECT table_schema||'.'||table_name,string_agg(column_name,',' ORDER BY ordinal_position) FROM information_schema.columns WHERE table_schema IN ('identity','catalog','games','accounting','payments','affiliates','migration','audit') GROUP BY table_schema,table_name ORDER BY 1" | python tools/verify_neon_schema.py
psql -X -v ON_ERROR_STOP=1 -f db/tests/etapa11_assertions.sql
psql -X -v ON_ERROR_STOP=1 -f db/tests/etapa12_persistence_assertions.sql
