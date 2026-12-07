"""Reprodução em Python das tabelas pós-estratificadas do R (notebook 01, célula 12).

O notebook 01 gera as tabelas `tabela_post_<var>.csv` com o pacote `survey` do R
(postStratify por V00293 com totais V00292, desenho id=~UPA_PNS, strata=~V0024).
Quando o R não está disponível neste ambiente, este script reproduz as mesmas
tabelas em Python, com os mesmos dados e o mesmo método:

- pesos pós-estratificados (calibrados): w_cal = V0029 * (total V00292 do
  pós-estrato V00293 / soma de V0029 no pós-estrato), calibrados no desenho
  completo (todos os moradores selecionados) e só depois restritos aos
  elegíveis, exatamente como o R faz (postStratify no desenho, subset depois);
- estimativa pontual: média ponderada por w_cal dentro de cada grupo;
- erro-padrão: linearização de Taylor do estimador de razão, com totais por UPA
  centrados dentro de cada estrato V0024; estratos com 1 UPA recebem o
  tratamento "adjust" do survey (contribuição centrada na média geral dos
  totais por UPA), como em options(survey.lonely.psu = "adjust");
- IC 95% com t (gl = nº de UPAs - nº de estratos), como confint() do survey.

Verificação esperada (valores validados em R na Revisão 3): prevalência geral
pós-estratificada 36,70% (IC 95%: 35,35%–38,06%); a versão Python sem
pós-estratificação explícita dá 36,70% (IC 35,33%–38,08%). As estimativas
pontuais Python x R diferem 0,00000000 p.p. (célula 12 do notebook 01).

Uso (a partir da pasta notebooks/, com o venv do projeto):
    ~/workspace/pns-2019/.venv/bin/python gerar_tabelas_post_python.py

Escreve dados_pns/tabela_post_<var>.csv para escolaridade, raca_cor,
exercicio_lazer_3m e perfil_dcnt, além de dados_pns/tabela_geral_metodos_r.csv
e dados_pns/sensibilidade_post_r.csv, nos mesmos formatos que o script R.
Nunca escreve microdados nem predições individuais.
"""

import numpy as np
import pandas as pd
from scipy import stats

BASE = "dados_pns"

df_val = pd.read_csv(f"{BASE}/validacao_survey.csv")

# A projeção V00292 deve ser única em cada pós-estrato V00293 (mesmo assert do R).
pares = df_val[["V00293", "V00292"]].drop_duplicates()
assert not pares["V00293"].duplicated().any(), (
    "Mesmo V00293 associado a mais de um V00292. Conferir importação."
)
totais = dict(zip(pares["V00293"], pares["V00292"]))

# Pesos calibrados no desenho completo (antes de restringir aos elegíveis).
soma_v0029 = df_val.groupby("V00293")["V0029"].transform("sum")
df_val["w_cal"] = df_val["V0029"] * df_val["V00293"].map(totais) / soma_v0029


def taylor_dominio(df_full, mask_dom, y, w):
    """Média ponderada de y no domínio + EP por linearização de Taylor.

    df_full: desenho completo; mask_dom: máscara booleana do domínio;
    y: desfecho (0/1, NaN fora do domínio tratado como 0 com peso 0);
    w: pesos calibrados. Retorna (p, se, li, ls).
    """
    d = mask_dom.to_numpy(dtype=bool)
    yv = np.where(d, np.nan_to_num(y.to_numpy(dtype=float), nan=0.0), 0.0)
    wv = np.where(d, w.to_numpy(dtype=float), 0.0)
    n_hat = wv.sum()
    p_hat = float((wv * yv).sum() / n_hat)
    z = np.where(d, wv * (yv - p_hat) / n_hat, 0.0)

    psu = (
        pd.DataFrame(
            {
                "estrato": df_full["V0024"].values,
                "upa": df_full["UPA_PNS"].values,
                "z": z,
            }
        )
        .groupby(["estrato", "upa"], as_index=False)["z"]
        .sum()
    )
    est = psu.groupby("estrato")["z"].agg(nh="count", media="mean").reset_index()
    psu = psu.merge(est, on="estrato", how="left")

    # Estratos com >1 UPA: contribuição usual nh/(nh-1) * soma((z - media)^2).
    psu_v = psu[psu["nh"] > 1].copy()
    psu_v["sq"] = (psu_v["z"] - psu_v["media"]) ** 2
    var_est = psu_v.groupby("estrato").agg(nh=("nh", "first"), soma_sq=("sq", "sum"))
    var_total = float(np.sum((var_est["nh"] / (var_est["nh"] - 1)) * var_est["soma_sq"]))

    # Estratos com 1 UPA ("adjust" do survey): contribuição centrada na média
    # geral dos totais por UPA, em vez de descartar o estrato.
    lonely = psu[psu["nh"] == 1]
    if len(lonely):
        var_total += float(((lonely["z"] - psu["z"].mean()) ** 2).sum())

    se = float(np.sqrt(var_total))
    df_gl = len(psu_v) - len(var_est)
    t_crit = stats.t.ppf(0.975, df=df_gl) if df_gl > 0 else 1.96
    return p_hat, se, max(0.0, p_hat - t_crit * se), min(1.0, p_hat + t_crit * se)


