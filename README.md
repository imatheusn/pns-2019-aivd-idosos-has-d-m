> [English version / Versão em inglês](README_EN.md)

# PNS 2019: dificuldade em AIVDs em idosos com hipertensão e/ou diabetes

## Pergunta

Em pessoas com 60 anos ou mais e hipertensão arterial (HAS) e/ou diabetes mellitus (DM) autorreferidos, dados sociais e de exercício no lazer ajudam a identificar dificuldade atual em pelo menos uma Atividade Instrumental da Vida Diária (AIVD)? Um algoritmo mais complexo melhora o resultado? O modelo erra do mesmo jeito nos diferentes grupos?

Estudo transversal, preditivo e exploratório. O desfecho inclui dificuldade pequena. Não é diagnóstico de dependência, não prevê declínio futuro e não sustenta inferência causal nem recomendação clínica.

## Resultado principal

- Base validada (Revisão 3): **13.252 pessoas** (60 anos ou mais, HAS e/ou DM, sem diagnósticos exclusivamente gestacionais). Prevalência ponderada de dificuldade em pelo menos 1 AIVD: **36,70%** (IC 95%: 35,35%–38,06%).
- Divisão por UPA, sem sobreposição: treino com 10.602 pessoas (5.023 UPAs), teste com 2.650 pessoas (1.299 UPAs). Semente fixa: `SEED = 20261206`.
- Regressão logística ponderada, AUC no teste: **0,709** (Clínico), **0,747** (+ Social), **0,762** (+ Exercício). Limiares definidos só no treino (Youden ponderado, OOF): 0,437 / 0,319 / 0,318.
- XGBoost no bloco completo: AUC **0,766**, contra 0,762 da logística. Diferença 0,004 (faixa exploratória −0,001 a 0,010, que inclui zero). Brier 0,1861 contra 0,1865. A logística ficou como modelo de referência, pela interpretabilidade e pela calibração (inclinação 0,974, contra 1,086 no XGBoost; alvo 1,0).
- **Auditoria por subgrupos (mesmo limiar para todos):** o maior contraste foi por idade. Sensibilidade 41,0% (60–69 anos) e 98,8% (80 anos ou mais), diferença de 57,8 p.p. (faixa exploratória 48,1 a 66,2 p.p.). Especificidade 77,5% e 7,4%, respectivamente. Isso é o desempenho no mesmo limiar. Não mostra que a idade causou a diferença. Não divulgo estimativas para Amarela (n = 26) e Indígena (n = 17), pelos critérios de precisão do projeto.
- **Calibração por grupo:** o grupo Parda teve desvio_medio de **−5,9 p.p.** (faixa exploratória −10,0 a −1,8 p.p.). A média prevista ficou 5,9 p.p. abaixo da prevalência observada nesse grupo. Achado exploratório, no mesmo limiar único.

![Curva ROC ponderada](resultados/roc_ponderada.png)

![Matrizes de confusão](resultados/matrizes_confusao.png)

![Calibração — Logística e XGBoost](resultados/calibracao_comparacao.png)

![Auditoria por subgrupos](resultados/erros_por_subgrupo.png)

![Forest plot — odds ratios do bloco completo](resultados/forest_plot_odds_ratios.png)

![Prevalências ponderadas por grupo — EDA](resultados/grafico_prevalencias_aivd_pos_estratificacao.png)

As prevalências por grupo (Escolaridade, Cor ou raça, Exercício no lazer) usam as tabelas pós-estratificadas do notebook 01. Prevalência maior sem instrução / fundamental incompleto (44,9%) e em quem não faz exercício no lazer (43,7%). Menor com médio completo ou superior (18,2%) e em quem faz exercício (20,1%). Os intervalos são de 95% com pós-estratificação. Grupos com n pequeno e CV alto (Amarela, Indígena) têm intervalos largos e pedem cautela.

