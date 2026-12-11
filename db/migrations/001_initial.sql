-- PostgreSQL 18. Somente instalação nova de laboratório, sem dados reais.
BEGIN;
CREATE SCHEMA identity;
CREATE SCHEMA catalog;
CREATE SCHEMA games;
CREATE SCHEMA accounting;
CREATE SCHEMA payments;
CREATE SCHEMA affiliates;
CREATE SCHEMA migration;
CREATE SCHEMA audit;
CREATE TABLE identity.player (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), public_alias text NOT NULL CHECK(length(public_alias) BETWEEN 1 AND 80),
 created_at timestamptz NOT NULL DEFAULT now(), synthetic boolean NOT NULL CHECK(synthetic)
);
CREATE TABLE catalog.game_type(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), code text NOT NULL UNIQUE, display_name text NOT NULL);
CREATE TABLE catalog.config_version(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), game_type_id uuid NOT NULL REFERENCES catalog.game_type, version integer NOT NULL CHECK(version>0), effective_from timestamptz NOT NULL, config jsonb NOT NULL CHECK(jsonb_typeof(config)='object'), status text NOT NULL CHECK(status IN ('draft','archived')), UNIQUE(game_type_id,version));
CREATE TABLE games.session(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), player_id uuid NOT NULL REFERENCES identity.player, config_id uuid NOT NULL REFERENCES catalog.config_version, state text NOT NULL CHECK(state IN ('created','active','interrupted','closing','closed','unknown')), opened_at timestamptz NOT NULL, closed_at timestamptz, CHECK(closed_at IS NULL OR closed_at>=opened_at));
CREATE INDEX ON games.session(player_id,opened_at);
CREATE TABLE games.session_event(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), session_id uuid NOT NULL REFERENCES games.session, sequence_no integer NOT NULL CHECK(sequence_no>0), event_kind text NOT NULL, recorded_at timestamptz NOT NULL, payload jsonb NOT NULL, UNIQUE(session_id,sequence_no));
CREATE TABLE games.round(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), config_id uuid NOT NULL REFERENCES catalog.config_version, state text NOT NULL, scheduled_at timestamptz, legacy_state integer);
CREATE TABLE games.participation(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), round_id uuid NOT NULL REFERENCES games.round, player_id uuid NOT NULL REFERENCES identity.player, recorded_card_count integer NOT NULL CHECK(recorded_card_count>=0), UNIQUE(round_id,player_id));
CREATE TABLE games.play(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), session_id uuid NOT NULL REFERENCES games.session, occurred_at timestamptz NOT NULL, legacy_type integer, recorded_credit_amount bigint CHECK(recorded_credit_amount>=0));
CREATE INDEX ON games.play(session_id,occurred_at);
CREATE TABLE games.recorded_card(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), play_id uuid NOT NULL REFERENCES games.play, legacy_card_id text NOT NULL, numbers jsonb NOT NULL CHECK(jsonb_typeof(numbers)='array'), UNIQUE(play_id,legacy_card_id));
CREATE TABLE games.recorded_result(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), play_id uuid NOT NULL REFERENCES games.play, sequence_no integer NOT NULL CHECK(sequence_no>0), ball smallint NOT NULL CHECK(ball>0), UNIQUE(play_id,sequence_no), UNIQUE(play_id,ball));
CREATE TABLE games.recorded_prize(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), card_id uuid NOT NULL REFERENCES games.recorded_card, pattern_code integer, quantity numeric(20,4), unit text NOT NULL CHECK(unit IN ('BRL','CREDIT','PROMO_CREDIT','UNKNOWN')));
CREATE TABLE accounting.account(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), player_id uuid REFERENCES identity.player, code text NOT NULL, unit text NOT NULL CHECK(unit IN ('BRL','CREDIT','PROMO_CREDIT')), UNIQUE(id,unit), UNIQUE NULLS NOT DISTINCT(player_id,code,unit));
CREATE TABLE accounting.journal(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), source_key text NOT NULL UNIQUE, unit text NOT NULL CHECK(unit IN ('BRL','CREDIT','PROMO_CREDIT')), observed_at timestamptz NOT NULL, status text NOT NULL CHECK(status IN ('observed','quarantined')), UNIQUE(id,unit));
CREATE TABLE accounting.entry(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), journal_id uuid NOT NULL, account_id uuid NOT NULL, unit text NOT NULL, amount numeric(20,4) NOT NULL CHECK(amount<>0), CHECK(unit='BRL' OR amount=trunc(amount)), FOREIGN KEY(journal_id,unit) REFERENCES accounting.journal(id,unit), FOREIGN KEY(account_id,unit) REFERENCES accounting.account(id,unit));
CREATE INDEX ON accounting.entry(journal_id);
CREATE VIEW accounting.v_journal_reconciliation AS SELECT j.id,j.unit,count(e.id) AS entry_count,coalesce(sum(e.amount),0::numeric) AS balance, count(e.id)>=2 AND coalesce(sum(e.amount),0::numeric)=0 AS balanced FROM accounting.journal j LEFT JOIN accounting.entry e ON e.journal_id=j.id GROUP BY j.id,j.unit;
-- This view detects imbalance; posting and deferred balance enforcement are not implemented.
CREATE TABLE payments.payment_record(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), player_id uuid NOT NULL REFERENCES identity.player, source_key text NOT NULL UNIQUE, amount numeric(20,4) NOT NULL CHECK(amount>=0), currency text NOT NULL CHECK(currency='BRL'), legacy_status text, recorded_at timestamptz NOT NULL);
CREATE TABLE payments.payment_event(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), payment_id uuid NOT NULL REFERENCES payments.payment_record, source_event_key text NOT NULL UNIQUE, event_kind text NOT NULL, occurred_at timestamptz NOT NULL);
CREATE TABLE payments.withdrawal_record(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), player_id uuid NOT NULL REFERENCES identity.player, source_key text NOT NULL UNIQUE, amount numeric(20,4) NOT NULL CHECK(amount>=0), legacy_status text, recorded_at timestamptz NOT NULL);
CREATE TABLE affiliates.affiliate(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), source_key text NOT NULL UNIQUE, display_name text NOT NULL);
CREATE TABLE affiliates.event(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), affiliate_id uuid NOT NULL REFERENCES affiliates.affiliate, source_key text NOT NULL UNIQUE, action_code integer, occurred_at timestamptz);
CREATE TABLE affiliates.commission_record(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), affiliate_id uuid NOT NULL REFERENCES affiliates.affiliate, source_key text NOT NULL UNIQUE, observed_amount numeric(20,4), raw_amount_text text, status text NOT NULL CHECK(status IN ('observed','quarantined')));
CREATE TABLE migration.batch(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), source_system text NOT NULL, snapshot_sha256 text NOT NULL CHECK(snapshot_sha256 ~ '^[0-9a-f]{64}$'), started_at timestamptz NOT NULL DEFAULT now(), state text NOT NULL CHECK(state IN ('staged','validated','rejected')), UNIQUE(source_system,snapshot_sha256));
CREATE TABLE migration.legacy_row(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), batch_id uuid NOT NULL REFERENCES migration.batch, source_table text NOT NULL, row_number bigint NOT NULL CHECK(row_number>0), row_hash text NOT NULL CHECK(row_hash ~ '^[0-9a-f]{64}$'), sanitized_payload jsonb NOT NULL, UNIQUE(batch_id,source_table,row_number));
CREATE TABLE migration.id_map(source_system text NOT NULL, source_table text NOT NULL, legacy_id text NOT NULL, target_entity text NOT NULL, target_id uuid NOT NULL, batch_id uuid NOT NULL REFERENCES migration.batch, PRIMARY KEY(source_system,source_table,legacy_id,target_entity), UNIQUE(target_entity,target_id));
CREATE TABLE migration.exception(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), batch_id uuid NOT NULL REFERENCES migration.batch, source_table text NOT NULL, row_number bigint, reason_code text NOT NULL, evidence jsonb NOT NULL);
CREATE TABLE audit.event(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), event_kind text NOT NULL, correlation_id uuid NOT NULL, recorded_at timestamptz NOT NULL DEFAULT now(), payload jsonb NOT NULL);
CREATE TABLE audit.outbox(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), event_kind text NOT NULL, payload jsonb NOT NULL, created_at timestamptz NOT NULL DEFAULT now(), delivered_at timestamptz);
COMMIT;
