-- Etapa 10: extensões de laboratório, sem credenciais ou valores reais.
BEGIN;
CREATE TABLE identity.lab_profile (
 subject text PRIMARY KEY CHECK(subject IN ('admin','auditor')),
 display_alias text NOT NULL CHECK(display_alias ~ '^DEMO-[A-Za-z0-9_-]{1,40}$'),
 revision integer NOT NULL DEFAULT 1 CHECK(revision>0), updated_at timestamptz NOT NULL DEFAULT now()
);
INSERT INTO identity.lab_profile(subject,display_alias) VALUES ('admin','DEMO-Admin'),('auditor','DEMO-Auditor');
-- Versões são rascunhos sem regras operacionais. UNIQUE existente protege concorrência.
CREATE TABLE catalog.lab_version_note (
 config_id uuid PRIMARY KEY REFERENCES catalog.config_version(id),
 note text NOT NULL CHECK(length(note) BETWEEN 1 AND 200),
 author_subject text NOT NULL REFERENCES identity.lab_profile(subject)
);
COMMIT;
