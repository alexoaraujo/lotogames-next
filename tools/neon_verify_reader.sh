#!/usr/bin/env bash
set -euo pipefail
: "${PGHOST:?}" "${PGDATABASE:?}" "${PGUSER:?}" "${PGPASSWORD:?}" "${LOTO_NEON_LAB_CONFIRM:?}"
[[ "$LOTO_NEON_LAB_CONFIRM" == 'verify-lotogames-etapa11' && "$PGDATABASE" == 'loto_audit' && "$PGHOST" == 'ep-morning-feather-b6tdnerz.c-2.sa-east-1.aws.neon.tech' && "$PGUSER" == 'loto_lab_reader' ]] || { echo 'Target or role rejected'; exit 1; }
export PGSSLMODE=verify-full PGOPTIONS='-c default_transaction_read_only=on'
export PGSSLROOTCERT=/etc/ssl/certs/ca-certificates.crt
[[ -s "$PGSSLROOTCERT" ]] || { echo 'System CA bundle missing'; exit 1; }
cd "$(dirname "$0")/.."
[[ "$(psql -X -v ON_ERROR_STOP=1 -Atc "SELECT current_database()='loto_audit' AND current_user='loto_lab_reader' AND current_setting('server_version_num')::int/10000=18 AND NOT r.rolsuper AND NOT r.rolcreatedb AND NOT r.rolcreaterole AND NOT r.rolbypassrls AND NOT pg_has_role(current_user,'loto_audit_owner','MEMBER') FROM pg_roles r WHERE rolname=current_user")" == t ]]
[[ "$(psql -X -v ON_ERROR_STOP=1 -Atc "SELECT NOT has_table_privilege(current_user,'identity.player','INSERT') AND NOT has_table_privilege(current_user,'identity.lab_profile','UPDATE') AND NOT has_table_privilege(current_user,'accounting.entry','DELETE') AND NOT has_schema_privilege(current_user,'catalog','CREATE') AND NOT has_function_privilege(current_user,'catalog.lab_review_transition(uuid,text,text,int)','EXECUTE') AND NOT has_schema_privilege(current_user,'payments','USAGE') AND NOT has_schema_privilege(current_user,'affiliates','USAGE')")" == t ]]
psql -X -v ON_ERROR_STOP=1 -AtF '|' -c "SELECT table_schema||'.'||table_name,string_agg(column_name,',' ORDER BY ordinal_position) FROM information_schema.columns WHERE table_schema IN ('identity','catalog','games','accounting','audit','migration','payments','affiliates') GROUP BY table_schema,table_name ORDER BY 1" | python tools/verify_neon_reader.py
[[ "$(psql -X -v ON_ERROR_STOP=1 -Atc "SELECT count(*)=1 AND bool_and(balanced) FROM accounting.v_journal_reconciliation")" == t ]]
echo 'Read-only verification passed; no DDL or DML executed.'
