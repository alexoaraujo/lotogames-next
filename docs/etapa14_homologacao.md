# Etapa 14 — publicação preservando histórico e aceite OIDC

## Evidências executadas

- Repositório `alexoaraujo/lotogames-next`: privado, vazio, sem branches; permissões administrativas e de escrita confirmadas pelo conector. O legado `alexoaraujo/loto` não foi alterado. O bundle local completo foi reconciliado: 163 arquivos e 162 hashes da Etapa 13, sem divergência.
- `git ls-remote` via terminal falhou por DNS. O conector GitHub permite operações em árvores/commits, mas não envia o bundle Git bruto; não foi criado histórico remoto substituto.
- Neon: uma consulta inicial bem-sucedida como `loto_lab_reader`, PostgreSQL 18.7, plano Free, duas sessões, zero lançamentos desequilibrados e zero registros no staging. A bateria seguinte de nove consultas recebeu HTTP 401 do conector; nenhuma delas está contabilizada como concluída. Não houve alteração de banco, reset de credencial ou uso do proprietário.
- `dotnet --info`, restore e build: executável indisponível. Busca de SDK no contexto não recuperou o arquivo binário. Download de metadados de releases .NET também falhou. npm lock offline falhou ENOTCACHED; build React falhou por ausência das dependências. Nenhum lockfile fictício foi criado.
- 108 testes Python e 17 TypeScript aprovados. Os 108 incluem oito testes reais de uma fixture local de descoberta/JWKS HTTPS com chave RSA efêmera. Não são testes da API C#.

## 11 itens executivos

| Item | Situação |
|---|---|
| 1 Publicar histórico Git | Bloqueado por DNS; procedimento seguro preparado |
| 2 Orçamento Actions | Franquia pública verificada; saldo e bloqueio de gastos da conta não acessíveis |
| 3 CI e logs | Workflows manuais preparados; zero runs remotos iniciados |
| 4 Compilação | SDK/cache ausentes; ajuste preventivo na autorização de fixtures, não compilado |
| 5 Lockfiles | Geração e revalidação preparadas; zero lockfiles reais gerados |
| 6 24 HTTP/concorrência | Preparados, zero executados |
| 7 Secrets do leitor | Script interativo preparado; secrets não cadastrados |
| 8 9 HTTP Neon | Preparados, zero executados; nova chamada do conector bloqueada por HTTP 401 |
| 9 Provedor OIDC | Fixture de emissor HTTPS/JWKS local implementada e testada; não é IdP completo |
| 10 7 aceites OIDC | 7 casos originais + 6 negativos adicionais preparados, zero executados contra API |
| 11 Relatório/checklist | Concluído |

## Controle de custos e publicação

