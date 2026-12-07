# PNS 2019: dificuldade em AIVDs em idosos com hipertensão e/ou diabetes

## Pergunta

Em pessoas com 60 anos ou mais e hipertensão arterial (HAS) e/ou diabetes mellitus (DM) autorreferidos, dados sociais e de exercício no lazer ajudam a identificar dificuldade **atual** em pelo menos uma Atividade Instrumental da Vida Diária (AIVD)? Um algoritmo mais complexo melhora o resultado? O modelo erra do mesmo jeito nos diferentes grupos?

Este é um estudo transversal, preditivo e exploratório. O desfecho inclui dificuldade pequena; não é diagnóstico de dependência, não prevê declínio futuro e não sustenta inferência causal nem recomendação clínica.

## Resultado principal

- Base validada (Revisão 3): **13.252 pessoas** (≥ 60 anos, HAS e/ou DM, excluídos diagnósticos exclusivamente gestacionais). Prevalência ponderada de dificuldade em ≥ 1 AIVD: **36,70%** (IC 95%: 35,35%–38,06%).
- Divisão por UPA, sem sobreposição: treino com 10.602 pessoas (5.023 UPAs), teste com 2.650 pessoas (1.299 UPAs). Semente fixa: `SEED = 20261206`.
- Regressão logística ponderada, AUC no teste: **0,709** (Clínico), **0,747** (+ Social), **0,762** (+ Exercício). Limiares definidos só no treino (Youden ponderado, OOF): 0,437 / 0,319 / 0,318.
- XGBoost no bloco completo: AUC **0,766**, contra 0,762 da logística; diferença 0,004 (faixa exploratória −0,002 a 0,009, que inclui zero). Brier 0,1861 contra 0,1865. A logística foi mantida como modelo de referência pela interpretabilidade e pela calibração (inclinação 0,974, contra 1,086 no XGBoost; alvo 1,0).
- **Auditoria por subgrupos (mesmo limiar para todos):** o principal contraste foi por idade — sensibilidade 41,0% (60–69 anos) e 98,8% (80 anos ou mais), diferença de 57,8 p.p. (faixa exploratória 48,1 a 66,2 p.p.); especificidade 77,5% e 7,4%, respectivamente. Isso é o desempenho no mesmo limiar; não demonstra que a idade causou a diferença. Não são divulgadas estimativas para Amarela (n = 26) e Indígena (n = 17), segundo os critérios de precisão do projeto.
- **Calibração por grupo:** o grupo Parda apresentou desvio_medio de **−5,9 p.p.** (faixa exploratória −10,0 a −1,8 p.p.), ou seja, subestimação média da calibração: a média prevista ficou 5,9 p.p. abaixo da prevalência observada nesse grupo. Achado exploratório, no mesmo limiar único.

![Curva ROC ponderada](resultados/roc_ponderada.png)

![Matrizes de confusão](resultados/matrizes_confusao.png)

![Calibração — Logística e XGBoost](resultados/calibracao_comparacao.png)

![Auditoria por subgrupos](resultados/erros_por_subgrupo.png)

![Forest plot — odds ratios do bloco completo](resultados/forest_plot_odds_ratios.png)

Os odds ratios são razões de chances ajustadas no treino, com pesos. Não são razões de prevalência; como o desfecho é frequente, o OR não deve ser convertido em “% a menos de probabilidade”. A tabela `odds_ratios_treino.csv` não traz intervalos inferenciais do desenho amostral, por isso o forest plot não exibe barras de intervalo. Exercício no lazer (sim vs. não) teve OR ajustado de 0,453 no bloco completo. Isso descreve uma associação no treino; não demonstra efeito protetor.

## Estrutura do repositório

```text
notebooks/
  01_eda_pns2019.ipynb              # Etapas 1 e 2 — coleta, limpeza e EDA (Revisão 3)
  02_regressao_logistica.ipynb      # Etapa 3.1 — regressão logística ponderada
  03_calibracao_xgboost.ipynb      # Etapa 3.2 — calibração e comparação com XGBoost
  04_auditoria_subgrupos.ipynb     # Etapa 3.3 — auditoria por subgrupos
resultados/
  *.csv                             # apenas resultados agregados
  *.png                             # figuras (ver nota sobre DPI abaixo)
README.md
.gitignore
```

## Como rodar

Abra os notebooks na ordem das etapas. Quando o CSV validado não está disponível, as etapas que precisam dele reconstroem a base a partir das fontes públicas do IBGE. Em ambiente Python/Colab, as células documentam a semente e exibem as versões usadas. Mantenha a divisão por UPA; não ajuste o modelo com o teste nem o reutilize como se fosse uma nova validação independente.

