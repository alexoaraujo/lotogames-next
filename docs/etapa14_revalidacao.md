# Etapa 14 — revalidação de publicação e Neon (11/12/2026)

Este adendo atualiza o relatório da execução inicial (`etapa14_homologacao.md`), preservado como evidência histórica, e mantém os commits originais. Não representa homologação HTTP.

**Bloqueio de privacidade:** o conector GitHub agora retorna `visibility: public`, tamanho 0, zero branches e zero execuções Actions para `alexoaraujo/lotogames-next`. Não foi feito push, commit remoto ou cadastro de secrets. A integração não permite alterar a visibilidade. Tornar privado em https://github.com/alexoaraujo/lotogames-next/settings (Danger Zone) antes de qualquer publicação. O Git CLI também continua sem DNS para github.com.

## Alterações de código

Os dois workflows manuais agora exigem `github.event.repository.private == true`, além dos guardas de repositório, ref e confirmação de orçamento. Foi acrescentado um teste local para verificar a presença dessa condição. O script original de publicação já exige repositório privado e Actions desabilitado. A proteção dos workflows foi validada estruturalmente, não por execução remota.

## Neon

O erro 401 da primeira execução foi superado. Nova conexão como `loto_lab_reader` e nove consultas adicionais em transação somente de leitura por meio do conector: banco/versão/papel, catálogo (2 tipos), histórico (1 jogada, 3 bolas), programação (1 rodada), escopo (2 sessões e 1 concedida ao auditor), extratos (2 entradas CREDIT e soma 0), reconciliação (1 diário equilibrado), resumo (0 eventos/revisões/staging) e privilégios (25 tabelas de leitura e 0 de escrita). Resultados em `legacy-evidence/neon_etapa14_revalidacao.json`. Nenhuma credencial redefinida, dado alterado, upgrade ou execução HTTP. O plano Neon Free foi reconfirmado.

## Testes e bloqueios

109 Python + 17 TypeScript = 126 testes locais aprovados nesta rodada, incluindo os oito testes do emissor HTTPS/JWKS sintético. Compilação TypeScript puro aprovada. A restauração .NET segue indisponível por SDK ausente; npm offline retornou ENOTCACHED. Não há lockfiles reais nem build completo. Provedor OIDC real não provisionado; fixture OIDC local não implementa login completo ou recuperação de conta. Nenhum dos 24 HTTP descartáveis, nove HTTP Neon ou sete HTTP OIDC originais (mais seis negativos preparados) foi executado contra a API.

## Publicação e custo

A franquia publicada GitHub Free inclui US$ 12/mês de compute e 500 MB de armazenamento. Fontes: https://docs.github.com/en/billing/reference/product-usage-included e https://docs.github.com/en/billing/concepts/product-billing/github-actions. O saldo real da conta e bloqueio de gastos não foram acessíveis. Após confirmar privacidade, verifique https://github.com/settings/billing e configure o bloqueio de excedentes conforme https://docs.github.com/en/billing/how-tos/set-up-budgets. Não publique as branches históricas com Actions ativo. Utilize o bundle revalidado, com a branch modernizacao/etapa-14, e o script tools/publish_private_etapa14.sh conforme relatório inicial. Configure os secrets apenas via terminal autenticado, com o papel leitor e sem enviar credenciais ao chat.

## Checklist executivo

| Item | Resultado atual |
|---|---|
| 1 Publicar histórico | Bloqueado: repositório público e DNS |
| 2 Orçamento Actions | Franquia pública conferida; saldo individual pendente |
| 3 CI descartável | 0 runs remotos; workflows manuais revisados |
| 4 C#/React | Build completo bloqueado; ajuste de privacidade e TypeScript puro verificados |
| 5 Lockfiles | 0 gerados; restore bloqueado |
| 6 HTTP/concorrência | 0/24 executados |
| 7 Secrets | Script preparado, não executado |
| 8 HTTP Neon | 0/9 HTTP; 9 consultas SQL diretas aprovadas |
| 9 OIDC | Emissor de teste local implementado; IdP real pendente |
| 10 Aceite OIDC | 0/7 API; oito testes locais de fixture aprovados |
| 11 Relatório | Concluído, com evidências e histórico |

Nada foi publicado no GitHub; os projetos e bancos históricos foram preservados.
