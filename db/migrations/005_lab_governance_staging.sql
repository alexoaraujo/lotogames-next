-- Etapa 11. Somente laboratório; não ativa configurações operacionais.
BEGIN;
CREATE TABLE catalog.lab_review (
 config_id uuid PRIMARY KEY REFERENCES catalog.lab_version_note(config_id),
 state text NOT NULL DEFAULT 'submitted' CHECK(state IN ('submitted','approved','published_demo','rejected')),
 revision integer NOT NULL DEFAULT 1 CHECK(revision>0),
 submitted_by text NOT NULL REFERENCES identity.lab_profile(subject),
 reviewed_by text REFERENCES identity.lab_profile(subject),
 published_by text REFERENCES identity.lab_profile(subject),
 updated_at timestamptz NOT NULL DEFAULT now(),
 CHECK(reviewed_by IS NULL OR reviewed_by<>submitted_by),
 CHECK((state='submitted' AND reviewed_by IS NULL AND published_by IS NULL) OR
       (state IN ('approved','rejected') AND reviewed_by IS NOT NULL AND published_by IS NULL) OR
       (state='published_demo' AND reviewed_by IS NOT NULL AND published_by IS NOT NULL))
);
CREATE TABLE identity.lab_session_grant (
 subject text NOT NULL REFERENCES identity.lab_profile(subject),
 session_id uuid NOT NULL REFERENCES games.session(id),
 PRIMARY KEY(subject,session_id)
);
-- Second synthetic session has no auditor grant: real negative authorization test.
INSERT INTO games.session(id,player_id,config_id,state,opened_at,closed_at) VALUES ('50000000-0000-4000-8000-000000000002','30000000-0000-4000-8000-000000000001','20000000-0000-4000-8000-000000000001','closed','2004-01-01T11:00:00Z','2004-01-01T11:05:00Z');
INSERT INTO identity.lab_session_grant(subject,session_id) SELECT 'auditor',id FROM games.session WHERE id='50000000-0000-4000-8000-000000000001';
CREATE TABLE migration.synthetic_stage (
 batch_id uuid NOT NULL REFERENCES migration.batch(id),
 source_table text NOT NULL CHECK(source_table='JOGADOR'),
 row_number bigint NOT NULL CHECK(row_number>0),
 legacy_id text NOT NULL CHECK(legacy_id ~ '^DEMO-[0-9]{1,12}$'),
 alias text NOT NULL CHECK(alias ~ '^DEMO-[A-Za-z0-9_-]{1,40}$'),
 row_hash text NOT NULL CHECK(row_hash ~ '^[0-9a-f]{64}$'),
 PRIMARY KEY(batch_id,source_table,row_number), UNIQUE(batch_id,source_table,legacy_id)
);
-- A transição depende da identidade da aplicação autenticada. Não conceder EXECUTE a usuários externos.
CREATE FUNCTION catalog.lab_review_transition(p_id uuid,p_action text,p_subject text,p_revision int)
RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE v_changed boolean := false;
BEGIN
 IF p_action='submit' AND p_subject='admin' AND p_revision=0 THEN
  INSERT INTO catalog.lab_review(config_id,submitted_by)
  SELECT n.config_id,p_subject FROM catalog.lab_version_note n JOIN catalog.config_version v ON v.id=n.config_id
  WHERE n.config_id=p_id AND n.author_subject=p_subject AND v.status='draft'
  ON CONFLICT(config_id) DO NOTHING;
  v_changed := FOUND;
 ELSIF p_action IN ('approve','reject') AND p_subject='auditor' THEN
  UPDATE catalog.lab_review SET state=CASE WHEN p_action='approve' THEN 'approved' ELSE 'rejected' END,
   reviewed_by=p_subject,revision=revision+1,updated_at=now()
  WHERE config_id=p_id AND state='submitted' AND revision=p_revision AND submitted_by<>p_subject;
  v_changed := FOUND;
 ELSIF p_action='publish_demo' AND p_subject='admin' THEN
  UPDATE catalog.lab_review SET state='published_demo',published_by=p_subject,revision=revision+1,updated_at=now()
  WHERE config_id=p_id AND state='approved' AND revision=p_revision AND submitted_by=p_subject;
  v_changed := FOUND;
 END IF;
 IF v_changed THEN
  INSERT INTO audit.event(event_kind,correlation_id,payload)
  VALUES('lab.catalog.'||p_action,gen_random_uuid(),jsonb_build_object('configId',p_id,'subject',p_subject,'expectedRevision',p_revision));
 END IF;
 RETURN v_changed;
END;
$$;
REVOKE ALL ON FUNCTION catalog.lab_review_transition(uuid,text,text,int) FROM PUBLIC;
COMMIT;
