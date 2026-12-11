# Etapa 13 — publicação controlada e homologação

## Estado verificado em 11/12/2026

O GitHub confirmou que `alexoaraujo/lotogames-next` (ID 1492551614) é privado, vazio (nenhuma branch), com permissão admin/push para a conexão. O repositório histórico `alexoaraujo/loto` não foi alterado. A Etapa 12 foi restaurada no SHA `6f5d48c5c8486c96d61c0d629ce08bf5c2d4d21b`: 148 arquivos do ZIP iguais ao checkout e 147 hashes conferidos. O transporte Git HTTPS no container falhou por DNS (exit 128). O conector GitHub oferece escrita de conteúdo em repositórios existentes, mas não push/importação de bundle preservando os objetos Git nem APIs de secrets/environment/dispatch. Não inicializar um commit independente só para simular a publicação. Nenhum workflow remoto executado.

No Neon Free foi criado `loto_lab_reader` na branch `etapa-11` (`br-shiny-credit-b67vws0h`), projeto `late-sound-66925376`, banco `loto_audit`. O papel tem SELECT em 25 tabelas e uma view nos seis esquemas necessários ao laboratório. Zero tabelas de domínio com privilégios de INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER/MAINTAIN. Sem associação ao proprietário, criação de banco/papel/objetos, BYPASSRLS ou execução da função de publicação. Sem uso de `payments`/`affiliates`; uma consulta que tentou resolver objeto de payments falhou com SQLSTATE 42501. O papel proprietário original permaneceu intacto, inclusive na branch main. As 18 consultas SQL bem-sucedidas de inspeção e leitura confirmaram catálogo, perfis, escopo sintético, extratos e reconciliação. Não são testes de autenticação HTTP. As permissões cobrem os esquemas selecionados (inclusive tabelas futuras de propriedade do owner, conforme gestão do Neon); reavaliar antes de qualquer dado real ou nova tabela. Não usar o proprietário como login da aplicação. Operações de escrita ficam na CI descartável, sem credencial Neon de owner.

## Publicação do histórico completo

Com o bundle baixado, usar terminal com Git autenticado na conta autorizada. Antes de qualquer push verificar repositório privado, ausência de branches e orçamento incluído de Actions em Billing and licensing; não adicionar cartão nem contratar plano. Caso o remoto deixe de estar vazio, parar e reconciliar o histórico; não forçar o push. Como o workflow de push já existe na Etapa 12, uma publicação de múltiplas branches pode iniciar mais de um job. Para evitar gasto desnecessário na importação, desabilitar temporariamente Actions apenas no novo repositório, importar, depois reabilitar quando o orçamento gratuito for conferido. Nunca alterar o repositório histórico.

```bash
git clone -b modernizacao/etapa-13 LotoGames_etapa13.git.bundle lotogames-next
cd lotogames-next
git remote add github https://github.com/alexoaraujo/lotogames-next.git
git ls-remote --heads github
# Prosseguir somente se a lista estiver vazia e o acesso estiver autenticado.
git push --atomic github \
  6f5d48c5c8486c96d61c0d629ce08bf5c2d4d21b:refs/heads/modernizacao/etapa-12 \
  HEAD:refs/heads/modernizacao/etapa-13 \
  HEAD:refs/heads/main
git ls-remote --heads github
```

O primeiro push para `main` instala os workflows para dispatch, sem perder a ancestralidade. Não usar `--force`. Confirmar o SHA remoto da Etapa 12 igual ao SHA indicado. Esta escolha de main no novo repo é proposta de importação, não execução realizada.

## Secrets e proteção sem upgrade

Referência: https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments. Environments/secrets de environment em repositório privado exigem GitHub Pro/Team/Enterprise; revisores obrigatórios em privado têm limitações adicionais. Não foi possível consultar o plano/quota da conta GitHub nem configurar secrets por conector. Não fazer upgrade. Se proteção por aprovação formal for obrigatória, manter o workflow remoto Neon desabilitado e executar localmente com credencial leitora até haver mecanismo aprovado. A alternativa manual preparada usa repository secrets **de leitura**, restrição de repositório/ref no workflow e confirmação explícita; não equivale a proteção por environment. Pessoas com escrita em workflows podem tentar consumir repository secrets; revisar acesso e commits antes de cadastrar credenciais. Não usar token do owner. O workflow remoto não reaplica migração nem executa assertions mutáveis.

Em https://github.com/alexoaraujo/lotogames-next/settings/secrets/actions configurar, pela interface segura, apenas:

