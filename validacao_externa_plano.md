# Validação externa do modelo PNS 2019 — estudo de viabilidade e protocolo

**Data:** 07/12/2026 · **Status:** estudo de viabilidade — a validação ainda NÃO foi executada e nenhum microdado novo foi baixado.
**Modelo a validar:** regressão logística ponderada, bloco completo (clínico + social + exercício), do projeto PNS 2019 (repo `imatheusn/pns-2019-aivd-idosos-has-d-m`).
**Desempenho original (teste PNS 2019, n = 2.650):** AUC 0,762; limiar OOF 0,318; sensibilidade 73,3%; especificidade 61,8%; Brier 0,1865; prevalência ponderada 36,70% (IC 95% 35,35%–38,06%).

---

## 1. O modelo a validar (especificação congelada)

O modelo de referência foi ajustado **só no treino** da PNS 2019 (n = 10.602) e congelado. A validação externa aplica esses coeficientes **sem retreinar**.

| Preditora | Codificação | Referência |
|---|---|---|
| Idade | `(idade − 70) / 5` (contínua, por 5 anos) | — |
| Sexo | Masculino = 1 | Feminino |
| Perfil HAS/DM | DM isolado; HAS e DM | HAS isolada |
| Escolaridade | Fund. comp. a Médio inc.; Médio comp. ou Superior | Sem instrução / Fund. inc. |
| Faixa de renda per capita | Até ¼ SM; >¼ a ½ SM; >1 a 2 SM; >2 a 3 SM; >3 a 5 SM; >5 SM | >½ a 1 SM |
| Cor ou raça | Preta; Parda; Amarela; Indígena | Branca |
| Exercício no lazer (3 meses) | Sim = 1 | Não |

**Coeficientes (betas) do bloco completo** — de `resultados/odds_ratios_treino.csv`:

| Termo | Beta | OR |
|---|---|---|
| Idade (a cada 5 anos) | 0,5072 | 1,661 |
| Sexo masculino | −0,6033 | 0,547 |
| DM isolado | 0,0985 | 1,104 |
| HAS e DM | 0,3696 | 1,447 |
| Fund. comp. a Médio inc. | −0,4214 | 0,656 |
| Médio comp. ou Superior | −0,5987 | 0,550 |
| Até ¼ SM | 0,2878 | 1,333 |
| >¼ a ½ SM | 0,2603 | 1,297 |
| >1 a 2 SM | −0,2557 | 0,774 |
| >2 a 3 SM | −0,5984 | 0,550 |
| >3 a 5 SM | −0,7636 | 0,466 |
| >5 SM | −0,8414 | 0,431 |
| Preta | 0,0190 | 1,019 |
| Parda | −0,1200 | 0,887 |
| Amarela | −0,1996 | 0,819 |
| Indígena | −0,1098 | 0,896 |
| Exercício no lazer (sim) | −0,7926 | 0,453 |

**⚠️ Passo 0 obrigatório antes de qualquer validação:** o **intercepto não está salvo em nenhum CSV do projeto** (o `odds_ratios_treino.csv` traz só os betas; o objeto do modelo não foi persistido). É preciso reexecutar o ajuste do notebook 02 (determinístico, `SEED = 20261206`) e exportar intercepto + betas num arquivo congelado (ex.: `resultados/coeficientes_modelo_congelado.csv`). Sem o intercepto não há probabilidade prevista — e, portanto, não há validação. Esse passo usa só a base PNS 2019 já validada e leva minutos.

**Desfecho a reproduzir:** dificuldade em pelo menos 1 AIVD (qualquer dificuldade, inclusive pequena, em K022 compras, K025 finanças, K028 remédios, K031 ir ao médico, K034 transporte; K028 = 5 "não faz uso de medicamentos" conta como sem dificuldade nesse item, como na Revisão 3).

---

## 2. Tabela comparativa das bases candidatas

