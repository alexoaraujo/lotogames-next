# LotoGames Next — Etapa 12

Laboratório exclusivamente sintético. Nenhuma aposta, sorteio ativo, pagamento, saque ou ativação comercial.

- Baseline: Etapa 11 (`cec26b3`), com 130 hashes verificados; migrações 001–005 preservadas.
- Neon PostgreSQL 18.7: projeto dedicado `lotogames-next`, branch `etapa-11`, banco `loto_audit`, plano Free. Cinco migrações aplicadas na sessão anterior, sem reaplicação nesta etapa.
- Etapa 12: 16 consultas e seis verificações transacionais executadas no Neon, com rollback e verificação de resíduos. Total acumulado de 35 verificações SQL (13 + 22), distinto dos testes HTTP.
- Branch local `modernizacao/etapa-12`: correção dos workflows para banco já instalado, verificação de estrutura, pin do endpoint/TLS, assertions e smoke HTTP de consulta. A suíte completa de 24 testes HTTP permanece no CI descartável.
- Testes locais: 81 Python e 17 TypeScript aprovados. Build .NET, React completo, lockfiles e HTTP pendentes por falta de runtime/dependências; workflows não disparados.
- Auditoria histórica, contratos e matriz de 2.058 colunas preservados. Não há recuperação integral COM/SQL nem equivalência operacional certificada.

## Documentação

- `docs/etapa12_neon_integracao.md`: estado real, instruções de runner e critérios de aceite.
- `docs/etapa11_neon.md`: plano histórico de instalação nova; não usar para reaplicar em `etapa-11`.
- `docs/etapa11_identidade.md`, `docs/etapa11_migracao.md`, `docs/etapa11_aceite.md`: histórico técnico preservado.
- `legacy-evidence/neon_etapa11_resultado.json`, `legacy-evidence/neon_etapa12_resultado.json`: relatórios das execuções Neon.

## Testes locais

```bash
python -m unittest discover -s tests -v
mkdir -p /tmp/loto-ts
tsc apps/web/src/contracts.ts apps/web/src/reports.ts --target ES2022 --module commonjs --strict --outDir /tmp/loto-ts
LOTO_TS_OUTPUT=/tmp/loto-ts node --test tests/test_ts_contracts.cjs tests/test_reports.cjs
```

Para homologação real, usar runner autorizado, configurar secrets sem publicá-los, executar `ci.yml` no banco descartável e `neon-homologacao.yml` com confirmação `verify-lotogames-etapa11`. Não importar dados pessoais, expor API ou executar migrações sobre o banco instalado.

## Etapa 13

Repositório privado dedicado confirmado, ainda vazio; publicação bloqueada por DNS. Papel Neon `loto_lab_reader` criado e validado. Consulte `docs/etapa13_homologacao.md` antes de importar o bundle ou configurar secrets. O workflow remoto usa somente leitura, e o código recusa fallback de fixtures no modo Neon. 106 testes locais aprovados; builds completos e HTTP pendentes.

## Etapa 14 — publicação e aceite

Consulte [o relatório executivo](docs/etapa14_homologacao.md). CI manual com confirmação de franquia, publicação atômica do histórico com Actions desabilitado, configuração de secrets do leitor via `gh` e fixture HTTPS/JWKS efêmera para aceite OIDC. A nova suíte local foi executada; builds completos, lockfiles e HTTP permanecem bloqueados pelo ambiente. Não publique branches antigas com Actions ativo. Leia o relatório antes de publicar.

### Revalidação da Etapa 14 (11/12/2026)

Consulte [o adendo de revalidação](docs/etapa14_revalidacao.md). GitHub retornou repositório **público** e vazio; publicação bloqueada até restabelecer privacidade. Neon leitor voltou a responder: nove consultas SQL aprovadas. Workflows exigem visibilidade privada. 126 testes locais aprovados; zero HTTP reais. Preserve os relatórios anteriores como histórico, priorizando este adendo para estado atual.
