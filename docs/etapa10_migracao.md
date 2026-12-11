# Mapa de migração — Etapa 10

`mapa_tabelas_v10.csv` contém os 282 nomes de tabelas extraídos dos scripts dbBingo.sql (177) e dvVideoBingo.sql (105), com destino proposto e estado. **Todos os objetos estão bloqueados para importação automática.** Classes `quarentena` e `nao_mapeado` não significam exclusão física. `mapa_campos_v10.csv` detalha candidatos selecionados e exclusões; as demais colunas do dicionário físico de 2.058 colunas ficam sem transformação aprovada. O catálogo semântico incremental preserva as 66 entradas da Etapa 09. Dados reais não foram recuperados ou copiados.

## Regras de transformação propostas
- Namespace de UUID por origem/tabela/chave, nunca combinar jogadores de dois bancos somente pelo ID ou apelido.
- Preservar unidades distintas. `money` é decimal exato de 4 casas; `float` necessita representação bruta, tolerância justificada e reconciliação; não converter automaticamente.
- Campos datetime/smalldatetime sem fuso exigem decisão documentada; não presumir UTC. Estados desconhecidos mantidos como valor bruto e quarentena.
- Senhas, lembretes, tokens, dados pessoais e bancários não entram no laboratório. Dados sintéticos substituem apelidos. A migração real exigirá aprovação e controles adicionais.
- Views exportadas como CREATE TABLE são snapshots a comparar, não fatos consolidados. Deduplicação só após verificar chaves, granularidade e multiplicidade.
- Nenhum saldo, prêmio, comissão ou retorno bancário será gerado com regras presumidas. Linhas de conta não viram lançamentos sem contrapartida, unidade, origem e aprovação.

## AVM1
Quatro revisões foram relidas no Git e analisadas em profundidade nos blocos DoAction/DoInitAction e sprites. `avm1_functions_v10.tsv` e `avm1_domain_functions_v10.tsv` são resultados do leitor estático executado sobre bytes recuperados do conector. A ferramenta local `tools/inspect_avm1.py` reproduz a técnica em cópia autorizada. Os 4 SWFs completos não foram copiados para o ZIP; loaders antigos já existentes servem de fixtures. Não é recuperação integral ActionScript; eventos de clipe/botão e semântica do stack ainda pendentes. Referências técnicas: https://open-flash.github.io/documentation/avm1/actions/define-function/ e https://open-flash.github.io/documentation/avm1/actions/define-function2/.
