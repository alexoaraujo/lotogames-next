-- PostgreSQL 18, banco sintético. Subtransação com rollback intencional.
DO $$
DECLARE rid uuid; k uuid:=gen_random_uuid(); n int; actual text; current_rev int;
BEGIN
 BEGIN
  INSERT INTO identity.player(public_alias,synthetic,registration_key) VALUES ('DEMO-etapa12',true,k) ON CONFLICT(registration_key) DO NOTHING RETURNING id INTO rid;
  IF rid IS NULL THEN RAISE EXCEPTION 'registration insert'; END IF;
  INSERT INTO identity.player(public_alias,synthetic,registration_key) VALUES ('DEMO-etapa12',true,k) ON CONFLICT(registration_key) DO NOTHING;
  GET DIAGNOSTICS n=ROW_COUNT;
  IF n<>0 THEN RAISE EXCEPTION 'registration retry'; END IF;
  SELECT public_alias INTO actual FROM identity.player WHERE registration_key=k;
  IF actual IS DISTINCT FROM 'DEMO-etapa12' THEN RAISE EXCEPTION 'registration lookup'; END IF;
  SELECT revision INTO current_rev FROM identity.lab_profile WHERE subject='auditor';
  UPDATE identity.lab_profile SET display_alias='DEMO-etapa12',revision=revision+1 WHERE subject='auditor' AND revision=current_rev;
  GET DIAGNOSTICS n=ROW_COUNT; IF n<>1 THEN RAISE EXCEPTION 'profile update'; END IF;
  UPDATE identity.lab_profile SET display_alias='DEMO-etapa12',revision=revision+1 WHERE subject='auditor' AND revision=current_rev;
  GET DIAGNOSTICS n=ROW_COUNT; IF n<>0 THEN RAISE EXCEPTION 'stale revision accepted'; END IF;
  BEGIN
   INSERT INTO accounting.entry(journal_id,account_id,unit,amount) VALUES('80000000-0000-4000-8000-000000000001','70000000-0000-4000-8000-000000000001','CREDIT',0.5);
   RAISE EXCEPTION 'fractional credit accepted';
  EXCEPTION WHEN check_violation THEN NULL; END;
  RAISE EXCEPTION USING ERRCODE='PZ012', MESSAGE='Intentional rollback after 6 checks';
 EXCEPTION WHEN SQLSTATE 'PZ012' THEN NULL;
 END;
END $$;
