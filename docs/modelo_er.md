# Modelo entidade-relacionamento conceitual V1

Proposta para os oito domínios, não DDL executável ou recuperação das chaves originais. IDs técnicos novos; cardinalidades candidatas a validar. Tabelas auxiliares históricas mantidas em staging. Valores monetários e créditos em unidades distintas.

```mermaid
erDiagram
  PLAYER ||--o{ PLAYER_ACCOUNT : owns
  PLAYER ||--o{ GAME_SESSION : starts
  GAME_TYPE ||--o{ GAME_CONFIG_VERSION : versions
  GAME_CONFIG_VERSION ||--o{ GAME_SESSION : configures
  GAME_CONFIG_VERSION ||--o{ GAME_ROUND : configures
  GAME_ROUND ||--o{ ROUND_PARTICIPATION : contains
  PLAYER ||--o{ ROUND_PARTICIPATION : participates
  GAME_SESSION ||--o{ SESSION_EVENT : records
  GAME_SESSION ||--o{ GAME_PLAY : records
  GAME_PLAY ||--o{ PLAY_CARD : includes
  GAME_PLAY ||--o{ RECORDED_RESULT : records
  PLAYER_ACCOUNT ||--o{ LEDGER_ENTRY : receives
  LEDGER_TRANSACTION ||--o{ LEDGER_ENTRY : groups
  PLAYER ||--o{ PAYMENT_RECORD : owns
  PAYMENT_RECORD ||--o{ PAYMENT_EVENT : records
  PLAYER ||--o{ WITHDRAWAL_RECORD : owns
  AFFILIATE ||--o{ AFFILIATE_EVENT : records
  AFFILIATE ||--o{ COMMISSION_RECORD : records
  IMPORT_BATCH ||--o{ LEGACY_ID_MAP : maps
  IMPORT_BATCH ||--o{ MIGRATION_EXCEPTION : quarantines
```

| Entidade proposta | Origem | Invariante proposta |
|---|---|---|
| PLAYER | JOGADOR | identidade técnica única, origem rastreável |
| GAME_TYPE / GAME_CONFIG_VERSION | Maquina, MaquinaPadrao, MaquinaPremiacao, MaquinaBolaExtra | versão imutável após aprovação; vigência explícita |
| GAME_SESSION / SESSION_EVENT | SessaoJogo, Log_FinalizaSessao | transição registrada e titularidade |
| GAME_ROUND / ROUND_PARTICIPATION | Rodadas, Rodada_Jogadores, PreReserva | participante associado à rodada e origem |
| GAME_PLAY / PLAY_CARD / RECORDED_RESULT | Jogo, JogoCartela, JogoSorteio, JogoPremiacao | resultados importados imutáveis; diferenciar fato histórico de cálculo novo |
| PLAYER_ACCOUNT / LEDGER_TRANSACTION / LEDGER_ENTRY | ContaCorrente, ContaCorrenteSaldo, ContaPremiacao, ContaPremiacaoSaldo | unidade explícita, lançamentos reconciliáveis; sem conversão implícita |
| PAYMENT_RECORD / PAYMENT_EVENT | TransFinan, BoletoWeb | origem e referência externa únicas após validação |
| WITHDRAWAL_RECORD | ContaPremiacaoSaque | histórico segregado e status rastreável |
| AFFILIATE / AFFILIATE_EVENT / COMMISSION_RECORD | Associado, Associado_LogAcao, Associado_Comissao | preservar eventos sem inventar fórmula ou códigos |
| IMPORT_BATCH / LEGACY_ID_MAP / MIGRATION_EXCEPTION | recup_*, _TabCod, logs | colisões em quarentena, lote idempotente, provenance |

Não são declaradas relações históricas como confirmadas: exports não fornecem PK/FK. Próximo passo: gerar esquema físico com constraints, plano de migração e testes após validação de modelo. Este ERD é conceitual; não contempla todos os campos das 282 tabelas legadas.
