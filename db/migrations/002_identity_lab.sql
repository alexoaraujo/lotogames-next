-- Migration 002: synthetic identity only. Never apply to the historical databases.
BEGIN;
ALTER TABLE identity.player ADD COLUMN registration_key uuid;
ALTER TABLE identity.player ADD CONSTRAINT player_registration_key_unique UNIQUE(registration_key);
COMMIT;
