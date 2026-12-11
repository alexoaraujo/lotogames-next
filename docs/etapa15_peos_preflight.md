# Etapa 15 — candidata local PEOS, sem publicação

Base imutável: `6719510d19e2a616a770e4cd23537da30814b9a4` (recuperação Etapa 14; não SHA original). `validacao.json` é manifesto histórico dessa base, não da candidata. Não sobrescrever evidências históricas.

Dois workflows manuais aceitam somente `ci/etapa-14-peos` e SHA aprovado explicitamente, repositório privado e confirmação de orçamento. SDK 10.0.405 e ação setup-dotnet fixados ao SHA observado no smoke remoto aprovado. Demais ações, imagem Postgres e dependências ainda requerem revisão de supply chain. O workflow original não aceita a recuperação e o publicador original publica main: não utilizá-lo neste fluxo.

Publicação em duas fases: primeiro usar publicador externo PEOS verificado para os três refs históricos/recuperação, com Actions desabilitado; depois revisar a candidata e seu SHA. Não usar force, não alterar main, não habilitar Actions automaticamente. GitHub exige workflow_dispatch presente na branch default; repositório atualmente vazio, default main configurado; verificar comportamento após primeiro push e planejar configuração separadamente, sem promover main. Confirmação manual de orçamento/SHA não substitui revisão independente nem bloqueio de gastos. Nenhuma publicação/CI real comprovada.