Este repositório **não contém microdados, identificadores de partição, nem predições individuais**. O `.gitignore` bloqueia `dados_pns/`, `df_clean_pns2019.csv`, `particao_upas_local.csv` e arquivos de predição individual.

## Correções aplicadas na Etapa 4

- **Etapa 3.1:** o título de cada painel de `matrizes_confusao.png` passou a incluir o limiar OOF — Clínico (corte 0,437), + Social (corte 0,319) e + Exercício (corte 0,318) — para deixar transparente que a virada de sensibilidade/especificidade decorre da mudança de ponto de corte.
- **Etapa 3.2:** parágrafo na interpretação explicando que `max_depth = 1` nos três blocos significa árvores estritamente aditivas, sem interações relevantes perdidas pela logística, e relacionando o teto da grade (300 árvores, `reg_lambda = 1`) à leve subdispersão do XGBoost (inclinação 1,086, contra 0,974 na logística).
- **Etapa 3.3:** (a) a dimensão Escolaridade foi incluída nas medidas, nos gráficos (quarto painel) e nos contrastes do código; (b) `desvio_medio` foi incluído em `contrastes_exploratorios.csv` e a subestimação de calibração no grupo Parda (−5,9 p.p.) foi destacada na interpretação; (c) o valor chumbado `limiar_fixo = 0,3181034962487719` foi substituído pelo cálculo dinâmico do limiar OOF nas dobras do treino, com assert de conferência contra o valor original; (d) removido o comentário órfão sobre `particao_upas_local.csv` e explicitada a convenção de sinal — `desvio_medio < 0` e `cal_intercepto > 0` indicam subestimação.
- **Etapa 4:** (a) o código de exportação das figuras passou de `dpi=180` para `dpi=300` em todos os notebooks; (b) criado `forest_plot_odds_ratios.png` (300 dpi) com os odds ratios do bloco completo, a partir de `odds_ratios_treino.csv`; (c) este README é a versão definitiva do projeto.

## Notas sobre o que foi regenerado — e o que ficou pendente

- Regeneradas em 300 dpi a partir dos CSVs agregados, com os mesmos valores dos arquivos originais: `matrizes_confusao.png` (com os cortes nos títulos), `calibracao_comparacao.png` e `erros_por_subgrupo.png`.
- `roc_ponderada.png` e `roc_comparacao.png` permanecem em 180 dpi: as curvas ROC ponto a ponto não estão nos CSVs agregados enviados, e ampliar a imagem não seria uma regeneração em 300 dpi. O código dos notebooks já exporta em 300 dpi; ao reexecutá-los com a base validada, as figuras serão geradas em 300 dpi.
- `erros_por_subgrupo.png` (arquivo) ainda tem três painéis — Sexo, Faixa etária e Cor ou raça — porque os arquivos agregados enviados não trazem a desagregação por Escolaridade. O código do notebook 04 já tem o quarto painel; os valores por escolaridade serão preenchidos ao reexecutar o notebook com a base validada.
- Em `contrastes_exploratorios.csv`, as linhas de `desvio_medio` trazem a diferença pontual calculada exatamente a partir de `auditoria_subgrupos.csv`; os intervalos (inferior/superior) ficaram em branco porque exigem as réplicas de bootstrap, que só existem na reexecução com a base validada. Nenhum valor foi inventado.
- Os notebooks **não foram reexecutados** neste empacotamento: a base validada (`df_clean_pns2019.csv`, SHA-256 `5e1d136b…`) não foi enviada, e o ambiente local não tem scikit-learn/XGBoost instalados. Por isso, os asserts originais e a reprodução da AUC 0,7622 não puderam ser verificados aqui; eles permanecem como verificação ao reexecutar os notebooks com a base validada, com a mesma semente e a mesma partição (1.299 UPAs no teste).

## Limitações Metodológicas e Escopo

Estudo transversal e interno. A AUC mede discriminação e não prova utilidade clínica, desempenho futuro ou causalidade. Métricas ponderadas não constituem inferência completa do plano amostral; as faixas por bootstrap de UPA são exploratórias. Se a pergunta for prever declínio futuro, é necessário outro desenho e validação temporal ou externa. Não apresentar a análise de subgrupos como prova de discriminação causal ou de equidade, nem propor limiares por grupo com base neste teste.

Fontes: [IBGE PNS 2019](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html) e [TRIPOD+AI](https://www.bmj.com/content/385/bmj-2023-078378).
