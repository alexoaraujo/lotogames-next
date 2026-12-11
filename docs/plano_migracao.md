# Plano SQL Server → PostgreSQL (proposta de homologação)
Escopo: laboratório e dados sintéticos. Nunca apontar a aplicação para bancos originais. A migração de dados reais depende de aprovação, base legal e recuperação dos backups. Não migrar senhas antigas, tokens, dados bancários ou PII para fixtures.

| Fase | Ação | Critério de aceite |
|---|---|---|
| 0 | congelar commit, inventário, exportação read-only dos catálogos, backup protegido | hash e versão de origem registrados |
| 1 | extrair dados em lotes consistentes, registrar data de corte, encoding e fuso da fonte | manifesto por tabela, linhas e SHA-256 |
| 2 | carregar staging sanitizado, separar origens Bingo/VideoBingo | chaves nulas/duplicadas e conversões em quarentena |
| 3 | mapear identidade por origem+tabela+ID, sem deduplicar pessoas por nome | mapeamento determinístico e colisões verificadas |
| 4 | migrar configurações, jogadores e sessões sintéticas antes das relações | FKs e cardinalidades verificadas |
| 5 | importar resultados históricos sem gerar novos sorteios | contagens, ordem e integridade de resultados |
| 6 | reconciliar movimentos de créditos, bônus e dinheiro separadamente | divergência zero ou exceção explicitamente aprovada |
| 7 | importar registros de pagamento e afiliados sem disparar ações externas | nenhuma transação externa; conferência de duplicidade |
| 8 | comparar views e replay com origem | comparação multiconjunto e contratos OUTPUT/RETURN |
| 9 | ensaiar restauração e rollback | reprodução por lote e restauração verificada |
| 10 | aprovar corte e operação somente após homologação técnica, contábil e regulatória | aprovação formal, monitoramento, plano de retorno |

## Conversões candidatas
| SQL Server | PostgreSQL | Atenção |
|---|---|---|
| int / bigint | integer / bigint | IDs antigos também preservados como texto no mapa |
| tinyint | smallint + CHECK 0..255 | não assumir booleano |
| money | numeric(19,4) ou numeric(20,4) | sem float, precisão conferida |
| float | double precision em staging | comissão exige reconciliação antes de decimal |
| varchar/nvarchar/text/ntext | text | collation, encoding e limites documentados |
| datetime/smalldatetime | timestamp sem timezone em staging; timestamptz após decisão | não presumir UTC |
| image | bytea ou arquivo segregado | classificar e evitar PII |

Mapeamento inicial: JOGADOR→identity.player (alias sintético apenas); Maquina→catalog.game_type/config_version; SessaoJogo→games.session; Log_FinalizaSessao→games.session_event; Rodadas→games.round; Rodada_Jogadores→games.participation; Jogo→games.play; JogoCartela→games.recorded_card; JogoSorteio→games.recorded_result; JogoPremiacao→games.recorded_prize; ContaCorrente/ContaPremiacao e tabelas de saldo→accounting (registros observados, não lançamento automático); TransFinan/BoletoWeb→payments; Associado→affiliates. Campos restantes não mapeados seguem no catálogo de staging após sanitização. Modelo não substitui dicionário físico de 282 tabelas.

Não há extração de dados reais nem carga realizada. `tools/reconcile.py` contém funções puras para identidade, perfil de duplicatas e checagem de diário. Não é ETL produtivo. Modelo físico requer execução PostgreSQL, permissões, políticas de retenção e constraints transacionais adicionais antes da operação.

## Etapa 10
Ver `etapa10_migracao.md`, `legacy-evidence/mapa_tabelas_v10.csv` (282 objetos) e `legacy-evidence/mapa_campos_v10.csv` (135 regras de campo explícitas). O mapa é candidato, e todos os objetos estão bloqueados para importação automática. As demais colunas ainda precisam de decisão semântica e transformação aprovadas.
