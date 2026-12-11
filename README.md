# LotoGames Next — Etapa 10

**Laboratório local; exclusivamente dados sintéticos. Nenhuma operação monetária, sorteio real, aposta, saque ou publicação automática.**

Histórico: commit base da Etapa 09 `24240062e8dc69df4eb65b2bcb4f65e7eb71d4e5`; branch `modernizacao/etapa-10`. A auditoria anterior permanece em `legacy-evidence/`, nos documentos e no histórico Git. Não houve push para o legado.

## Entregas da Etapa 10
- Autenticação transitória de equipe com PasswordHasher, tokens opacos de 15 minutos, revogação, limitação de login e políticas admin/auditor. Sem credenciais padrão, sem usuário real. OIDC/MFA e autorização de jogadores não implementados.
- Perfil próprio com revisão otimista e registro de evento; catálogo com versões em rascunho, autoria e registro de evento. Consultas de programação, sessão, extratos e reconciliação somente leitura.
- Migração 004 acrescenta duas tabelas, mantendo 001–003. OpenAPI 3.1: 15 caminhos, 18 operações.
- Evidência AVM1 de quatro revisões: 1.067 definições, 29 aninhadas, 68 funções de interesse documentadas. Não é descompilação integral.
- 94 entradas semânticas, 282 objetos catalogados no mapa de migração, 135 mapeamentos/exclusões de campos. Sem importação aprovada.
- 20 testes HTTP preparados, inclusive sete anteriores; integração real bloqueada pelos runtimes ausentes. Testes Python e módulo TypeScript executáveis localmente.

## Documentação
- `docs/etapa10_aceite.md`: 32 requisitos e 12 ADRs revisados.
- `docs/etapa10_homologacao.md`: instalação, CI, testes e publicação independente.
- `docs/etapa10_migracao.md`: regras candidatas, mapa e evidência AVM1.
- `docs/recuperacao_pendencias.md`: fontes COM/SQL não recuperadas.
- `logs/etapa10/`: logs reais; falhas de ambiente e de teste mantidas.

## Validação local
```bash
python -m unittest discover -s tests -v
mkdir -p /tmp/loto-ts
tsc apps/web/src/contracts.ts --target ES2022 --module commonjs --strict --outDir /tmp/loto-ts
LOTO_TS_OUTPUT=/tmp/loto-ts node --test tests/test_ts_contracts.cjs
```

A compilação completa ASP.NET Core/React e as migrações PostgreSQL **não foram certificadas**. SDK/servidor ausentes, DNS npm indisponível; não há lockfile inventado. A homologação exige execução em ambiente autorizado com dependências disponíveis; o CI preparado não foi disparado.