Os odds ratios são razões de chances ajustadas no treino, com pesos. Não são razões de prevalência. Como o desfecho é frequente, o OR não vira "% a menos de probabilidade". A tabela `odds_ratios_treino.csv` não traz intervalos inferenciais do desenho amostral, por isso o forest plot não tem barras de intervalo. Exercício no lazer (sim vs. não) teve OR ajustado de 0,453 no bloco completo. Isso descreve uma associação no treino. Não mostra efeito protetor.

## Validação externa (PNS 2013)

Apliquei o modelo congelado (bloco completo, ajustado só no treino da PNS 2019) na PNS 2013, sem retreinar nada — validação temporal, seis anos antes. Base analítica de **5.940 pessoas** (60 anos ou mais, HAS e/ou DM), com as mesmas regras da Revisão 3 e só três harmonizações: `V0025` em vez de `V0025A`, gestação embutida em `Q002`/`Q030`, e faixas de renda reconstruídas de `VDF003` com o salário mínimo de 2013 (R$ 678). Detalhes em `validacao_externa/relatorio_validacao_pns2013.md`.

- **Discriminação:** AUC **0,758** (faixa exploratória 0,738–0,779), contra 0,762 no teste da PNS 2019. A AUC se manteve.
- **Calibração:** o modelo superestima o risco em 2013 — média prevista 37,7% contra prevalência observada 31,6% (+6,1 p.p.), intercepto de calibração −0,341, inclinação 0,952. Corrigir só o intercepto resolve a média (Brier 0,180 para 0,175).
- **Limiar congelado 0,318:** sensibilidade 77,6% e especificidade 57,7% (no teste da PNS 2019: 73,3% e 61,8%).
- **Auditoria:** o contraste por idade se repete — sensibilidade 41,9% (60–69 anos) e 99,1% (80 anos ou mais). Amarela (n = 57) e Indígena (n = 28) seguem sem estimativas divulgadas.

Em uma frase: o modelo **discrimina, mas não calibra** em 2013.

![Curva ROC ponderada — validação externa PNS 2013](validacao_externa/resultados/roc_validacao.png)

![Calibração — validação externa PNS 2013](validacao_externa/resultados/calibracao_validacao.png)

![Auditoria por subgrupos — validação externa PNS 2013](validacao_externa/resultados/erros_por_subgrupo_validacao.png)

## Estrutura do repositório

```text
notebooks/
  01_eda_pns2019.ipynb              # Etapas 1 e 2 — coleta, limpeza e EDA (Revisão 3)
  02_regressao_logistica.ipynb      # Etapa 3.1 — regressão logística ponderada
  03_calibracao_xgboost.ipynb      # Etapa 3.2 — calibração e comparação com XGBoost
  04_auditoria_subgrupos.ipynb     # Etapa 3.3 — auditoria por subgrupos
  gerar_tabelas_post_python.py      # Tabelas pós-estratificadas do R (01, célula 12) reproduzidas em Python
  gerar_figura_eda.py               # Figura da EDA (01, célula 14) a partir dessas tabelas
resultados/
  *.csv                             # só resultados agregados
  *.png                             # figuras, 300 dpi
validacao_externa/
  05_validacao_pns2013.ipynb        # Etapa 4 — validação externa na PNS 2013
  relatorio_validacao_pns2013.md    # relatório da validação (PT + resumo em EN)
  coeficientes_congelados.csv       # intercepto + betas dos três blocos
  scripts/                          # 00 congelar coeficientes, 01 base 2013, 02 validar
  resultados/                       # CSVs e figuras da validação, 300 dpi
app/
  app.py                            # calculadora de triagem (Streamlit), com o modelo congelado
  requirements.txt
README.md
README_EN.md
.gitignore
requirements.txt
```

## Web app