| Critério | **A. PNS 2013** | **B. ELSI-Brasil onda 3 (2023–24)** |
|---|---|---|
| Acesso | Público, sem cadastro — `ftp.ibge.gov.br/PNS/2013/Microdados/` | Gratuito **com cadastro** no site do ELSI (`elsi.cpqrr.fiocruz.br`) |
| Download | `PNS_2013.zip`, **20,5 MB** (confirmado por HEAD em 07/12/2026) | Stata 13 ou CSV; tamanho não publicado (onda 2 ≈ dezenas de MB) |
| População | Nacional, domiciliar; 60.202 moradores selecionados; **11.177 idosos 60+ com questionário completo** (publicado) | Nacional, 50+, 70 municípios; **10.773 participantes na onda 3** (site oficial); **6.053 com 60+** (resumo no Zenodo) |
| N analítico estimado (60+, HAS e/ou DM) | **~6.500** (11.177 × ~59%, mesma taxa da PNS 2019; confirmar após baixar) | **~3.300–3.900** (6.053 × ~55–65%; estimativa — confirmar após baixar) |
| Desfecho AIVD | **Idêntico** — mesmos 5 itens, mesmos códigos K022/K025/K028/K031/K034, mesmas categorias | **Aproximado** — escala de Lawton, 8 itens (sim/não); 4 dos 5 itens PNS têm equivalente; "ir ao médico" não tem; Lawton acrescenta refeições, tarefas domésticas e telefone |
| Exercício no lazer | **Idêntico** — P034, mesma pergunta, últimos 3 meses | **Não equivalente** — IPAQ curto (últimos 7 dias, todos os domínios, ≥150 min/sem); não separa lazer |
| Escolaridade | **Idêntica** — VDD004A, mesmos 7 níveis, mesmas faixas | Aproximada — anos de estudo (contínuo); faixas por nível concluído precisam de aproximação |
| Renda per capita | **Reconstruível exatamente** — VDF003 contínua em R$; faixas em SM com SM 2013 = R$ 678 | Reconstruível — renda domiciliar contínua + nº de moradores; SM 2023 = R$ 1.320 / 2024 = R$ 1.412 (onda atravessa os dois anos) |
| Cor ou raça | **Idêntica** — C009, mesmas categorias | Equivalente — cor/raça autodeclarada, categorias IBGE |
| HAS/DM | **Equivalente** — Q002/Q030 com categoria própria "apenas durante a gravidez" (mais simples que 2019); Q001/Q029 ("nunca mediu") existem | Equivalente — diagnóstico médico autorreferido; sem distinção de gestação (limitação menor em 60+) |
| Desenho amostral | **Idêntico em estrutura** — UPA, estrato V0024, peso calibrado V00291, pós-estratificação V0029/V00292/V00293 | Equivalente — `peso_calibrado`, `upa`, `estrato` |
| Tipo de validação | **Temporal** (2013 → 2019, 6 anos) + geográfica implícita (mesma cobertura nacional) | **Externa por instrumento e por estudo** (outro inquérito, outro questionário) |
| Principal risco | Mudança temporal real (prevalência, diagnóstico, comportamento) pode derrubar a calibração mesmo com o modelo certo | Desfecho e exercício não são os mesmos; só os blocos clínico + social são validáveis diretamente |
| Esforço estimado | **~6–10 h** de trabalho (ver §7) | **~15–25 h** (cadastro + harmonização + 2 desfechos em sensibilidade) |

---

## 3. Candidata A — PNS 2013: mapeamento verificado no dicionário oficial

Fonte verificada em 07/12/2026: `Dicionario_e_input_20200930.zip` (dicionário oficial da PNS 2013, lido variável por variável). Microdados públicos, atualizados em 25/08/2020, arquivo único `PNS_2013.zip` (20,5 MB). O pacote R `PNSIBGE` (`get_pns(year = 2013)`) baixa e monta o desenho automaticamente — mesmo fluxo usado na PNS 2019.

