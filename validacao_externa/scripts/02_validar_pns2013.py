"""Passos 2–7 — Validação externa do modelo PNS 2019 na PNS 2013.

Aplica os coeficientes congelados (passo 0) SEM retreinar. Métodos
idênticos aos do projeto original:
- AUC ponderada com IC por bootstrap pareado por UPA (500 réplicas,
  mesmo método da etapa 3.1; as faixas são exploratórias).
- Calibração: calibração na média, intercepto e inclinação de calibração
  (mesma função da etapa 3.2, BFGS ponderado), curva por faixas fixas
  de 10 p.p.
- Sensibilidade/especificidade/VPP/VPN nos limiares OOF congelados.
- Auditoria por subgrupos com a mesma regra de supressão da etapa 3.3
  (n < 100, casos ou não casos < 20, ou n efetivo de Kish < 20).
- Recalibração (só intercepto; intercepto + inclinação) apenas como
  resultado separado, nunca silenciosa.

Saídas em validacao_externa/resultados/ (só agregados).
"""
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import brentq, minimize
from scipy.special import expit, logit
from sklearn.metrics import (roc_auc_score, average_precision_score,
                             confusion_matrix, brier_score_loss, roc_curve)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "validacao_externa" / "resultados"
OUT.mkdir(exist_ok=True)
SEED = 20261206
DPI = 300

df = pd.read_csv(ROOT / "validacao_externa" / "dados_pns2013" / "df_clean_pns2013.csv", index_col=0)
print("Base PNS 2013:", df.shape, "| UPAs:", df.upa.nunique())

# --- matriz de desenho: idêntica à célula 4 do notebook 02 ---
categorias = {
    "sexo": ("Feminino", ["Masculino"]),
    "perfil_dcnt": ("HAS isolada", ["DM isolado", "HAS e DM"]),
    "escolaridade": ("Sem instrução / Fund. inc.", ["Fund. comp. a Médio inc.", "Médio comp. ou Superior"]),
    "faixa_renda": (3, [1, 2, 4, 5, 6, 7]),
    "raca_cor": ("Branca", ["Preta", "Parda", "Amarela", "Indígena"]),
    "exercicio_lazer_3m": ("Não", ["Sim"]),
}
colunas = {k: [] for k in categorias}
X = pd.DataFrame({"idade_5anos": (df.idade - 70.0) / 5.0}, index=df.index)
for var, (ref, outras) in categorias.items():
    assert set(df[var].unique()).issubset({ref, *outras}), (var, "categoria imprevista")
    for j, valor in enumerate(outras, start=1):
        c = f"{var}_{j}"
        X[c] = df[var].eq(valor).astype(int)
        colunas[var].append(c)

clin = ["idade_5anos"] + colunas["sexo"] + colunas["perfil_dcnt"]
soc = clin + colunas["escolaridade"] + colunas["faixa_renda"] + colunas["raca_cor"]
blocos = {"Clínico": clin, "+ Social": soc, "+ Exercício": soc + colunas["exercicio_lazer_3m"]}

y = df.incapacidade_aivd.to_numpy(dtype=int)
w = df.peso.to_numpy(dtype=float)
g = df.upa.to_numpy()
_, cid = np.unique(g, return_inverse=True)
G = cid.max() + 1

coef = pd.read_csv(ROOT / "validacao_externa" / "coeficientes_congelados.csv")
verif = pd.read_csv(ROOT / "validacao_externa" / "verificacao_passo0.csv")
limiares = dict(zip(verif.bloco, verif.limiar_oof))

# --- aplicar o modelo congelado ---
probs = {}
for b, cols in blocos.items():
    sub = coef[coef.bloco.eq(b)].set_index("termo")
    eta = np.full(len(df), float(sub.loc["(intercepto)", "beta"]))
    for c in cols:
        eta = eta + float(sub.loc[c, "beta"]) * X[c].to_numpy(dtype=float)
    probs[b] = expit(eta)
    assert np.isfinite(probs[b]).all()

# --- bootstrap por UPA (500 réplicas válidas; mesmas UPAs para os 3 blocos) ---
rng = np.random.default_rng(SEED + 2)
reps = []
while len(reps) < 500:
    mult = np.bincount(rng.integers(0, G, size=G), minlength=G)
    wb = w * mult[cid]
    if wb[y == 0].sum() == 0 or wb[y == 1].sum() == 0:
        continue
    reps.append(mult)
reps = np.asarray(reps)
assert reps.shape == (500, G)


def boot_ci(valores):
    return float(np.quantile(valores, 0.025)), float(np.quantile(valores, 0.975))