A [franquia GitHub Free vigente](https://docs.github.com/en/billing/reference/product-usage-included) é US$12/mês de compute incluído e 500 MB de armazenamento compartilhado de artefatos/pacotes. A [tarifa de referência](https://docs.github.com/en/billing/concepts/product-billing/github-actions) para Linux 2-core é US$0,006/min; 20 minutos por workflow representam US$0,12 da franquia, não garantia de custo zero. A conta pode já ter consumido a franquia. Verifique [Billing](https://github.com/settings/billing) e [budgets](https://docs.github.com/en/billing/how-tos/set-up-budgets); exija bloqueio de gastos excedentes antes de habilitar Actions. Não foi possível ler o saldo da conta via conector ou browser (browser requer contexto de origem).

**Importante:** branches antigas incluem gatilhos `push` e `pull_request`. Não execute o comando de push da Etapa 13 com Actions habilitado. No repositório privado dedicado, desabilite Actions em Settings > Actions > General. A partir de um terminal autenticado, clone o bundle da Etapa 14 e execute:

```sh
git clone -b modernizacao/etapa-14 LotoGames_etapa14.git.bundle lotogames-next
cd lotogames-next
LOTO_PUBLISH_CONFIRM=publish-private-with-actions-disabled bash tools/publish_private_etapa14.sh
```

O script verifica privacidade, Actions desabilitado, ancestralidade, branch local limpa e ausência de refs remotas divergentes. Push atômico sem force publica os commits originais das etapas 12/13, a 14 e `main`. Não habilita Actions nem altera cobrança. Não foi executado remotamente por DNS/ausência de `gh`. Se o repositório não estiver vazio, ele só aceita refs idênticas às esperadas. Revisar antes de rodar.

As duas workflows novas só têm `workflow_dispatch`, confirmação explícita de orçamento e guardas do repositório/branch. Limite de 20 min cada. Publicação manual de lockfiles como artefatos, não dist inteiro. Checkout sem credenciais persistentes. A ação de upload roda também após falha para preservar eventual lockfile gerado. Os comandos de restore NuGet usam `--use-lock-file` seguido de `--locked-mode`; npm gera lock com `--package-lock-only --ignore-scripts`, depois verifica com `npm ci`. Conferir os arquivos reais antes de versioná-los. Nenhum build completo ocorreu nesta sessão.

## Configuração segura de secrets e execução

Com Actions ainda desabilitado, confirme o papel `loto_lab_reader` no projeto/branch Neon da homologação. Em terminal local com `gh` autenticado, `bash tools/configure_neon_reader_secrets.sh` solicita a senha sem eco e usa stdin para os dois secrets. Não fornece senha de proprietário, não inclui senha no Git. Não cole senhas no chat. A configuração mantém `SSL Mode=VerifyFull`. `tools/neon_verify_reader.sh` passa explicitamente a CA do sistema ao libpq. O script de secrets não foi executado por falta de `gh`/transporte.

Apenas após confirmar a franquia e bloqueio de gastos, habilite Actions. Execute `LotoGames disposable laboratory checks` na branch 14, com `ci-free-budget-verified`. Se for aprovado, revise logs/lockfiles e execute `Dedicated Neon installed-branch homologation` com `verify-lotogames-etapa11`. Não dispare workflows de branches antigas. Repositório privado Free não oferece as mesmas proteções de environments; a confirmação manual não substitui aprovadores independentes. As credenciais do leitor são segregadas, mas não foram cadastradas.

## OIDC e autorização

`tools/oidc_disposable.py` inicia servidor HTTPS em loopback com CA e certificados efêmeros e endpoints de descoberta/JWKS. Assina tokens de acesso RS256 com identidades sintéticas distintas. Não oferece login, token endpoint, refresh, recovery ou OIDC browser flow; não constitui provedor de identidade de produção. Oito testes de fixture executados: descoberta TLS validada, CA não confiável rejeitada, JWKS, claims, sujeitos distintos, assinatura e rejeição de mensagem alterada, ausência de endpoint token, loopback.

No CI descartável a ferramenta inicia a API com a CA efêmera adicionada ao bundle de confiança Linux (não desliga TLS), usa os sete casos de aceite e seis adicionais: audiência, emissor, expiração, sujeito não mapeado, ID token e reivindicação externa de administrador ignorada. Não utiliza credenciais Neon nem publica tokens. A execução completa foi tentada localmente e bloqueada pela ausência de `dotnet`; 0/13 HTTP OIDC. O emissor de produção e recuperação de conta continuam pendentes.

A revisão estática de `Program.cs` identificou fallback de leitura de sessões/jogadas no modo fixture sem tabela de concessões. Foi ajustado para negar o acesso a esses dados ao auditor nesse modo; administrador mantém acesso ao fixture. A alteração tem teste estrutural e não foi compilada. Não altera contratos 200/401/403 nem as cinco migrações.

## Critérios de aceite ainda obrigatórios

- Histórico remoto com SHA original, orçamento conferido, sem cobrança excedente; logs reais de CI.
- Builds completos e lockfiles reais revisados; cinco migrações no banco descartável.
- 24/24 HTTP/concorrência, 9/9 HTTP Neon, 7/7 OIDC originais e 6/6 adicionais.
- Provedor OIDC completo e homologação independente antes de uso externo; nenhuma operação monetária real.
- Reconexão do conector Neon e verificação do papel leitor, sem trocar credenciais de proprietário.

A auditoria estrutural histórica permanece preservada no bundle e nos manifestos das etapas anteriores. Não foram alterados os bancos originais, a branch `main` do Neon ou o repositório histórico. Nenhum serviço pago foi contratado.