### 3.1 O que é idêntico (aplicar sem mudar nada)

| Variável 2019 | Variável 2013 | Veredito |
|---|---|---|
| K022, K025, K028, K031, K034 (desfecho) | Mesmos códigos, mesmo texto, categorias 1–4; K028 tem categoria 5 "não faz uso de medicamentos" | **Idêntico** — a construção do desfecho da Revisão 3 se replica linha por linha |
| P034 (exercício, 3 meses) | Mesmo código e texto ("Nos últimos três meses, o(a) Sr(a) praticou algum tipo de exercício físico ou esporte?"), Sim/Não | **Idêntico** |
| VDD004A (escolaridade) | Mesmo código, mesmos 7 níveis | **Idêntico** — mesmos cortes `pd.cut(bins=[0,2,4,7])` |
| C006 (sexo), C008 (idade) | Mesmos códigos e categorias | **Idêntico** |
| C009 (cor ou raça) | Mesmo código; Branca/Preta/Amarela/Parda/Indígena + 9 Ignorado | **Idêntico** |
| UPA_PNS, V0024 (estrato) | Mesmos códigos | **Idêntico** |
| V0029, V00291, V00292, V00293 (pesos e pós-estratificação) | Mesmos códigos e papéis | **Idêntico** — dá para reproduzir a variância pós-estratificada com `survey` |

### 3.2 O que precisa de harmonização (pequena)

| Item | Diferença | Como harmonizar |
|---|---|---|
| Seleção do morador | 2019 usa `V0025A`; 2013 usa **`V0025`** (1 = selecionado) | Trocar o nome da variável no filtro; o resto é igual |
| Diagnóstico HAS/DM | 2019 usa Q00201/Q03001 + Q00202/Q03002 (pergunta separada de gestação); 2013 usa **Q002/Q030 com categoria 2 = "Apenas durante a gravidez"** embutida | Regra 2013: Q002 = 1 → HAS crônica; = 2 → só gestacional (excluir como crônica); = 3 → não. O mesmo para Q030/DM. Mais simples que 2019 |
| Filtro "nunca mediu" | 2019 usa Q00101/Q02901 | 2013 usa **Q001/Q029**, com categoria 6 = "Nunca" / "Nunca fez" — mesma lógica de diagnóstico indeterminado |
| Faixa de renda | 2019 usa `VDF004` (faixas prontas em SM); **2013 não tem VDF004** | Reconstruir de `VDF003` (renda domiciliar per capita contínua, em R$): dividir pelo SM 2013 (**R$ 678,00**) e aplicar os mesmos cortes: ≤¼; >¼–½; >½–1 (ref.); >1–2; >2–3; >3–5; >5 SM. Atenção: VDF003 exclui rendimentos de pensionistas/empregados domésticos e parentes — mesma definição da variável derivada de 2019, a confirmar na execução |
| Q003/Q031 (idade ao diagnóstico) | Existem em 2013, não são usados no modelo | Ignorar |

### 3.3 O que não existe em 2013

Nada do que o modelo precisa. Todas as 7 preditoras e o desfecho existem ou são reconstruíveis.

### 3.4 Riscos específicos da PNS 2013

- **Deriva temporal (2013 → 2019):** em 6 anos mudaram prevalência de HAS/DM diagnosticada, escolaridade e prática de exercício. Esperar alguma perda de calibração (intercepto) mesmo que a discriminação (AUC) se mantenha — isso é o achado típico e esperado de validação temporal, não um fracasso.
- **N menor:** ~6.500 vs 13.252 na PNS 2019. Ainda suficiente para AUC e calibração, mas os subgrupos pequenos (Amarela, Indígena) terão ainda menos gente — manter a mesma regra de supressão do projeto.
- **Não testa generalização para outro instrumento:** como o questionário é o mesmo, uma boa validação em 2013 não prova que o modelo funciona com outras perguntas de AIVD.