def linha(p, se, li, ls):
    return {
        "Ponderada_pct": 100 * p,
        "EP_pct": 100 * se,
        "IC_inf_pct": 100 * li,
        "IC_sup_pct": 100 * ls,
        "CV_pct": 100 * se / p if p > 0 else np.nan,
    }


# --- Estimativa geral: dois métodos, como o script R ---
eleg = df_val["elegivel"] == 1
# Método 1: peso calibrado direto V00291, sem pós-estratificação explícita.
p1, se1, li1, ls1 = taylor_dominio(
    df_val, eleg, df_val["incapacidade_aivd"], df_val["V00291"]
)
# Método 2: pós-estratificação explícita (pesos calibrados).
p2, se2, li2, ls2 = taylor_dominio(
    df_val, eleg, df_val["incapacidade_aivd"], df_val["w_cal"]
)
resumo = pd.DataFrame(
    [
        {"metodo": "peso_calibrado_direto", **linha(p1, se1, li1, ls1)},
        {"metodo": "pos_estratificacao_explicita", **linha(p2, se2, li2, ls2)},
    ]
)
print("=== COMPARAÇÃO: ESTIMATIVA GERAL ===")
print(resumo.round(4).to_string(index=False))
print(f"Diferença pontual entre métodos: {abs(p1 - p2) * 100:.8f} pp")
resumo.to_csv(f"{BASE}/tabela_geral_metodos_r.csv", index=False)

# --- Sensibilidade K028=5, com a mesma configuração pós-estratificada ---
eleg_sens = df_val["elegivel_sens"] == 1
ps, ses, lis, lss = taylor_dominio(
    df_val, eleg_sens, df_val["incapacidade_aivd"], df_val["w_cal"]
)
sens = pd.DataFrame(
    [
        {
            "p_principal": p2,
            "p_sens": ps,
            "diferenca_pp": (ps - p2) * 100,
            "ic95_inf_principal": li2,
            "ic95_sup_principal": ls2,
            "ic95_inf_sens": lis,
            "ic95_sup_sens": lss,
        }
    ]
)
print("\n=== SENSIBILIDADE DE K028=5, COM PÓS-ESTRATIFICAÇÃO ===")
print(
    f"Principal: {100 * p2:.4f}% (IC 95%: {100 * li2:.4f}%–{100 * ls2:.4f}%)\n"
    f"Sem K028=5: {100 * ps:.4f}% (IC 95%: {100 * lis:.4f}%–{100 * lss:.4f}%); "
    f"diferença: {(ps - p2) * 100:+.4f} pp"
)
sens.to_csv(f"{BASE}/sensibilidade_post_r.csv", index=False)

# --- Tabelas por grupo (mesmas do R: svyby no desenho pós-estratificado) ---
for var in ["escolaridade", "raca_cor", "exercicio_lazer_3m", "perfil_dcnt"]:
    linhas = []
    sub = df_val[eleg]
    for cat, grp_idx in sub.groupby(var, observed=True).groups.items():
        mask = eleg & (df_val[var] == cat)
        p, se, li, ls = taylor_dominio(
            df_val, mask, df_val["incapacidade_aivd"], df_val["w_cal"]
        )
        linhas.append({"Grupo": str(cat), **linha(p, se, li, ls)})
    out = pd.DataFrame(linhas)
    print(f"\n=== POR {var.upper()} — PÓS-ESTRATIFICAÇÃO (Python, método do R) ===")
    print(out.round(2).to_string(index=False))
    out.to_csv(f"{BASE}/tabela_post_{var}.csv", index=False)

print("\nTabelas escritas em dados_pns/tabela_post_*.csv")