A pasta `app/` tem uma calculadora de triagem com o modelo congelado
(Streamlit). Para rodar localmente: `pip install -r app/requirements.txt`
e `streamlit run app/app.py`. Ela também roda no Streamlit Community
Cloud apontando para `app/app.py` neste repositório. Nada do que é
digitado nela é salvo.

## Como rodar

Abra os notebooks na ordem das etapas. Rode sempre com a raiz do repositório como diretório de trabalho. Os caminhos `dados_pns/`, `resultados/` e `resultados_etapa31/32/33/` são relativos à raiz. Abrir um notebook de dentro de `notebooks/` (ou com outro diretório de trabalho no Colab) faz o código não achar a base validada e cair na reconstrução completa a partir dos microdados do IBGE. Instale as dependências com `pip install -r requirements.txt`. Quando o CSV validado não está disponível, as etapas que precisam dele reconstroem a base a partir das fontes públicas do IBGE. Mantenha a divisão por UPA. Não ajuste o modelo com o teste nem o reutilize como se fosse uma nova validação independente.

Este repositório **não contém microdados, identificadores de partição, nem predições individuais**. O `.gitignore` bloqueia `dados_pns/`, `df_clean_pns2019.csv`, `particao_upas_local.csv` e arquivos de predição individual.

## Notas

- Os títulos das matrizes de confusão trazem o limiar OOF de cada bloco: Clínico 0,437, + Social 0,319, + Exercício 0,318. A virada de sensibilidade/especificidade entre os blocos vem da mudança de ponto de corte.
- `max_depth = 1` nos três blocos do XGBoost quer dizer árvores estritamente aditivas, sem interações relevantes que a logística tenha perdido.
- No XGBoost usei os pesos crus. Dividir os pesos pela média (~1,561) mudava a regularização efetiva: `reg_lambda` virava ~1,561 e `min_child_weight` ~15,6, em vez de 1 e 10. Testei os dois jeitos. Com pesos crus a busca continuou escolhendo profundidade 1 com 300 árvores, a AUC ficou 0,7662 (antes 0,7658) e o Δ AUC 0,0039 (antes 0,0036). Não mudou nada relevante.
- O SHA-256 da base é conferido por assert a cada execução (`5e1d136b…`). O limiar do notebook 04 é recalculado nas dobras do treino e conferido contra o valor original (0,3181034962487719).
- Escolaridade entrou nas medidas, nos gráficos e nos contrastes da etapa 3.3. O `desvio_medio` entrou em `contrastes_exploratorios.csv`.
- A figura da EDA usa as tabelas pós-estratificadas do R (`survey` 4.5, R 4.5.3, instalado via conda-forge/Miniforge). Rodei a célula 12 do notebook 01 e conferi: prevalência 36,70% (IC 35,35%–38,06%), igual à Revisão 3. Sem R, dá para reproduzir as tabelas em Python com o mesmo método (`gerar_tabelas_post_python.py`) e gerar a figura com `gerar_figura_eda.py` — as pontuais são as mesmas, os ICs diferem em no máximo ~0,10 p.p. Detalhe: o R precisa rodar com locale UTF-8 (`LC_ALL=C.UTF-8`); sem isso, os rótulos com acento saem cortados nos CSVs.

## Limitações Metodológicas e Escopo

Estudo transversal e interno. A AUC mede discriminação e não prova utilidade clínica, desempenho futuro ou causalidade. Métricas ponderadas não são inferência completa do plano amostral. As faixas por bootstrap de UPA são exploratórias. A validação temporal na PNS 2013 mostrou que o modelo discrimina fora da base de desenvolvimento, mas superestima o risco lá — se a pergunta for prever declínio futuro, precisa de outro desenho e de validação em outro instrumento. Não apresento a análise de subgrupos como prova de discriminação causal ou de equidade, nem proponho limiares por grupo com base neste teste.

Fontes: [IBGE PNS 2019](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html) e [TRIPOD+AI](https://www.bmj.com/content/385/bmj-2023-078378).