# --- descrição da população ---
prev_obs = float(np.average(y, weights=w))
prev_boot = np.array([np.average(y, weights=w * reps[i][cid]) for i in range(500)])
prev_inf, prev_sup = boot_ci(prev_boot)
descricao = pd.DataFrame([dict(
    n=len(df), upas=G, casos=int(y.sum()), prevalencia_bruta=float(y.mean()),
    prevalencia_ponderada=prev_obs, prevalencia_ic_inf=prev_inf, prevalencia_ic_sup=prev_sup)])
descricao.to_csv(OUT / "descricao_populacao.csv", index=False)
print(f"Prevalência ponderada PNS 2013: {prev_obs:.4f} (IC exploratório {prev_inf:.4f}–{prev_sup:.4f})")


def calibracao(p, yy, ww):
    l = logit(np.clip(p, 1e-8, 1 - 1e-8))
    alpha = brentq(lambda a: np.average(expit(l + a) - yy, weights=ww), -30, 30)
    H = np.column_stack((np.ones(len(yy)), l))
    wn = ww / ww.sum()

    def perda(v):
        eta = H @ v
        return np.sum(wn * (np.logaddexp(0, eta) - yy * eta)), H.T @ (wn * (expit(eta) - yy))
    fit = minimize(perda, [0., 1.], jac=True, method="BFGS", options={"gtol": 1e-8})
    assert np.linalg.norm(fit.jac) < 1e-6
    return float(alpha), float(fit.x[1])


prev_treino_2019 = 0.3655971110893594  # prevalência ponderada do treino PNS 2019
linhas, bins_rows, conf_rows, curvas = [], [], [], {}
for b, cols in blocos.items():
    p = probs[b]
    cut = limiares[b]
    auc_boot = np.array([roc_auc_score(y, p, sample_weight=w * reps[i][cid]) for i in range(500)])
    auc_inf, auc_sup = boot_ci(auc_boot)
    ip, slope = calibracao(p, y, w)
    pred = (p >= cut).astype(int)
    c = confusion_matrix(y, pred, labels=[0, 1], sample_weight=w)
    c_raw = confusion_matrix(y, pred, labels=[0, 1])
    vp, fn = c[1, 1], c[1, 0]
    vn, fp = c[0, 0], c[0, 1]
    linhas.append(dict(
        bloco=b, n=len(df), upas=G,
        auc=roc_auc_score(y, p, sample_weight=w), auc_inf=auc_inf, auc_sup=auc_sup,
        ap=average_precision_score(y, p, sample_weight=w),
        brier=brier_score_loss(y, p, sample_weight=w),
        brier_nulo=brier_score_loss(y, np.full(len(y), prev_treino_2019), sample_weight=w),
        prevalencia_observada=prev_obs,
        media_predita=float(np.average(p, weights=w)),
        calibracao_na_media=float(np.average(p, weights=w) - prev_obs),
        cal_intercepto=ip, cal_inclinacao=slope,
        limiar_congelado=cut,
        sensibilidade=vp / (vp + fn), especificidade=vn / (vn + fp),
        vpp=vp / (vp + fp), vpn=vn / (vn + fn)))
    for i, j in np.ndindex(2, 2):
        conf_rows.append(dict(bloco=b, real=i, previsto=j, n=int(c_raw[i, j]),
                              soma_de_pesos=float(c[i, j]),
                              proporcao_ponderada_na_classe_real=float(c[i, j] / c[i, :].sum())))
    faixas = np.minimum((10 * p).astype(int), 9)
    for k in range(10):
        ix = faixas == k
        if not np.any(ix):
            continue
        bins_rows.append(dict(bloco=b, bin_inicio=k / 10, bin_fim=(k + 1) / 10, n=int(ix.sum()),
                              peso_fracao=float(w[ix].sum() / w.sum()),
                              predito=float(np.average(p[ix], weights=w[ix])),
                              observado=float(np.average(y[ix], weights=w[ix]))))
    curvas[b] = roc_curve(y, p, sample_weight=w)[:2]
    print(f"{b}: AUC={linhas[-1]['auc']:.4f} ({auc_inf:.4f}–{auc_sup:.4f}) "
          f"cal_intercepto={ip:.3f} cal_inclinacao={slope:.3f} "
          f"sens={linhas[-1]['sensibilidade']:.3f} esp={linhas[-1]['especificidade']:.3f}")

desempenho = pd.DataFrame(linhas)
desempenho.to_csv(OUT / "desempenho_validacao.csv", index=False)
pd.DataFrame(bins_rows).to_csv(OUT / "calibracao_faixas.csv", index=False)
pd.DataFrame(conf_rows).to_csv(OUT / "matrizes_confusao.csv", index=False)

