# Validação externa na PNS 2013 — relatório

**Data:** 07/12/2026 · **Modelo validado:** regressão logística ponderada, bloco completo (clínico + social + exercício), ajustado só no treino da PNS 2019 (n = 10.602), coeficientes congelados em `coeficientes_congelados.csv` (intercepto 0,0784). **Nada foi retreinado na PNS 2013.**

**Conclusão em uma frase:** o modelo **discrimina, mas não calibra** em 2013 — a AUC se mantém (0,758 contra 0,762 no teste da PNS 2019), mas ele superestima o risco em 6,1 p.p. em média; corrigir só o intercepto resolve a média e deixa o Brier em 0,1748.

## Base de validação

Microdados públicos da PNS 2013/IBGE. Mesmas regras da Revisão 3, com três harmonizações (detalhes em `dicionario_harmonizacao.csv`): seleção do morador `V0025`; HAS/DM com a categoria "apenas durante a gravidez" embutida em `Q002`/`Q030`; faixas de renda reconstruídas de `VDF003` com o salário mínimo de 2013 (R$ 678).

| Funil (não ponderado) | n |
|---|---:|
| Total de moradores | 222.385 |
| Idosos (60+) | 23.815 |
| Idosos sorteados (V0025 = 1) | 11.697 |
| Sorteados com peso válido (V00291 > 0) | 11.177 |
| Com ao menos um diagnóstico não gestacional | 6.085 |
| Após exclusão de diagnóstico indeterminado | 5.942 |
| **Amostra analítica final** | **5.940** |

143 pessoas saíram por diagnóstico indeterminado (quase todas sem exame de glicemia: 136 com `Q030` ausente). A prevalência ponderada de dificuldade em pelo menos 1 AIVD foi **31,63%** (IC exploratório por bootstrap de UPA: 29,63%–33,77%), contra 36,70% (IC 35,35%–38,06%) na PNS 2019. A população de 2013 é menos escolarizada (71,3% sem instrução / fundamental incompleto, contra 67,4% em 2019) e pratica menos exercício no lazer (21,9% sim, contra 28,9% em 2019).

## Desempenho — PNS 2019 (teste, n = 2.650) × PNS 2013 (n = 5.940)

| Bloco completo | PNS 2019 (teste) | PNS 2013 |
|---|---:|---:|
| AUC (IC exploratório) | 0,762 | **0,758 (0,738–0,779)** |
| AP | 0,663 | 0,615 |
| Brier | 0,187 | 0,180 |
| Média prevista | 35,7% | 37,7% |
| Prevalência observada | 37,3% | 31,6% |
| Calibração na média (previsto − observado) | −1,6 p.p. | **+6,1 p.p.** |
| Intercepto de calibração | −0,026 | **−0,341** |
| Inclinação de calibração | 0,974 | 0,952 |
| Sensibilidade (limiar 0,318) | 73,3% | 77,6% |
| Especificidade (limiar 0,318) | 61,8% | 57,7% |
| VPP / VPN | — | 45,9% / 84,8% |

Por bloco, a AUC em 2013 foi 0,717 (Clínico), 0,753 (+ Social) e 0,758 (+ Exercício) — o mesmo ordenamento de 2019, com os mesmos ganhos ao acrescentar blocos. A discriminação transportou; a calibração, não: o modelo prevê risco demais em 2013, em todos os blocos e em quase todas as faixas da curva de calibração. A inclinação perto de 1 (0,952) diz que o problema é de nível, não de dispersão — por isso a recalibração de intercepto basta.

![Curva ROC ponderada — validação externa PNS 2013](resultados/roc_validacao.png)

![Calibração — validação externa PNS 2013](resultados/calibracao_validacao.png)

## Recalibração (resultado separado — o modelo original continua sendo o principal)

| Recalibração (bloco completo) | AUC | Brier | Média prevista | Calibração na média |
|---|---:|---:|---:|---:|
| Nenhuma (original) | 0,758 | 0,180 | 37,7% | +6,1 p.p. |
| Só intercepto (−0,341) | 0,758 | 0,175 | 31,6% | 0,0 p.p. |
| Intercepto + inclinação | 0,758 | 0,175 | 31,9% | +0,3 p.p. |

A recalibração de intercepto não muda a AUC (transformação monótona) e não muda o ordenamento. Não reajustei os 17 betas na PNS 2013: isso seria um modelo novo, e precisaria da sua própria validação.

## Auditoria por subgrupos (limiar 0,318, mesmo para todos)

