-- psql -v ON_ERROR_STOP=1 -f db/tests/etapa11_assertions.sql
-- Somente no banco dedicado de homologação. Todas as fixtures são revertidas.
BEGIN;
DO $$
DECLARE v_id uuid; v_batch uuid; v_status text; v_state text; v_count int;
BEGIN
 IF current_database()<>'loto_audit' THEN RAISE EXCEPTION 'Banco incorreto'; END IF;
 IF current_setting('server_version_num')::int / 10000 <> 18 THEN RAISE EXCEPTION 'PostgreSQL 18 obrigatório'; END IF;
 SELECT count(*) INTO v_count FROM information_schema.tables WHERE table_schema IN ('identity','catalog','games','accounting','payments','affiliates','migration','audit') AND table_type='BASE TABLE';
 IF v_count<>31 THEN RAISE EXCEPTION 'Esperadas 31 tabelas, obtidas %',v_count; END IF;
 INSERT INTO catalog.config_version(game_type_id,version,effective_from,config,status)
 SELECT id,2147483646,now(),'{"synthetic":true}','draft' FROM catalog.game_type WHERE code='video-bingo' RETURNING id INTO v_id;
 INSERT INTO catalog.lab_version_note VALUES(v_id,'DEMO-test','admin');
 IF catalog.lab_review_transition(v_id,'publish_demo','admin',0) THEN RAISE EXCEPTION 'publicação sem aprovação'; END IF;
 IF NOT catalog.lab_review_transition(v_id,'submit','admin',0) THEN RAISE EXCEPTION 'submissão falhou'; END IF;
 IF catalog.lab_review_transition(v_id,'approve','admin',1) THEN RAISE EXCEPTION 'autoaprovação'; END IF;
 IF NOT catalog.lab_review_transition(v_id,'approve','auditor',1) THEN RAISE EXCEPTION 'aprovação falhou'; END IF;
 IF catalog.lab_review_transition(v_id,'publish_demo','admin',1) THEN RAISE EXCEPTION 'revisão desatualizada aceita'; END IF;
 IF NOT catalog.lab_review_transition(v_id,'publish_demo','admin',2) THEN RAISE EXCEPTION 'publicação de demonstração falhou'; END IF;
 SELECT status INTO v_status FROM catalog.config_version WHERE id=v_id;
 SELECT state INTO v_state FROM catalog.lab_review WHERE config_id=v_id;
 IF v_status<>'draft' OR v_state<>'published_demo' THEN RAISE EXCEPTION 'ativação operacional indevida'; END IF;
 SELECT count(*) INTO v_count FROM audit.event WHERE payload->>'configId'=v_id::text;
 IF v_count<>3 THEN RAISE EXCEPTION 'trilha de auditoria incompleta'; END IF;
 INSERT INTO migration.batch(source_system,snapshot_sha256,state) VALUES('SYNTHETIC_ETAPA11',repeat('a',64),'staged') RETURNING id INTO v_batch;
 INSERT INTO migration.synthetic_stage VALUES(v_batch,'JOGADOR',1,'DEMO-1','DEMO-TEST',repeat('b',64));
 BEGIN
   INSERT INTO migration.synthetic_stage VALUES(v_batch,'JOGADOR',2,'DEMO-1','DEMO-OTHER',repeat('c',64));
   RAISE EXCEPTION 'duplicata aceita';
 EXCEPTION WHEN unique_violation THEN NULL; END;
 BEGIN
   INSERT INTO migration.synthetic_stage VALUES(v_batch,'JOGADOR',3,'REAL-2','Pessoa',repeat('d',64));
   RAISE EXCEPTION 'dado não sintético aceito';
 EXCEPTION WHEN check_violation THEN NULL; END;
 RAISE NOTICE 'Etapa 11: assertions SQL aprovadas; rollback a seguir';
END $$;
ROLLBACK;