| Secret | Valor |
|---|---|
| LOTO_NEON_READER_PASSWORD | senha de `loto_lab_reader` obtida no Connect do Neon para a branch etapa-11 |
| LOTO_NEON_LAB_DB_READER | string Npgsql para endpoint direto, banco loto_audit, usuário loto_lab_reader e TLS VerifyFull |

Template sem segredo: `Host=ep-morning-feather-b6tdnerz.c-2.sa-east-1.aws.neon.tech;Database=loto_audit;Username=loto_lab_reader;Password=<senha do leitor>;SSL Mode=VerifyFull`. Se a senha contiver caracteres especiais, usar o escape do NpgsqlConnectionStringBuilder. Não colar senha no chat, não registrar em log nem commitar. A senha gerada não foi armazenada neste pacote. O workflow rejeita falta de string ou papel inesperado; a API também bloqueia rotas mutáveis com leitor (exceto login/logout em memória). Os dois workflows têm timeout de 20 min e retenção de artefatos de 7 dias. A execução tem que caber no orçamento gratuito confirmado pelo titular.

## Ordem de execução após publicação

1. Actions → LotoGames disposable laboratory checks → Run workflow, branch modernizacao/etapa-13. Verificar jobs: migrations 001–005 no serviço postgres descartável, assertions SQL, restore/build .NET 10, 24 testes HTTP incluindo concorrência, build React e testes TypeScript. Preservar logs e artefatos de lockfile reais.
2. Revisar `packages.lock.json` e `package-lock.json` produzidos; depois de aprovação registrar em novo commit. Próximas execuções devem usar `dotnet restore --locked-mode` e `npm ci`. Nenhum lockfile foi inventado.
3. Após CI aprovada, Actions → Dedicated Neon installed-branch homologation → Run workflow em modernizacao/etapa-13. Confirmação `verify-lotogames-etapa11`. Executa verificação do papel e 26 objetos visíveis, sem DDL/DML, e nove testes HTTP de leitura. Confirmar modo postgres-lab, não fixtures.
4. OIDC: escolher provedor compatível com tokens de acesso JWT assinados com tipo `at+jwt`/`application/at+jwt`, issuer HTTPS e audiência. Criar duas contas sintéticas distintas, registrar seus `sub` explícitos; configurar `LOTO_OIDC_AUTHORITY`, `LOTO_OIDC_ISSUER`, `LOTO_OIDC_AUDIENCE`, `LOTO_OIDC_ADMIN_SUB`, `LOTO_OIDC_AUDITOR_SUB` na API. A integração não cria provedor nem habilita recuperação de senha. Não usar ID token no lugar de access token, não confiar em claims de papel externo. Com API local e tokens de acesso de teste válidos, definir `LOTO_OIDC_SMOKE_CONFIRM=oidc-synthetic-only` e as variáveis secretas `LOTO_OIDC_ADMIN_TOKEN`/`LOTO_OIDC_AUDITOR_TOKEN` sem gravar em arquivo ou log; executar `python tools/oidc_smoke.py` (sete casos preparados, não executados). Não habilitar serviço pago, exposição pública ou cadastro real. Se nenhum IdP compatível gratuito/autorizado estiver disponível, manter laboratório local até decisão.

## Aceite e impedimentos

| Item | Resultado |
|---|---|
| Repositório privado | Existente, confirmado vazio |
| Branch local / histórico | Preservado |
| Push | Bloqueado DNS; sem commit remoto |
| Ambiente protegido / secrets | Não configurados; restrição de plano e conector |
| Papel Neon | Criado e validado, 25 tabelas legíveis, zero graváveis |
| SQL de leitura e inspeção | 18 consultas bem-sucedidas; nenhuma gravação de negócio |
| Testes locais | 89 Python + 17 TypeScript = 106 aprovados |
| Restore/build .NET | Tentados: SDK ausente (127) |
| npm lockfile / React | Tentados: cache incompleto; build falhou |
| CI 24 HTTP | Preparada, não executada |
| Neon 9 HTTP | Preparada, não executada |
| OIDC | Adaptador existente e 7 smoke tests preparados; provedor ausente |
| Regressão histórica operacional | Pendente, COM e corpos SQL originais ausentes |

Nenhuma migração histórica ou arquivo original alterado. O único efeito persistente externo nesta etapa foi a criação do papel leitor na branch autorizada. As evidências e os scripts anteriores permanecem nos commits anteriores do bundle. Não declarar homologação de produção.
