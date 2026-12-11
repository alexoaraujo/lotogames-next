# PEOS — verificação de seleção SDK antes da CI

Base: b25f6dabd86d68e9550b9d33111edefd970af07f. O smoke remoto histórico observou SDK 11.0.100 além de 10.0.405. Instalar um SDK não garante que o resolvedor o selecione. `global.json` fixa 10.0.405 sem roll-forward e sem prévia; os dois workflows verificam a versão antes de restore/build. Nenhuma dependência, branch histórica ou banco alterado. A validação local não equivale à execução CI integral. Publicação da candidata depende de Actions desabilitado e revisão do SHA; execução exige branch padrão válida e orçamento comprovado.
