BEGIN;
DO $$ BEGIN IF current_database()<>'loto_audit' THEN RAISE EXCEPTION 'Banco incorreto'; END IF; END $$;
INSERT INTO migration.batch(source_system,snapshot_sha256,state) VALUES('SYNTHETIC_ETAPA11','859cbe5b298111af03f6ad3bba08cd384e88974fac6cb165f53f9a06e372179b','staged') ON CONFLICT(source_system,snapshot_sha256) DO NOTHING;
INSERT INTO migration.synthetic_stage(batch_id,source_table,row_number,legacy_id,alias,row_hash)
SELECT b.id,'JOGADOR',v.n,v.i,v.a,v.h FROM migration.batch b CROSS JOIN (VALUES
(1,'DEMO-1','DEMO-Alpha','871535a3c0ad9549141599d9233cda914a4841905bfd1121b3c0610a2d2257fe'),
(2,'DEMO-2','DEMO-Beta','dfc5e9e2476682d63d3bc5ec3278ff696d14baef84b45d577a85dca354ab8abd'),
(3,'DEMO-3','DEMO-Gamma','f7814232207b4a830d5c2959243aff2eede98a70c6fc2d0f2a407b6afabd5127')
) AS v(n,i,a,h)
WHERE b.source_system='SYNTHETIC_ETAPA11' AND b.snapshot_sha256='859cbe5b298111af03f6ad3bba08cd384e88974fac6cb165f53f9a06e372179b' AND b.state='staged'
ON CONFLICT(batch_id,source_table,row_number) DO NOTHING;
COMMIT;