---

## 4. Candidata B — ELSI-Brasil onda 3 (2023–2024): mapeamento

Fontes verificadas em 07/12/2026: página de acesso a dados do ELSI (`elsi.cpqrr.fiocruz.br/data-access/`), página "What is" do ELSI e artigos usando a onda 3. **Dados transversais das ondas 1, 2 e 3 disponíveis após cadastro gratuito** (arquivos Stata 13 e CSV). Não é preciso justificar projeto nem pagar. Condições de uso: citar o estudo e o CAAE da onda 3 (58766322.6.0000.5091) e notificar publicações ao `elsi@fiocruz.br`.

### 4.1 O que é equivalente

- **Desenho:** `peso_calibrado`, `upa`, `estrato` — dá para aplicar o modelo com pesos e ICs por linearização de Taylor, como na PNS.
- **Idade e sexo:** contínuo/categórico, equivalentes.
- **Cor ou raça:** autodeclarada, categorias IBGE.
- **HAS/DM:** diagnóstico médico autorreferido. Sem pergunta de gestação — em 60+ o impacto é desprezível, mas registre como limitação.
- **Escolaridade e renda:** existem como anos de estudo e renda domiciliar contínua — reconstruíveis por aproximação (ver §4.2).

### 4.2 O que precisa de harmonização (média a grande)

| Item | Diferença | Como harmonizar |
|---|---|---|
| Desfecho AIVD | Lawton, 8 itens sim/não (telefone, compras, refeições, tarefas domésticas, transporte, remédios, finanças + 1 item) | **Desfecho principal:** dificuldade em ≥1 item de Lawton. **Sensibilidade obrigatória:** desfecho restrito aos 4 itens que coincidem com a PNS (compras, finanças, remédios, transporte). Reportar os dois; se divergirem, vale o restrito. "Ir ao médico" (K031) não existe no Lawton |
| Exercício | IPAQ curto: últimos 7 dias, todos os domínios, sem separar lazer | **Não há equivalente direto.** Duas opções: (a) validar só os blocos clínico + social no ELSI (recomendado); (b) usar "≥150 min/semana de AF (IPAQ)" como proxy do bloco completo — mas aí o coeficiente de exercício da PNS não se aplica ao construto; seria um modelo diferente, não validação. **Decidir antes de começar** |
| Escolaridade | Anos de estudo (contínuo) | Aproximação por anos: 0 = sem instrução; 1–8 ≈ fund. incompleto; 9–11 ≈ fund. comp. a médio inc.; ≥12 ≈ médio comp. ou superior. É aproximação — o PNS mede nível concluído, o ELSI mede anos. Documentar a regra e testar uma alternativa (ex.: corte em 8/11 anos) |
| Renda | Renda domiciliar contínua + nº de moradores | Calcular renda per capita = renda domiciliar / moradores; faixas em SM da data da entrevista (R$ 1.320 em 2023, R$ 1.412 em 2024 — usar o SM vigente no ano da entrevista de cada participante, se a data existir; senão, R$ 1.320 para todos e sensibilidade com R$ 1.412) |

### 4.3 Estimativa de N

Onda 3: 10.773 participantes (site oficial). Com 60+: 6.053 (resumo no Zenodo; outro artigo fala em 8.571, número incompatível com a proporção 50+/60+ das ondas anteriores — usar 6.053 como referência e conferir no arquivo). Aplicando ~55–65% com HAS e/ou DM (na PNS 2019 foram 59% dos 60+ selecionados): **~3.300–3.900 pessoas**. Menor que a PNS 2013 e com mais harmonização — é o preço da validação por outro instrumento.

### 4.4 Riscos específicos do ELSI

