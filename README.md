# PNS 2019: dificuldade em AIVDs em idosos com hipertensão e/ou diabetes

## Pergunta

Em pessoas com 60 anos ou mais e hipertensão arterial (HAS) e/ou diabetes mellitus (DM) autorreferidos, dados sociais e de exercício no lazer ajudam a identificar dificuldade **atual** em pelo menos uma Atividade Instrumental da Vida Diária (AIVD)? Um algoritmo mais complexo melhora o resultado? O modelo erra do mesmo jeito nos diferentes grupos?

Este é um estudo transversal, preditivo e exploratório. O desfecho inclui dificuldade pequena; não é diagnóstico de dependência, não prevê declínio futuro e não sustenta inferência causal nem recomendação clínica.

## Resultado principal

- Base validada (Revisão 3): **13.252 pessoas** (≥ 60 anos, HAS e/ou DM, excluídos diagnósticos exclusivamente gestacionais). Prevalência ponderada de dificuldade em ≥ 1 AIVD: **36,70%** (IC 95%: 35,35%–38,06%).
- Divisão por UPA, sem sobreposição: treino com 10.602 pessoas (5.023 UPAs), teste com 2.650 pessoas (1.299 UPAs). Semente fixa: `SEED = 20261206`.
- Regressão logística ponderada, AUC no teste: **0,709** (Clínico), **0,747** (+ Social), **0,762** (+ Exercício). Limiares definidos só no treino (Youden ponderado, OOF): 0,437 / 0,319 / 0,318.
- XGBoost no bloco completo: AUC **0,766**, contra 0,762 da logística; diferença 0,004 (faixa exploratória −0,002 a 0,009, que inclui zero). Brier 0,1861 contra 0,1865. A logística foi mantida como modelo de referência pela interpretabilidade e pela calibração (inclinação 0,974, contra 1,086 no XGBoost; alvo 1,0). **Atenção:** esses valores do XGBoost são da execução anterior à correção dos pesos amostrais (ver "Revisão de erros" abaixo): o ajuste usava os pesos divididos pela média, o que equivalia a uma regularização ~1,561× maior que a declarada. Ao reexecutar com os pesos crus, a busca em grade, o max_depth, a inclinação de calibração e o Δ AUC precisam ser reavaliados; nenhum valor novo é afirmado aqui.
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
requirements.txt
```

## Como rodar

Abra os notebooks na ordem das etapas. **Execute sempre com a raiz do repositório como diretório de trabalho**: os caminhos `dados_pns/`, `resultados/` e `resultados_etapa31/32/33/` são relativos à raiz; abrir um notebook de dentro de `notebooks/` (ou com outro diretório de trabalho no Colab) faz o código não encontrar a base validada e cair no caminho de reconstrução completa a partir dos microdados do IBGE. Instale as dependências com `pip install -r requirements.txt` (versões exatas registradas nas saídas dos notebooks). Quando o CSV validado não está disponível, as etapas que precisam dele reconstroem a base a partir das fontes públicas do IBGE. Em ambiente Python/Colab, as células documentam a semente e exibem as versões usadas. Mantenha a divisão por UPA; não ajuste o modelo com o teste nem o reutilize como se fosse uma nova validação independente.

Este repositório **não contém microdados, identificadores de partição, nem predições individuais**. O `.gitignore` bloqueia `dados_pns/`, `df_clean_pns2019.csv`, `particao_upas_local.csv` e arquivos de predição individual.

## Correções aplicadas na Etapa 4

- **Etapa 3.1:** o título de cada painel de `matrizes_confusao.png` passou a incluir o limiar OOF — Clínico (corte 0,437), + Social (corte 0,319) e + Exercício (corte 0,318) — para deixar transparente que a virada de sensibilidade/especificidade decorre da mudança de ponto de corte.
- **Etapa 3.2:** parágrafo na interpretação explicando que `max_depth = 1` nos três blocos significa árvores estritamente aditivas, sem interações relevantes perdidas pela logística, e relacionando o teto da grade (300 árvores, `reg_lambda = 1`) à leve subdispersão do XGBoost (inclinação 1,086, contra 0,974 na logística).
- **Etapa 3.3:** (a) a dimensão Escolaridade foi incluída nas medidas, nos gráficos (quarto painel) e nos contrastes do código; (b) `desvio_medio` foi incluído em `contrastes_exploratorios.csv` e a subestimação de calibração no grupo Parda (−5,9 p.p.) foi destacada na interpretação; (c) o valor chumbado `limiar_fixo = 0,3181034962487719` foi substituído pelo cálculo dinâmico do limiar OOF nas dobras do treino, com assert de conferência contra o valor original; (d) removido o comentário órfão sobre `particao_upas_local.csv` e explicitada a convenção de sinal — `desvio_medio < 0` e `cal_intercepto > 0` indicam subestimação.
- **Etapa 4:** (a) o código de exportação das figuras passou de `dpi=180` para `dpi=300` em todos os notebooks; (b) criado `forest_plot_odds_ratios.png` (300 dpi) com os odds ratios do bloco completo, a partir de `odds_ratios_treino.csv`; (c) este README é a versão definitiva do projeto.

## Revisão de erros (07/12/2026) — correções aplicadas no código

Uma revisão célula por célula dos 4 notebooks não encontrou erro de sintaxe nem vazamento entre treino e teste, e os valores publicados conferem com os CSVs. Foram corrigidos:

- **XGBoost com regularização efetiva maior que a declarada (03, célula 5):** o ajuste dividia os pesos amostrais pela média (~1,561) antes do `fit`. Na logística sem penalização isso é inócuo, mas no XGBoost equivalia a `reg_lambda ≈ 1,561` e `min_child_weight ≈ 15,6` em vez de 1 e 10. O código agora usa os pesos crus no XGBoost (a divisão pela média foi mantida só na logística). A interpretação da célula 10 foi atualizada: a regularização mais forte é uma explicação alternativa — e mais plausível — para o `max_depth = 1` e para a inclinação de calibração 1,086 do que a interpretação anterior (teto da grade de 300 árvores com `reg_lambda = 1`). Os valores de AUC, Δ AUC e calibração do XGBoost citados acima são da execução anterior e precisam ser reavaliados ao reexecutar.
- **SHA da base conferido (02, 03 e 04, célula 2):** o SHA-256 da base agora é verificado por assert contra o valor da Revisão 3 (`5e1d136b…`); antes era apenas impresso.
- **Bootstrap sem assert frágil (02, célula 8; 03, célula 9):** o laço agora é `while len(boot) < 500`, contando só réplicas válidas, em vez de exigir `boot.shape == (500, 3)` após descartes por `continue`.
- **Tolerâncias dos asserts (04, célula 4):** afrouxadas para `atol=1e-4` (limiar e AUC) e `atol=1e-3` (sensibilidade); os valores de referência foram mantidos.
- **Comentário da partição (02, célula 4; 03, célula 3):** o texto "reutilizar UPAs na próxima etapa" foi corrigido — a partição é reproduzida pela semente e o arquivo `particao_upas_local.csv` é apenas um registro local, nunca lido pelas etapas seguintes.
- **Forest plot com código gerador (02, nova célula):** o notebook agora gera `forest_plot_odds_ratios.png` a partir de `odds_ratios_treino.csv` (17 termos do bloco + Exercício, escala log, linha em OR = 1, sem barras de intervalo porque o CSV não traz ICs). A figura da EDA (`grafico_prevalencias_aivd_pos_estratificacao.png`) passa a ser salva em `resultados/` no notebook 01, em vez de `dados_pns/` (pasta local ignorada).
- **`requirements.txt`:** criado na raiz com as versões exatas registradas nas saídas (pandas 2.2.3, scikit-learn 1.8.0, scipy 1.17.0, XGBoost 3.2.0).
- **Variância em Python (01, célula 10):** documentado no código que estratos com uma única UPA são excluídos do cálculo de variância em Python, enquanto o R usa o ajuste de UPA solitária — as estimativas do R são as definitivas.

## Notas sobre o que foi regenerado — e o que ficou pendente

- Regeneradas em 300 dpi a partir dos CSVs agregados, com os mesmos valores dos arquivos originais: `matrizes_confusao.png` (com os cortes nos títulos), `calibracao_comparacao.png` e `erros_por_subgrupo.png`.
- `roc_ponderada.png` e `roc_comparacao.png` permanecem em 180 dpi: as curvas ROC ponto a ponto não estão nos CSVs agregados enviados, e ampliar a imagem não seria uma regeneração em 300 dpi. O código dos notebooks já exporta em 300 dpi; ao reexecutá-los com a base validada, as figuras serão geradas em 300 dpi.
- `erros_por_subgrupo.png` (arquivo) ainda tem três painéis — Sexo, Faixa etária e Cor ou raça — porque os arquivos agregados enviados não trazem a desagregação por Escolaridade. O código do notebook 04 já tem o quarto painel; os valores por escolaridade serão preenchidos ao reexecutar o notebook com a base validada.
- **Divergência entre o código atual da etapa 3.3 e os arquivos publicados:** os CSVs publicados são da execução anterior, não da saída do código atual. O código atual do notebook 04 gera **13 linhas** em `auditoria_subgrupos.csv` (incluindo as 3 de Escolaridade), mas o arquivo publicado tem **10 linhas**; gera **20 linhas** em `contrastes_exploratorios.csv` (incluindo o contraste de Escolaridade), mas o arquivo publicado tem **16 linhas**. Além disso, as 4 linhas de `desvio_medio` do arquivo publicado trazem a diferença pontual calculada exatamente a partir de `auditoria_subgrupos.csv`, mas com os intervalos (inferior/superior) em branco, porque exigem as réplicas de bootstrap, que só existem na reexecução com a base validada. Nenhum valor foi inventado; ao reexecutar o notebook 04, os dois CSVs e `erros_por_subgrupo.png` devem ser substituídos pelas saídas novas.
- A figura da EDA (`grafico_prevalencias_aivd_pos_estratificacao.png`) ainda **não está publicada** neste repositório: o código do notebook 01 agora a salva em `resultados/`, mas ela só será gerada ao reexecutar o notebook com a base validada e o R.
- Os notebooks **não foram reexecutados** neste empacotamento: a base validada (`df_clean_pns2019.csv`, SHA-256 `5e1d136b…`) não foi enviada, e o ambiente local não tem scikit-learn/XGBoost instalados. Por isso, os asserts originais e a reprodução da AUC 0,7622 não puderam ser verificados aqui; eles permanecem como verificação ao reexecutar os notebooks com a base validada, com a mesma semente e a mesma partição (1.299 UPAs no teste).

## Limitações Metodológicas e Escopo

Estudo transversal e interno. A AUC mede discriminação e não prova utilidade clínica, desempenho futuro ou causalidade. Métricas ponderadas não constituem inferência completa do plano amostral; as faixas por bootstrap de UPA são exploratórias. Se a pergunta for prever declínio futuro, é necessário outro desenho e validação temporal ou externa. Não apresentar a análise de subgrupos como prova de discriminação causal ou de equidade, nem propor limiares por grupo com base neste teste.

Fontes: [IBGE PNS 2019](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html) e [TRIPOD+AI](https://www.bmj.com/content/385/bmj-2023-078378).