# --- recalibração (resultados separados; o modelo original continua sendo o principal) ---
recal_rows = []
p_full = probs["+ Exercício"]
l_full = logit(np.clip(p_full, 1e-8, 1 - 1e-8))
ip_full, slope_full = calibracao(p_full, y, w)
for nome_rec, p_rec in [
        ("Só intercepto", expit(l_full + ip_full)),
        ("Intercepto + inclinação", expit(ip_full + slope_full * l_full))]:
    recal_rows.append(dict(
        recalibracao=nome_rec, auc=roc_auc_score(y, p_rec, sample_weight=w),
        brier=brier_score_loss(y, p_rec, sample_weight=w),
        media_predita=float(np.average(p_rec, weights=w)),
        calibracao_na_media=float(np.average(p_rec, weights=w) - prev_obs)))
pd.DataFrame(recal_rows).to_csv(OUT / "recalibracao.csv", index=False)
print(pd.DataFrame(recal_rows).round(4).to_string(index=False))

# --- auditoria por subgrupos (mesmo código da etapa 3.3) ---
prob = probs["+ Exercício"]
cut_full = limiares["+ Exercício"]
classif = (prob >= cut_full).astype(int)
yt, wt = y, w
medidas = {
    "Sexo": (df.sexo.to_numpy(), ["Feminino", "Masculino"]),
    "Faixa etária": (pd.cut(df.idade, [59, 69, 79, np.inf], labels=["60–69", "70–79", "80 ou mais"]).to_numpy(),
                    ["60–69", "70–79", "80 ou mais"]),
    "Cor ou raça": (df.raca_cor.to_numpy(), ["Branca", "Preta", "Parda", "Amarela", "Indígena"]),
    "Escolaridade": (df.escolaridade.to_numpy(),
                     ["Sem instrução / Fund. inc.", "Fund. comp. a Médio inc.", "Médio comp. ou Superior"]),
}
rng3 = np.random.default_rng(SEED + 3)
reps3 = np.array([np.bincount(rng3.integers(0, G, G), minlength=G) for _ in range(500)])


def kish(z):
    return z.sum() ** 2 / (z @ z) if len(z) else 0.


def acc(v, z):
    return np.average(v, weights=z)


def metric(asel, weights):
    v = yt[asel]; p = prob[asel]; c = classif[asel]
    ok = v == 1; neg = ~ok
    if not weights[ok].sum() or not weights[neg].sum():
        return [np.nan] * 7
    prev = acc(v, weights); media = acc(p, weights)
    return [acc(c[ok], weights[ok]), acc(1 - c[neg], weights[neg]),
            roc_auc_score(v, p, sample_weight=weights), brier_score_loss(v, p, sample_weight=weights),
            prev, media, media - prev]


cols = ["sensibilidade", "especificidade", "auc", "brier", "prevalencia", "media_prevista", "desvio_medio"]
linhas_aud, todos_boot = [], {}
for dim, (vals, cats) in medidas.items():
    assert set(vals) == set(cats)
    for grupo in cats:
        ix = np.flatnonzero(vals == grupo)
        ww = wt[ix]; yy = yt[ix]
        p_casos = int(yy.sum()); ng = len(ix) - p_casos
        eg, ep = kish(ww[yy == 0]), kish(ww[yy == 1])
        motivos = []
        if len(ix) < 100:
            motivos.append("n < 100")
        if min(p_casos, ng) < 20:
            motivos.append("casos ou não casos < 20")
        if min(eg, ep) < 20:
            motivos.append("n efetivo de uma classe < 20")
        ans = dict(dimensao=dim, grupo=grupo, n=len(ix), casos=p_casos, nao_casos=ng,
                   upas=len(np.unique(cid[ix])), n_efetivo_casos=ep, n_efetivo_nao_casos=eg,
                   status="Não divulgar estimativa" if motivos else "Exploratório",
                   motivo="; ".join(motivos))
        pontual = metric(ix, ww) if not motivos else [np.nan] * len(cols)
        ans.update(dict(zip(cols, pontual)))
        if not motivos:
            bt = np.array([metric(ix, ww * h[cid[ix]]) for h in reps3])
            todos_boot[(dim, grupo)] = bt
            assert np.isfinite(bt).mean() > .98
        else:
            bt = np.full((500, len(cols)), np.nan)
        for j, k in enumerate(cols):
            ans[k + "_inf"], ans[k + "_sup"] = (np.nan, np.nan) if motivos else np.nanquantile(bt[:, j], [.025, .975])
        linhas_aud.append(ans)
S = pd.DataFrame(linhas_aud)
assert S.groupby("dimensao").n.sum().eq(len(df)).all()
contr = [("Sexo", "Feminino", "Masculino"), ("Faixa etária", "80 ou mais", "60–69"),
         ("Cor ou raça", "Preta", "Branca"), ("Cor ou raça", "Parda", "Branca"),
         ("Escolaridade", "Médio comp. ou Superior", "Sem instrução / Fund. inc.")]