- O desfecho não é o mesmo instrumento: uma AUC menor no ELSI pode refletir a diferença Lawton × PNS, não um problema do modelo.
- O bloco completo (com exercício) não é validável sem proxy — e com proxy deixa de ser validação pura.
- Amostra menor e só 70 municípios (vs cobertura nacional da PNS): ICs mais largos, auditoria por subgrupo mais limitada.
- **Vantagem única:** é a única candidata que testa o modelo fora da família PNS — se a AUC se mantiver no ELSI, a evidência de generalização é muito mais forte. E o ELSI é o mesmo estudo do TCC do Matheus, então o trabalho serve aos dois projetos (sem misturar as bases: aqui é validação do modelo PNS 2019; o TCC é um estudo próprio).

---

## 5. Candidatas descartadas

| Base | Motivo |
|---|---|
| **PNS 2024** | Não há diretório de microdados no FTP do IBGE (em `ftp.ibge.gov.br/PNS/` só existem `2013/` e `2019/`; conferido em 07/12/2026). Uma versão em desenvolvimento do pacote `PNSIBGE` menciona 2024, mas sem microdados públicos não há o que validar. Acompanhar — se sair, vira a melhor candidata (validação prospectiva). |
| **PNAD Contínua** | Não tem itens de AIVD nem o módulo K; não dá para construir o desfecho. |
| **SABE (Saúde, Bem-estar e Envelhecimento, SP)** | Só município de São Paulo, última onda 2015, acesso mais restrito, sem representatividade nacional. Não vale o esforço para este modelo. |

---

## 6. Protocolo mínimo de validação externa (vale para qualquer base escolhida)

Seguir TRIPOD+AI para validação externa. **Não retreinar nada** na base de validação, exceto onde indicado como recalibração (passo 6, opcional e reportado separadamente).

### Passo 0 — Congelar o modelo (antes de tocar na base nova)
1. Reexecutar o ajuste do notebook 02 (treino PNS 2019, `SEED = 20261206`) e exportar `coeficientes_modelo_congelado.csv` com intercepto + 17 betas do bloco completo (e dos blocos clínico e + social, para validação por bloco).
2. Registrar os limiares OOF congelados: clínico 0,437; + social 0,319; completo **0,318**.

### Passo 1 — Construir a base de validação com as MESMAS regras
1. Elegibilidade: 60+, morador selecionado com peso válido, HAS e/ou DM (excluindo só gestacional), dados completos nas 7 preditoras e no desfecho.
2. Aplicar o funil de elegibilidade e publicar a tabela do funil (como na Revisão 3), para comparar com a PNS 2019.
3. Harmonizar variáveis conforme §3 ou §4 e registrar cada decisão num dicionário de harmonização (variável, origem, regra, o que mudou).
4. Nunca publicar microdados nem predições individuais; só agregados.

### Passo 2 — Aplicar o modelo congelado
1. Calcular o preditor linear com intercepto + betas congelados e transformar em probabilidade. Nada de reajustar coeficientes.
2. Descrever a população de validação (n, prevalência ponderada do desfecho com IC, distribuição das preditoras) lado a lado com a PNS 2019.

### Passo 3 — Discriminação
1. **AUC ponderada** (pesos da base de validação) com IC por bootstrap pareado por UPA (500 réplicas, mesmo método do projeto) — comparar com 0,762.
2. AP (precisão média) e Brier, com a mesma referência do projeto (prevalência do treino PNS 2019 como probabilidade constante).

### Passo 4 — Calibração (o ponto mais informativo da validação)
1. **Calibração na média (calibration-in-the-large):** prevalência observada vs média prevista.
2. **Inclinação e intercepto de calibração:** regressão do desfecho no preditor linear (logito) — alvo inclinação 1,0 e intercepto 0.
3. Curva de calibração por decis de risco previsto + gráfico (mesmo estilo de `calibracao_comparacao.png`).
4. Se a calibração falhar, **não** corrigir silenciosamente: reportar o modelo original e, em separado, a recalibração (passo 6).

