"""Gera a figura da EDA (notebook 01, célula 14) a partir das tabelas
pós-estratificadas.

As tabelas `dados_pns/tabela_post_<var>.csv` são as do R (survey) quando
disponíveis; na falta do R, são as geradas por `gerar_tabelas_post_python.py`,
que reproduz o mesmo método (ver o docstring daquele script). As tabelas-base
(Grupo, n, Bruta_pct) vêm de `dados_pns/df_clean_pns2019.csv`, como na
célula 10 do notebook 01.

Uso (a partir da pasta notebooks/, com o venv do projeto):
    ~/workspace/pns-2019/.venv/bin/python gerar_figura_eda.py

Escreve:
- dados_pns/tabela_final_<var>.csv
- ../resultados/grafico_prevalencias_aivd_pos_estratificacao.png (300 dpi)
"""

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = "dados_pns"
OUT = "../resultados"

df_clean = pd.read_csv(f"{BASE}/df_clean_pns2019.csv")


def tabela_base(col_grupo):
    linhas = []
    for cat, grp in df_clean.groupby(col_grupo, observed=True):
        linhas.append(
            {
                "Grupo": str(cat),
                "n": len(grp),
                "Bruta_pct": round(grp["incapacidade_aivd"].mean() * 100, 2),
            }
        )
    return pd.DataFrame(linhas)


def tabela_final(nome, base_python):
    r = pd.read_csv(f"{BASE}/tabela_post_{nome}.csv")
    info = base_python[["Grupo", "n", "Bruta_pct"]].copy()
    t = info.merge(r, how="inner", on="Grupo", validate="one_to_one")
    if len(t) != len(info):
        raise RuntimeError(f"Grupos inconsistentes ao combinar tabelas para {nome}.")
    t["Atenção_precisão"] = np.where(
        (t["CV_pct"] > 15) | (t["n"] < 100),
        "Interpretar com cautela: CV>15% ou n<100",
        "Verificar IC e desenho",
    )
    print(f"\n=== TABELA FINAL: {nome.upper()} ===")
    print(t.round(2).to_string(index=False))
    t.to_csv(f"{BASE}/tabela_final_{nome}.csv", index=False)
    return t


tab_esc = tabela_base("escolaridade")
tab_raca = tabela_base("raca_cor")
tab_ex = tabela_base("exercicio_lazer_3m")
tab_dcnt = tabela_base("perfil_dcnt")

tab_esc_final = tabela_final("escolaridade", tab_esc)
tab_raca_final = tabela_final("raca_cor", tab_raca)
tab_ex_final = tabela_final("exercicio_lazer_3m", tab_ex)
tab_dcnt_final = tabela_final("perfil_dcnt", tab_dcnt)

fig, axes = plt.subplots(1, 3, figsize=(19, 6), sharey=True)
paineis = [
    (axes[0], tab_esc_final, "Dificuldade em ≥1 AIVD — Escolaridade",
     ["#2b5c8f", "#4a89dc", "#8cc152"]),
    (axes[1], tab_raca_final, "Dificuldade em ≥1 AIVD — Cor ou raça",
     ["#6c7a89", "#3498db", "#9b59b6", "#e67e22", "#c0392b"]),
    (axes[2], tab_ex_final, "Dificuldade em ≥1 AIVD — Exercício no lazer (3 meses)",
     ["#e9573f", "#3bafda"]),
]
for ax, tab, titulo, cores in paineis:
    cats = tab["Grupo"].tolist()
    vals = tab["Ponderada_pct"].to_numpy()
    inf = vals - tab["IC_inf_pct"].to_numpy()
    sup = tab["IC_sup_pct"].to_numpy() - vals
    bars = ax.bar(cats, vals, color=cores[: len(cats)], yerr=[inf, sup],
                  capsize=5, alpha=0.92)
    ax.set_title(titulo, fontsize=10)
    ax.tick_params(axis="x", rotation=25, labelsize=9)
    ax.grid(axis="y", linestyle="--", alpha=.25)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar, v, erro_sup in zip(bars, vals, sup):
        ax.text(bar.get_x() + bar.get_width() / 2, v + erro_sup + 1.2,
                f"{v:.1f}%", ha="center", va="bottom", fontsize=9)
axes[0].set_ylabel("Prevalência ponderada (%)", fontsize=11)
maior_ic = max(tab["IC_sup_pct"].max() for _, tab, _, _ in paineis)
axes[0].set_ylim(0, max(63, maior_ic + 9))
fig.suptitle("PNS 2019 | Intervalos de confiança de 95% com pós-estratificação",
             fontsize=12)
fig.tight_layout()
os.makedirs(OUT, exist_ok=True)
out_path = f"{OUT}/grafico_prevalencias_aivd_pos_estratificacao.png"
fig.savefig(out_path, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"\nFigura salva em {out_path}")

print("\nObservação: estatísticas por raça/cor não implicam mecanismos "
      "biológicos ou causalidade.")
print("Categorias com n baixo e/ou CV elevado exigem análise de precisão "
      "antes de conclusões.")
