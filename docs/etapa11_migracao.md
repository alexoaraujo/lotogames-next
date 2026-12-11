# Etapa 11 — classificação de colunas e staging

A [matriz de revisão por coluna](https://chatgpt.com/space/page_c47fd5b9c64481919974e760d3f8afba) foi criada e lida de volta: 2.058 linhas, a partir do dicionário físico existente, sem dados de registros. Classificação heurística: 573 chaves candidatas, 188 datas, 224 unidades/valores, 202 estados, 227 campos a excluir/revisar, 644 sem interpretação comprovada. Nenhum campo aprovado para migração automática. As 135 regras explícitas da Etapa 10 continuam sendo a prioridade; o gerador `tools/map_all_columns.py` combina essas regras com o DDL quando os arquivos originais estiverem disponíveis e exige 282 tabelas/2.058 colunas. Foi testado com DDL sintético; o acesso aos bytes dos dois SQL históricos não foi concedido nesta sessão, portanto a geração local completa não foi executada. A matriz online é o resultado real da classificação completa, não uma certificação de semântica.

`tools/stage_synthetic.py` aceita exclusivamente CSV com `legacy_id,alias`, IDs `DEMO-<número>` e apelidos `DEMO-...`; rejeita colunas extras, campos não sintéticos, duplicatas e lote vazio. Calcula SHA-256 do lote e de cada linha, gera transação SQL idempotente para `migration.batch` e `migration.synthetic_stage`. Nunca importa automaticamente no domínio. A fixture de três registros foi validada e o SQL foi produzido localmente; não executado em banco.

## Evidência Flash

`legacy-evidence/avm1_loader_context_v11.csv`: 61 referências `ActionGetURL` de 17 loaders registrados em etapas anteriores, reconciliadas com a árvore de 79 caminhos. Contexto do arquivo: 19 exatas, 42 ausentes; hipótese do diretório da máquina: 32 exatas, 10 apenas por capitalização, 19 ausentes. A hipótese não prova comportamento do player/IIS. Não é descompilação integral dos eventos de botões e clipes. Mantém a cobertura estrutural de 79 caminhos e as 1.067 funções identificadas anteriormente.

## Fontes ausentes

Busca nesta sessão retornou os dois SQL, sem novos DLLs COM ou arquivos de instalação/MDF materializáveis. O relatório e o extrator de catálogo da Etapa 10 permanecem válidos. As 12 assinaturas SQL recuperadas não são corpos originais; falta material autorizado para recuperar equivalência. Nenhuma procedure operacional foi inventada.