### Passo 5 — Desempenho no limiar congelado
1. Sensibilidade, especificidade, VPP e VPN no limiar **0,318** (e 0,437/0,319 para os outros blocos), ponderados.
2. Matriz de confusão ponderada, no mesmo formato do projeto.
3. Comparar com o teste PNS 2019 (sens. 73,3%, esp. 61,8%).

### Passo 6 — Recalibração (opcional, sempre separada do resultado principal)
1. **Só intercepto** (corrige a prevalência) — primeiro degrau, recomendado se só a média estiver errada.
2. **Intercepto + inclinação** — segundo degrau, se a inclinação estiver longe de 1.
3. **Nunca** reajustar os 17 betas na base de validação e chamar de validação — isso é um modelo novo e precisa da sua própria validação.

### Passo 7 — Auditoria por subgrupos (mesmo padrão do notebook 04)
1. Sensibilidade/especificidade e desvio médio por idade, sexo, escolaridade, cor ou raça e perfil HAS/DM, no mesmo limiar para todos.
2. Manter a regra de supressão do projeto (não divulgar estimativas de grupos com n pequeno / CV alto, como Amarela e Indígena na PNS 2019).
3. No ELSI, repetir a auditoria para o desfecho Lawton completo e para o restrito (4 itens).

### Passo 8 — Reportar
1. Tabela "PNS 2019 (desenvolvimento) × base externa" com AUC, calibração, sens/esp e prevalência.
2. Conclusão em uma frase: o modelo **transporta** (discrimina e calibra), **discrimina mas não calibra** (vale recalibração), ou **não transporta**.
3. Publicar como novo notebook/pasta no repo (ex.: `notebooks/05_validacao_externa_pns2013.ipynb` + `resultados_validacao_externa/`) ou como repositório separado — decidir antes (ver §8).

---

## 7. Recomendação e esforço

### Recomendação: começar pela **PNS 2013**

Motivos: (1) é a única candidata em que **tudo** é idêntico ou reconstruível com regra exata — desfecho, exercício, escolaridade, desenho e pesos; (2) acesso imediato, sem cadastro, download de 20,5 MB; (3) valida o bloco completo, inclusive exercício; (4) N estimado de ~6.500, o maior entre as candidatas; (5) é uma validação temporal de verdade (2013 → 2019), o tipo de validação que revisores e bancas de mestrado mais valorizam depois da validação em outro estudo.

Depois, se o resultado for bom, fazer o ELSI como segunda validação — aí o argumento fica completo: o modelo aguenta mudança de tempo (PNS 2013) **e** mudança de instrumento/estudo (ELSI).

### Esforço estimado — PNS 2013

| Etapa | Tempo estimado |
|---|---|
| Passo 0 (congelar coeficientes) | ~0,5 h |
| Download + leitura da base (reaproveitar o código da Revisão 3, trocando nomes de variáveis) | ~1–2 h |
| Harmonização da renda (VDF003 → faixas) + funil de elegibilidade | ~1–2 h |
| Aplicar modelo + AUC/calibração/limiar | ~1–2 h |
| Auditoria por subgrupos + figuras | ~1–2 h |
| Texto (README/nota + tabelas) e publicação | ~1–2 h |
| **Total** | **~6–10 h** (1–2 dias de trabalho, sem contar eventuais surpresas no dicionário) |

ELSI, para comparação: + cadastro e download (~1 h), + harmonização do desfecho e das faixas (~4–6 h), + análise em duplicata (Lawton completo e restrito, ~2–3 h) → **~15–25 h**.

---

## 8. O que falta decidir (para o Matheus)

