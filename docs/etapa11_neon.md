# Etapa 11 — Neon PostgreSQL 18

A conexão do conector Neon foi confirmada em modo de consulta. Foram examinadas duas organizações e nove projetos; nenhum identificado como LotoGames. Nenhum projeto, compute, branch, credencial ou banco remoto foi criado ou modificado. A organização de destino ainda deve ser escolhida pelo proprietário. Não reutilizar um projeto de outro produto.

## Provisionamento proposto

- Projeto exclusivo `lotogames-next`, major PostgreSQL 18; banco `loto_audit`.
- Branch-base vazia e branch independente `etapa-11`; compute econômico com suspensão por inatividade, respeitando limites e custos do plano escolhido.
- Credenciais obtidas pelo console/conector e mantidas em secrets; não incluí-las em repositório, logs, ZIP ou chat.
- Somente registros fictícios. Nenhum dump legado real, senha antiga, CPF, e-mail ou conta bancária.
- A escolha de organização e os limites do plano são condições para provisionar. A homologação não exige criar um projeto Vercel nem migrar o backend para JavaScript.

## Execução

A conexão direta, não pooled, é indicada para migração. Defina `PGHOST`, `PGDATABASE=loto_audit`, `PGUSER`, `PGPASSWORD` e `LOTO_NEON_LAB_CONFIRM=dedicated-lotogames-etapa11` no ambiente autorizado. Use libpq atualizado e certificados de confiança (`PGSSLROOTCERT=system` se suportado; caso contrário, configure CA confiável). O script exige `sslmode=verify-full`, hostname Neon direto, versão 18 e ausência dos oito schemas antes da instalação.

```bash
bash tools/neon_homologacao.sh
```

As migrações 001–004 são idênticas à Etapa 10. A migração 005 acrescenta governança demonstrativa, autorização por sessão e staging. Os testes SQL usam uma transação e terminam em rollback. Não executar em produção. Se uma migração falhar, diagnosticar a branch e não repetir cegamente sobre banco parcialmente instalado. Criar nova branch de laboratório se necessário.

Para a API, configure `LOTO_LAB_DB` por secret com a string Npgsql para o banco dedicado, TLS `SSL Mode=VerifyFull` e certificados adequados. O hostname da aplicação pode usar pooler após validação de compatibilidade; use direto para migrações. O papel da aplicação deve ter apenas os privilégios necessários e EXECUTE da função de governança (owner de laboratório apenas para smoke test; separar roles antes de homologação externa). Não expor o endpoint diretamente ao navegador. A API continua restrita ao loopback.

## Pipeline

`.github/workflows/ci.yml` valida em serviço PostgreSQL 18 descartável; `.github/workflows/neon-homologacao.yml` é disparo manual específico da branch Neon, com confirmação textual, environment protegido `neon-lotogames-lab` e secrets `LOTO_NEON_DIRECT_HOST`, `LOTO_NEON_MIGRATION_ROLE`, `LOTO_NEON_MIGRATION_PASSWORD`, `LOTO_NEON_LAB_DB`. O workflow ainda não foi publicado nem executado. Os secrets devem apontar para o mesmo banco e branch exclusivos.

A execução deve produzir os resultados reais de migração, 24 testes HTTP, lockfile NuGet e npm, builds .NET e React. Revisar dependências e commit dos lockfiles antes de aprovação; não gerar arquivos artificiais. A primeira execução requer rede para os registries.
