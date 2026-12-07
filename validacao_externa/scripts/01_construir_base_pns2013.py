"""Passo 1 — Construir a base analítica da PNS 2013 com as MESMAS regras
da Revisão 3 da PNS 2019, aplicando só as harmonizações do plano:

- Seleção do morador: V0025 (2013) em vez de V0025A (2019).
- HAS/DM: Q002/Q030 com categoria 2 = "Apenas durante a gravidez"
  embutida (2019 usava Q00201/Q03001 + Q00202/Q03002 separadas).
  Q001/Q029 = 6 ("Nunca" / "Nunca fez") deixam Q002/Q030 ausentes,
  como na 2019 — caem na exclusão de diagnóstico indeterminado.
- Renda: VDF004 não existe em 2013. Faixas reconstruídas de VDF003
  (renda domiciliar per capita contínua, em R$) com SM 2013 = R$ 678:
  1 até ¼ SM; 2 >¼–½; 3 >½–1 (ref.); 4 >1–2; 5 >2–3; 6 >3–5; 7 >5 SM.
- Desfecho AIVD, exercício (P034), escolaridade (VDD004A), cor/raça
  (C009), sexo, idade, UPA, estrato e pesos: idênticos a 2019.

Saídas (todas locais, NUNCA vão para o GitHub):
  validacao_externa/dados_pns2013/df_clean_pns2013.csv
  validacao_externa/funil_pns2013.csv
  validacao_externa/dicionario_harmonizacao.csv
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DADOS = ROOT / "validacao_externa" / "dados_pns2013"
OUT = ROOT / "validacao_externa"
SM_2013 = 678.0


def ler_colunas_pns(caminho_txt, caminho_sas, variaveis):
    padrao = re.compile(r"@(\d+)\s+([A-Za-z0-9_]+)\s+\$?(\d+)\.")
    mapa = {}
    with open(caminho_sas, "r", encoding="latin-1") as f:
        for linha in f:
            m = padrao.search(linha)
            if m:
                ini = int(m.group(1)) - 1
                mapa[m.group(2).upper()] = (ini, ini + int(m.group(3)))
    validas = [v.upper() for v in variaveis if v.upper() in mapa]
    faltantes = set(v.upper() for v in variaveis) - set(validas)
    if faltantes:
        raise ValueError(f"Variáveis obrigatórias ausentes no mapa SAS: {sorted(faltantes)}")
    colspecs = [mapa[v] for v in validas]
    # O arquivo 2013 usa "." para valor ausente; sem isso os pesos viram texto.
    return pd.read_fwf(caminho_txt, colspecs=colspecs, names=validas, na_values=["."])


vars_selecionadas = [
    "UPA_PNS", "V0024", "V0025", "V0029", "V00291", "V00292", "V00293",
    "C006", "C008", "C009",
    "VDD004A", "VDF003",
    "Q001", "Q002", "Q029", "Q030",
    "P034",
    "K022", "K025", "K028", "K031", "K034",
]

df_pns = ler_colunas_pns(str(DADOS / "PNS_2013.txt"), str(DADOS / "input_PNS_2013.sas"), vars_selecionadas)
print(f"Microdados PNS 2013 carregados: {df_pns.shape[0]:,} registros e {df_pns.shape[1]} variáveis.")

selecionado = df_pns["V0025"].eq(1)
selecionado_valido = selecionado & df_pns["V00291"].gt(0)
print("Moradores selecionados (V0025 = 1):", int(selecionado.sum()))
print("Selecionados com peso válido (V00291 > 0):", int(selecionado_valido.sum()))

campos = ["V0024", "UPA_PNS", "V0029", "V00291", "V00292", "V00293"]
ausentes = df_pns.loc[selecionado_valido, campos].isna().sum()
print("Ausentes no desenho entre selecionados com peso válido:\n", ausentes)
assert not ausentes.any(), "campos do desenho ausentes"
for campo in ["V0029", "V00291", "V00292"]:
    assert (df_pns.loc[selecionado_valido, campo] > 0).all(), campo

# --- funil de elegibilidade (mesma lógica da Revisão 3) ---
n_total = len(df_pns)
df_idosos = df_pns[df_pns["C008"] >= 60].copy()
df_selecionados = df_idosos[df_idosos["V0025"].eq(1)].copy()
df_sel_validos = df_selecionados.loc[selecionado_valido.reindex(df_selecionados.index)].copy()

# Q002/Q030: 1 = Sim (crônico), 2 = apenas durante a gravidez, 3 = Não.
# has_clinica/dm_clinica: 1 = diagnóstico crônico, 2 = sem diagnóstico crônico.
df_sel_validos["has_clinica"] = df_sel_validos["Q002"].map({1: 1, 2: 2, 3: 2})
df_sel_validos["dm_clinica"] = df_sel_validos["Q030"].map({1: 1, 2: 2, 3: 2})
positivos_nao_gestacionais = (
    df_sel_validos["has_clinica"].eq(1) | df_sel_validos["dm_clinica"].eq(1)
)
df_elegivel = df_sel_validos.loc[positivos_nao_gestacionais].copy()

print("\n=== FUNIL AMOSTRAL PNS 2013 (NÃO PONDERADO) ===")
print(f"1. Total de moradores na PNS 2013:                      {n_total:,}")
print(f"2. Idosos (>= 60 anos):                                 {len(df_idosos):,}")
print(f"3. Idosos sorteados (V0025 = 1):                        {len(df_selecionados):,}")
print(f"4. Idosos sorteados com peso válido (V00291 > 0):       {len(df_sel_validos):,}")
print(f"5. Idosos com ao menos um diagnóstico não gestacional: {len(df_elegivel):,}")
print(f"   HAS só gestacional (Q002 = 2):                      {int((df_sel_validos['Q002'] == 2).sum()):,}")
print(f"   DM só gestacional (Q030 = 2):                       {int((df_sel_validos['Q030'] == 2).sum()):,}")

print("\n=== AUDITORIA NA AMOSTRA ELEGÍVEL ===")
for col in ["C006", "C009", "VDD004A", "VDF003", "Q002", "Q030", "P034",
            "K022", "K025", "K028", "K031", "K034"]:
    vc = df_elegivel[col].value_counts(dropna=False).sort_index()
    print(f"\n--- {col} ---\n{vc.to_string()}")
print("\nQ002 ausente (nunca mediu pressão):", int(df_elegivel["Q002"].isna().sum()),
      "| Q030 ausente (nunca fez glicemia):", int(df_elegivel["Q030"].isna().sum()))

# --- construção defensiva da base analítica (mesma da Revisão 3) ---
n_inicial = len(df_elegivel)
mask_diag = df_elegivel["has_clinica"].isin([1, 2]) & df_elegivel["dm_clinica"].isin([1, 2])
df_s1 = df_elegivel[mask_diag].copy()
print(f"\n1. Amostra elegível inicial (HAS e/ou DM):      {n_inicial:,}")
print(f"   Excluídos por diagnóstico incompleto HAS/DM: {n_inicial - len(df_s1):,} (restam {len(df_s1):,})")

cols_aivd_4 = ["K022", "K025", "K031", "K034"]
cols_aivd_all = cols_aivd_4 + ["K028"]
tem_dificuldade = df_s1[cols_aivd_all].isin([1, 2, 3]).any(axis=1)
sem_dificuldade = df_s1[cols_aivd_4].eq(4).all(axis=1) & df_s1["K028"].isin([4, 5])
df_s1["incapacidade_aivd"] = np.select([tem_dificuldade, sem_dificuldade], [1.0, 0.0], default=np.nan)
print(f"   Indeterminados nas AIVDs (código 9 ou NaN):  {df_s1['incapacidade_aivd'].isna().sum():,}")

# renda: faixas em SM 2013 a partir de VDF003 (R$ contínuo)
vdf = df_s1["VDF003"].astype(float)
faixa = pd.cut(
    vdf / SM_2013,
    bins=[-np.inf, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0, np.inf],
    labels=[1, 2, 3, 4, 5, 6, 7],
).astype("float")
print("   Ausentes em VDF003 (renda):", int(vdf.isna().sum()))

df_clean = pd.DataFrame(index=df_s1.index)
df_clean["upa"] = df_s1["UPA_PNS"]
df_clean["estrato"] = df_s1["V0024"]
df_clean["peso"] = df_s1["V00291"]
df_clean["incapacidade_aivd"] = df_s1["incapacidade_aivd"]
df_clean["idade"] = df_s1["C008"]
df_clean["sexo"] = df_s1["C006"].map({1: "Masculino", 2: "Feminino"})
has_sim = df_s1["has_clinica"].eq(1)
dm_sim = df_s1["dm_clinica"].eq(1)
df_clean["perfil_dcnt"] = np.select(
    [has_sim & dm_sim, has_sim & ~dm_sim, ~has_sim & dm_sim],
    ["HAS e DM", "HAS isolada", "DM isolado"], default="Indeterminado")
df_clean["escolaridade"] = pd.cut(
    df_s1["VDD004A"], bins=[0, 2, 4, 7],
    labels=["Sem instrução / Fund. inc.", "Fund. comp. a Médio inc.", "Médio comp. ou Superior"])
df_clean["faixa_renda"] = faixa.astype("Int64")
df_clean["raca_cor"] = df_s1["C009"].map({1: "Branca", 2: "Preta", 3: "Amarela", 4: "Parda", 5: "Indígena"})
df_clean["exercicio_lazer_3m"] = df_s1["P034"].map({1: "Sim", 2: "Não"})

print("\n=== AUDITORIA DAS CONDIÇÕES DE EXCLUSÃO (ANTES DO FILTRO) ===")
for var in ["incapacidade_aivd", "faixa_renda", "exercicio_lazer_3m", "escolaridade", "raca_cor"]:
    print(f"  {var}: {df_clean[var].isna().sum():,} valores ausentes")

n_antes = len(df_clean)
df_clean = df_clean[
    df_clean["incapacidade_aivd"].notna() &
    df_clean["faixa_renda"].notna() &
    df_clean["exercicio_lazer_3m"].notna() &
    df_clean["escolaridade"].notna() &
    df_clean["raca_cor"].notna()
].copy()
df_clean["incapacidade_aivd"] = df_clean["incapacidade_aivd"].astype(int)
df_clean["faixa_renda"] = df_clean["faixa_renda"].astype(int)
print(f"   Excluídos finais adicionais (união):         {n_antes - len(df_clean):,}")
print(f"2. Amostra analítica final completa:            {len(df_clean):,}")

df_clean.to_csv(DADOS / "df_clean_pns2013.csv", index=True)

funil = pd.DataFrame([
    dict(etapa="Total de moradores", n=n_total),
    dict(etapa="Idosos (60+)", n=len(df_idosos)),
    dict(etapa="Idosos sorteados (V0025 = 1)", n=len(df_selecionados)),
    dict(etapa="Sorteados com peso válido (V00291 > 0)", n=len(df_sel_validos)),
    dict(etapa="Com ao menos um diagnóstico não gestacional", n=len(df_elegivel)),
    dict(etapa="Após exclusão de diagnóstico indeterminado", n=len(df_s1)),
    dict(etapa="Amostra analítica final", n=len(df_clean)),
])
funil.to_csv(OUT / "funil_pns2013.csv", index=False)

harmonizacao = pd.DataFrame([
    dict(variavel="V0025", origem_2013="V0025 (Seleção do morador)",
         regra="1 = selecionado (2019 usava V0025A)", o_que_mudou="Nome da variável"),
    dict(variavel="has_clinica", origem_2013="Q002",
         regra="1 = crônico; 2 (só na gravidez) = sem diagnóstico crônico; 3 = sem; ausente = indeterminado",
         o_que_mudou="Gestação embutida em Q002 (2019: Q00201 + Q00202)"),
    dict(variavel="dm_clinica", origem_2013="Q030",
         regra="1 = crônico; 2 (só na gravidez) = sem diagnóstico crônico; 3 = sem; ausente = indeterminado",
         o_que_mudou="Gestação embutida em Q030 (2019: Q03001 + Q03002)"),
    dict(variavel="faixa_renda", origem_2013="VDF003 (R$ contínuo)",
         regra="VDF003 / 678 (SM 2013) com cortes ≤¼; >¼–½; >½–1 (ref.); >1–2; >2–3; >3–5; >5 SM",
         o_que_mudou="VDF004 não existe em 2013; faixas reconstruídas"),
    dict(variavel="incapacidade_aivd", origem_2013="K022/K025/K028/K031/K034",
         regra="Idêntica à Revisão 3: qualquer item 1–3 = 1; K022/K025/K031/K034 = 4 e K028 em {4,5} = 0",
         o_que_mudou="Nenhuma"),
    dict(variavel="exercicio_lazer_3m", origem_2013="P034",
         regra="1 = Sim; 2 = Não", o_que_mudou="Nenhuma (texto 2013: 'não considere fisioterapia')"),
    dict(variavel="escolaridade", origem_2013="VDD004A",
         regra="pd.cut bins [0,2,4,7], mesmas 3 faixas", o_que_mudou="Nenhuma"),
    dict(variavel="raca_cor", origem_2013="C009",
         regra="1 Branca; 2 Preta; 3 Amarela; 4 Parda; 5 Indígena; 9 Ignorado = ausente",
         o_que_mudou="Nenhuma"),
    dict(variavel="peso/upa/estrato", origem_2013="V00291 / UPA_PNS / V0024",
         regra="Idênticos a 2019", o_que_mudou="Nenhuma"),
])
harmonizacao.to_csv(OUT / "dicionario_harmonizacao.csv", index=False)

print("\n=== DISTRIBUIÇÕES NA AMOSTRA ANALÍTICA (SEM PONDERAÇÃO) ===")
for col in ["incapacidade_aivd", "escolaridade", "raca_cor", "exercicio_lazer_3m", "perfil_dcnt", "faixa_renda"]:
    print(f"\n--- {col} ---\n{df_clean[col].value_counts(dropna=False).to_string()}")
print("\n=== PESOS ===\n", df_clean["peso"].describe())
print("\n=== GRUPOS DE COR OU RAÇA ===\n", df_clean["raca_cor"].value_counts().sort_index().to_string())