![Auditoria por subgrupos — validação externa PNS 2013](resultados/erros_por_subgrupo_validacao.png)

O contraste por idade se repete quase igual ao de 2019: sensibilidade 41,9% (60–69 anos) e 99,1% (80 anos ou mais), diferença de 57,2 p.p. (faixa exploratória 50,9 a 64,0 p.p.); especificidade 76,7% e 7,3%. Isso é o desempenho no mesmo limiar. Não mostra que a idade causou a diferença.

Por sexo, a sensibilidade foi 83,8% em mulheres e 65,5% em homens (diferença 18,4 p.p., faixa 12,3 a 24,6 p.p.); a especificidade, 46,8% e 72,8%. A AUC por sexo foi parecida (0,757 e 0,762).

Por cor ou raça, a AUC foi 0,775 (Branca), 0,755 (Preta) e 0,734 (Parda); a diferença Parda − Branca foi −0,041 (faixa −0,086 a 0,003, inclui zero). O desvio médio foi positivo em todos os grupos divulgados (o modelo prevê acima do observado em 2013): Branca +7,1 p.p., Preta +8,7 p.p., Parda +3,8 p.p. Em 2019 o sinal era o oposto no grupo Parda (−5,9 p.p.); a inversão acompanha a superestimação geral de 2013, não é um achado isolado de grupo.

Por escolaridade, a sensibilidade foi 82,3% (sem instrução / fundamental incompleto), 54,1% (fundamental completo a médio incompleto) e 45,1% (médio completo ou superior); a especificidade, 44,0%, 74,4% e 88,9%. Não divulgo estimativas para Amarela (n = 57) e Indígena (n = 28), pelos critérios de precisão do projeto.

## Limites desta validação

- É uma validação temporal dentro da mesma família de inquérito: o questionário é o mesmo, então um bom resultado aqui não prova que o modelo funciona com outras perguntas de AIVD (isso ficaria para o ELSI).
- A prevalência menor em 2013 (31,6% contra 36,7%) pode refletir mudança real no período, diagnóstico ou comportamento — não dá para separar esses efeitos com estes dados.
- Os ICs por bootstrap de UPA são exploratórios: não reproduzem todos os estágios, estratos e calibração da PNS, nem incorporam a incerteza dos coeficientes congelados.
- Estudo transversal e exploratório, como o original. Não é diagnóstico de dependência, não prevê declínio futuro e não sustenta inferência causal nem recomendação clínica.

## Arquivos

- `05_validacao_pns2013.ipynb` — registro executável (passos 0 a 7)
- `scripts/00_congelar_coeficientes.py`, `01_construir_base_pns2013.py`, `02_validar_pns2013.py`
- `coeficientes_congelados.csv` — intercepto + betas dos três blocos
- `funil_pns2013.csv`, `dicionario_harmonizacao.csv`
- `resultados/desempenho_validacao.csv`, `descricao_populacao.csv`, `calibracao_faixas.csv`, `matrizes_confusao.csv`, `auditoria_subgrupos.csv`, `contrastes_exploratorios.csv`, `recalibracao.csv`
- `resultados/roc_validacao.png`, `calibracao_validacao.png`, `erros_por_subgrupo_validacao.png` (300 dpi)

Os microdados da PNS 2013 e a base `df_clean_pns2013.csv` ficam só no disco local, fora do repositório.

---

## English summary

**External (temporal) validation on PNS 2013 — report.**

The frozen PNS 2019 model (weighted logistic regression, full clinical + social + leisure-exercise block, fitted on the 2019 training set, n = 10,602; frozen intercept 0.0784) was applied to PNS 2013 without refitting. Analytic N = 5,940 (3,627 PSUs). Weighted IADL-difficulty prevalence was 31.63% (exploratory UPA-bootstrap CI 29.63%–33.77%), vs 36.70% in PNS 2019.

**One-sentence conclusion:** the model **discriminates but does not calibrate** on 2013 — AUC held at 0.758 (0.738–0.779) vs 0.762 on the PNS 2019 test set, but it overestimates risk by 6.1 p.p. on average (calibration intercept −0.341, slope 0.952). At the frozen 0.318 threshold, sensitivity was 77.6% and specificity 57.7% (vs 73.3% and 61.8% in 2019). Intercept-only recalibration fixes the mean (Brier 0.180 → 0.175) without changing the AUC. The age contrast repeated almost exactly (sensitivity 41.9% at 60–69 vs 99.1% at 80+). Amarela (n = 57) and Indígena (n = 28) estimates are suppressed per the project's precision rule.