1. **Qual base primeiro?** Recomendação: PNS 2013 (§7). Confirmar antes de baixar.
2. **Onde publicar?** Nova pasta/notebook no mesmo repo PNS 2019, ou repositório separado de validação? (Sugestão: mesmo repo, pasta `validacao_externa/`, para o portfólio ficar num só lugar.)
3. **Refazer o ajuste no treino completo?** O modelo congelado foi ajustado só no treino (n = 10.602). Uma alternativa é reajustar nos 13.252 e validar esse — mas aí o modelo validado não é exatamente o publicado. Decidir e registrar; o padrão é validar o publicado.
4. **ELSI depois?** Se sim, decidir antes se o exercício entra como proxy IPAQ (não recomendado) ou se o ELSI valida só clínico + social.
5. **Nada para decidir agora sobre ética:** as duas bases são públicas/anônimas; o ELSI pede cadastro e citação, a PNS não pede nada.

---

## Fontes consultadas (07/12/2026)

- Dicionário oficial PNS 2013 (`Dicionario_e_input_20200930.zip`, `ftp.ibge.gov.br/PNS/2013/Microdados/Documentacao/`) — lido variável por variável; microdados em `PNS_2013.zip` (20.519.716 bytes).
- Página IBGE PNS 2013 e listagem do FTP (`ftp.ibge.gov.br/PNS/` — só existem `2013/` e `2019/`, sem `2024/`).
- ELSI-Brasil, páginas de acesso a dados e "What is" (`elsi.cpqrr.fiocruz.br`): ondas 1–3 disponíveis após cadastro; desenho com `peso_calibrado`, `upa`, `estrato`; IADL pela escala de Lawton; atividade física pelo IPAQ curto.
- Prevalência e N da PNS 2013: idosos 60+ com questionário completo n = 11.177 (artigo SciELO sobre multimorbidade, PNS 2013 e 2019).
- Onda 3 do ELSI: 10.773 participantes; 6.053 com 60+ (resumo no Zenodo; há um artigo que cita 8.571 — divergência a conferir no arquivo).
- Salário mínimo 2013: R$ 678,00; 2023: R$ 1.320; 2024: R$ 1.412.

---

## English summary

**External validation of the PNS 2019 IADL-difficulty model — feasibility study.**

The frozen model is a weighted logistic regression (clinical + social + leisure-exercise blocks; test AUC 0.762, threshold 0.318) fitted on the PNS 2019 training set (n = 10,602). Before any validation, its intercept must be recovered — it is not stored in any project file — by refitting notebook 02 and exporting a frozen coefficients file.

- **PNS 2013 (recommended first):** public microdata, no registration, 20.5 MB download. The outcome (5 IADL items), leisure exercise, schooling, sex, age, race/color, survey design and calibrated weights are identical to 2019 (verified variable by variable in the official 2013 dictionary). Only income bands must be rebuilt from continuous per-capita income (VDF003) using the 2013 minimum wage (R$ 678); the resident-selection flag is `V0025` (not `V0025A`); hypertension/diabetes have a built-in "gestational only" category. Expected analytic N ≈ 6,500. Effort ≈ 6–10 hours. This is a temporal validation (2013 → 2019).
- **ELSI-Brazil wave 3 (2023–24):** free after registration; 10,773 participants, ~6,053 aged 60+, expected analytic N ≈ 3,300–3,900. IADL is measured with the Lawton scale (8 yes/no items, only 4 overlap the PNS items) and physical activity with the short IPAQ (last 7 days, all domains) — so the outcome is approximate and the exercise block cannot be validated directly; only the clinical + social blocks can. Effort ≈ 15–25 hours. Best as a second validation.
- **Discarded:** PNS 2024 (no microdata on the IBGE FTP), PNAD Contínua (no IADL items), SABE (São Paulo only, last wave 2015).
- **Minimum protocol:** apply frozen coefficients without refitting; weighted AUC, calibration slope/intercept and calibration curve, sensitivity/specificity at the frozen 0.318 threshold, subgroup audit with the project's suppression rule; optional intercept-only or intercept+slope recalibration reported separately, never silently.