bl = []
for dim, a, b in contr:
    if (dim, a) not in todos_boot or (dim, b) not in todos_boot:
        continue
    s = S.set_index(["dimensao", "grupo"])
    for k in ["sensibilidade", "especificidade", "auc", "desvio_medio"]:
        j = cols.index(k)
        d = todos_boot[(dim, a)][:, j] - todos_boot[(dim, b)][:, j]
        li, ls = np.nanquantile(d, [.025, .975])
        bl.append(dict(dimensao=dim, contraste=f"{a} − {b}", metrica=k,
                       diferenca=s.loc[(dim, a), k] - s.loc[(dim, b), k], inferior=li, superior=ls))
D = pd.DataFrame(bl)
S.to_csv(OUT / "auditoria_subgrupos.csv", index=False)
D.to_csv(OUT / "contrastes_exploratorios.csv", index=False)
print(S[["dimensao", "grupo", "n", "casos", "sensibilidade", "especificidade", "auc", "desvio_medio", "status"]].round(3).to_string(index=False))
print(D.round(3).to_string(index=False))

# --- figuras (300 dpi) ---
cores = {"Clínico": "#7A9BB8", "+ Social": "#4E7CA6", "+ Exercício": "#2B5685"}

fig, ax = plt.subplots(figsize=(7, 6), layout="constrained")
for b in blocos:
    fpr, tpr = curvas[b]
    ax.plot(fpr, tpr, color=cores[b], lw=2,
            label=f"{b} — AUC {desempenho.set_index('bloco').loc[b, 'auc']:.3f}")
ax.plot([0, 1], [0, 1], "--", color="#888888", lw=1.2)
ax.set_xlabel("1 − especificidade (ponderada)")
ax.set_ylabel("Sensibilidade (ponderada)")
ax.set_title("Curva ROC ponderada — validação externa PNS 2013")
ax.legend(loc="lower right")
fig.savefig(OUT / "roc_validacao.png", dpi=DPI)
plt.close(fig)

bins_df = pd.DataFrame(bins_rows)
fig, ax = plt.subplots(figsize=(7, 6), layout="constrained")
for b in ["+ Exercício"]:
    sub = bins_df[bins_df.bloco.eq(b)]
    ax.plot(sub.predito, sub.observado, "o-", color=cores[b], lw=2, ms=7, label=b)
ax.plot([0, 1], [0, 1], "--", color="#888888", lw=1.2, label="Calibração perfeita")
ax.set_xlabel("Probabilidade média prevista")
ax.set_ylabel("Frequência observada (ponderada)")
ax.set_title("Calibração — validação externa PNS 2013 (bloco completo)")
ax.set_xlim(0, 1); ax.set_ylim(0, 1)
ax.legend(loc="upper left")
fig.savefig(OUT / "calibracao_validacao.png", dpi=DPI)
plt.close(fig)

fig, axes = plt.subplots(1, 4, figsize=(17, 4.8), sharex=True, layout="constrained")
for ax, (dim, (_, cats)) in zip(axes, medidas.items()):
    zz = S[S.dimensao.eq(dim)].set_index("grupo").loc[cats]
    for i, (grupo, r) in enumerate(zz.iterrows()):
        if not np.isfinite(r.sensibilidade):
            ax.text(0.5, i + 0.18, f"{grupo}: não divulgado", ha="center", va="center", fontsize=9)
            continue
        ax.errorbar(r.sensibilidade, i, xerr=[[r.sensibilidade - r.sensibilidade_inf],
                                               [r.sensibilidade_sup - r.sensibilidade]],
                    fmt="o", color="#2B5685", capsize=3, label="Sensibilidade" if i == 0 else "")
        ax.errorbar(r.especificidade, i + 0.35, xerr=[[r.especificidade - r.especificidade_inf],
                                                      [r.especificidade_sup - r.especificidade]],
                    fmt="s", color="#7A9BB8", capsize=3, label="Especificidade" if i == 0 else "")
    ax.set_yticks([i + 0.18 for i in range(len(cats))])
    ax.set_yticklabels(cats, fontsize=9)
    ax.set_title(dim)
    ax.set_xlim(0, 1)
    ax.set_xlabel("Proporção ponderada")
    ax.invert_yaxis()
axes[0].legend(loc="lower right", fontsize=9)
fig.suptitle("Auditoria por subgrupos — validação externa PNS 2013 (limiar 0,318)")
fig.savefig(OUT / "erros_por_subgrupo_validacao.png", dpi=DPI)
plt.close(fig)
print("Figuras salvas em", OUT)
