#!/usr/bin/env bash
# Requires direct, dedicated connection via PG* env vars; never echoes a secret.
set -euo pipefail
: "${PGHOST:?Neon direct hostname required}"
: "${PGDATABASE:?Database required}"
: "${PGUSER:?Role required}"
: "${PGPASSWORD:?Password required}"
: "${LOTO_NEON_LAB_CONFIRM:?Set to dedicated-lotogames-etapa11 only after verifying branch}"
[[ "$LOTO_NEON_LAB_CONFIRM" == 'dedicated-lotogames-etapa11' && "$PGDATABASE" == 'loto_audit' && "$PGHOST" == *.neon.tech && "$PGHOST" != *-pooler* ]] || { echo 'Target rejected'; exit 1; }
export PGSSLMODE=verify-full
cd "$(dirname "$0")/.."
psql -X -v ON_ERROR_STOP=1 -Atc "SELECT current_database(),current_setting('server_version_num')" 
[[ "$(psql -X -Atc "SELECT current_setting('server_version_num')::int/10000")" == 18 ]]
[[ "$(psql -X -Atc "SELECT count(*) FROM information_schema.schemata WHERE schema_name IN ('identity','catalog','games','accounting','payments','affiliates','migration','audit')")" == 0 ]] || { echo 'Nonempty target; do not replay installation'; exit 1; }
for f in db/migrations/*.sql; do printf 'Applying %s\n' "$f"; psql -X -v ON_ERROR_STOP=1 -f "$f"; done
psql -X -v ON_ERROR_STOP=1 -f db/tests/etapa11_assertions.sql
# Staging is optional, explicitly invoked separately. No promotion to domain tables.
