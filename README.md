# LotoGames Next — Etapa 11

Laboratório exclusivamente sintético. Nenhuma aposta, sorteio ativo, pagamento, saque ou ativação comercial. Baseline da Etapa 10: `aa0e3d2f14f63cafa9f1b21b59e7e0077a59d6fa`. Branch local `modernizacao/etapa-11`.

- Neon PostgreSQL 18: conector acessível; nenhum projeto LotoGames encontrado nas duas organizações; aguarda seleção da organização. Nenhuma alteração remota.
- Preservação: os 96 arquivos do ZIP anterior conferidos byte a byte contra a baseline Git; 95 hashes anteriores conferidos. Migrações 001–004 inalteradas.
- Migration 005: três tabelas novas para governança demonstrativa, grants de sessão e staging. SQL de assertions com rollback. Sem ativação de jogo.
- API: adaptador JWT/OIDC opcional (provedor e cliente ainda não provisionados), autorização de sessão por grant, transição de aprovação e dashboard agregado. 21 operações OpenAPI. Perfil sintético preservado; recuperação delegada ao futuro IdP, não implementada.
- Interface: tabelas de programação, sessão/detalhe, revisão e resumo de auditoria; compilação React completa ainda pendente.
- OpenTelemetry: exportação OTLP loopback opt-in; não executada.
- Matriz de 2.058 colunas disponível em [Page privada](https://chatgpt.com/space/page_c47fd5b9c64481919974e760d3f8afba), classificação heurística, não aprovação de migração. Gerador local combina as 135 regras existentes quando os DDL estiverem disponíveis.
- Staging: três registros sintéticos validados, SQL gerado, não importado em banco. 61 referências Flash de 17 loaders reconciliadas.
- Builds .NET e React bloqueados por SDK/dependências; migrações e 24 testes HTTP não executados. Não há lockfiles artificiais. Logs em `logs/etapa11/`.

## Documentação

- `docs/etapa11_neon.md`: provisionamento e homologação Neon.
- `docs/etapa11_identidade.md`: OIDC, autorização, catálogo e telemetria.
- `docs/etapa11_migracao.md`: mapa de campos, Flash e staging.
- `docs/etapa11_aceite.md`: 16 atividades e critérios pendentes.

## Testes locais

```bash
python -m unittest discover -s tests -v
mkdir -p /tmp/loto-ts
tsc apps/web/src/contracts.ts apps/web/src/reports.ts --target ES2022 --module commonjs --strict --outDir /tmp/loto-ts
LOTO_TS_OUTPUT=/tmp/loto-ts node --test tests/test_ts_contracts.cjs tests/test_reports.cjs
```

## Homologação real

Após seleção e provisionamento da branch exclusiva no Neon, seguir o runbook. Não executar sobre banco preexistente. O workflow CI local utiliza PostgreSQL 18 descartável; o workflow Neon é disparado manualmente em environment protegido. Ambos ainda não foram publicados nem executados. Não expor a API de laboratório à internet nem importar informações pessoais.
