"""Passo 0 — Congelar os coeficientes do modelo PNS 2019 (blocos clínico,
+ social e + exercício), ajustados só no treino, e verificar que eles
reproduzem as métricas publicadas no teste antes de qualquer validação.

Reproduz exatamente as células 4 e 6 do notebook 02 (mesma matriz de
desenho, mesma partição por UPA com SEED = 20261206, mesmo ajuste sem
penalização com pesos divididos pela média). Não altera nenhum arquivo
do projeto original: só lê dados_pns/df_clean_pns2019.csv e escreve
em validacao_externa/.

Saídas:
  validacao_externa/coeficientes_congelados.csv — intercepto + betas
  validacao_externa/verificacao_passo0.csv — métricas reproduzidas no teste
"""
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from packaging.version import Version
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import (roc_auc_score, average_precision_score,
                             confusion_matrix, brier_score_loss, roc_curve)

ROOT = Path(__file__).resolve().parents[2]  # ~/workspace/pns-2019
BASE = ROOT / "notebooks" / "dados_pns" / "df_clean_pns2019.csv"
OUT = ROOT / "validacao_externa"
OUT.mkdir(exist_ok=True)
SEED = 20261206

df = pd.read_csv(BASE, index_col=0)
print("Base PNS 2019:", df.shape)

# --- matriz de desenho: idêntica à célula 4 do notebook 02 ---
categorias = {
    "sexo": ("Feminino", ["Masculino"]),
    "perfil_dcnt": ("HAS isolada", ["DM isolado", "HAS e DM"]),
    "escolaridade": ("Sem instrução / Fund. inc.", ["Fund. comp. a Médio inc.", "Médio comp. ou Superior"]),
    "faixa_renda": (3, [1, 2, 4, 5, 6, 7]),
    "raca_cor": ("Branca", ["Preta", "Parda", "Amarela", "Indígena"]),
    "exercicio_lazer_3m": ("Não", ["Sim"]),
}
rendas = {1: "Até ¼ SM", 2: ">¼ a ½ SM", 3: ">½ a 1 SM", 4: ">1 a 2 SM",
          5: ">2 a 3 SM", 6: ">3 a 5 SM", 7: ">5 SM"}
colunas = {k: [] for k in categorias}
nome = {"idade_5anos": ("Idade", "A cada 5 anos", "Incremento de 5 anos")}
X = pd.DataFrame({"idade_5anos": (df.idade - 70.0) / 5.0}, index=df.index)
for var, (ref, outras) in categorias.items():
    assert set(df[var].unique()).issubset({ref, *outras}), (var, "categoria imprevista")
    for j, valor in enumerate(outras, start=1):
        c = f"{var}_{j}"
        X[c] = df[var].eq(valor).astype(int)
        colunas[var].append(c)
        r, v = (rendas[ref], rendas[valor]) if var == "faixa_renda" else (str(ref), str(valor))
        nome[c] = (var, v, r)

clin = ["idade_5anos"] + colunas["sexo"] + colunas["perfil_dcnt"]
soc = clin + colunas["escolaridade"] + colunas["faixa_renda"] + colunas["raca_cor"]
blocos = {"Clínico": clin, "+ Social": soc, "+ Exercício": soc + colunas["exercicio_lazer_3m"]}
y = df.incapacidade_aivd.to_numpy(dtype=int)
w = df.peso.to_numpy(dtype=float)
g = df.upa.to_numpy()

outer = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
tr, te = next(outer.split(X, y, g))
assert len(set(g[tr]) & set(g[te])) == 0
assert len(np.unique(np.r_[tr, te])) == len(df)


def ajustar(matriz, indices):
    assert np.linalg.matrix_rank(np.column_stack([np.ones(len(indices)), matriz[indices]])) == matriz.shape[1] + 1
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        warnings.filterwarnings("ignore", message="Setting penalty=None will ignore the C and l1_ratio parameters", category=UserWarning)
        sem_penalidade = ({"C": np.inf} if Version(sklearn.__version__) >= Version("1.8") else {"penalty": None})
        model = LogisticRegression(**sem_penalidade, solver="lbfgs", max_iter=3000, tol=1e-9)
        model.fit(matriz[indices], y[indices], sample_weight=w[indices] / w[indices].mean())
    assert np.all(np.isfinite(model.coef_)) and np.isfinite(model.intercept_[0])
    return model


# limiares OOF (mesma dobra interna do notebook 02) + ajuste final no treino
cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED + 1)
dobras = [(tr[it], tr[iv]) for it, iv in cv.split(X.iloc[tr], y[tr], g[tr])]

coef_rows, verif_rows = [], []
for b, cols in blocos.items():
    matriz = X[cols].to_numpy(dtype=float)
    oof = np.full(len(df), np.nan)
    for it, iv in dobras:
        oof[iv] = ajustar(matriz, it).predict_proba(matriz[iv])[:, 1]
    assert np.isfinite(oof[tr]).all() and np.isnan(oof[te]).all()
    f, t, thresholds = roc_curve(y[tr], oof[tr], sample_weight=w[tr], drop_intermediate=False)
    valid = np.isfinite(thresholds)
    corte = thresholds[valid][np.argmax((t - f)[valid])]
    model = ajustar(matriz, tr)
    p = model.predict_proba(matriz[te])[:, 1]
    pred = (p >= corte).astype(int)
    pond = confusion_matrix(y[te], pred, labels=[0, 1], sample_weight=w[te])
    vp, fn = pond[1, 1], pond[1, 0]
    vn, fp = pond[0, 0], pond[0, 1]
    verif_rows.append(dict(
        bloco=b, auc=roc_auc_score(y[te], p, sample_weight=w[te]),
        ap=average_precision_score(y[te], p, sample_weight=w[te]),
        brier=brier_score_loss(y[te], p, sample_weight=w[te]),
        limiar_oof=corte, sensibilidade=vp / (vp + fn), especificidade=vn / (vn + fp),
        media_predita=np.average(p, weights=w[te])))
    coef_rows.append(dict(bloco=b, termo="(intercepto)", variavel="(intercepto)",
                          contraste="—", referencia="—", beta=float(model.intercept_[0]),
                          OR=float(np.exp(model.intercept_[0]))))
    for c, coef in zip(cols, model.coef_[0]):
        var, contraste, ref = nome[c]
        coef_rows.append(dict(bloco=b, termo=c, variavel=var, contraste=contraste,
                              referencia=ref, beta=float(coef), OR=float(np.exp(coef))))
    print(f"{b}: intercepto={model.intercept_[0]:.6f} limiar={corte:.6f} "
          f"AUC={verif_rows[-1]['auc']:.4f}")

coef = pd.DataFrame(coef_rows)
verif = pd.DataFrame(verif_rows)
coef.to_csv(OUT / "coeficientes_congelados.csv", index=False)
verif.to_csv(OUT / "verificacao_passo0.csv", index=False)

# verificação contra os valores publicados em resultados/desempenho_teste.csv
pub = pd.read_csv(ROOT / "resultados" / "desempenho_teste.csv")
juncao = verif.merge(pub, on="bloco", suffixes=("_reproduzido", "_publicado"))
for col in ["auc", "ap", "brier", "limiar_oof", "sensibilidade", "especificidade", "media_predita"]:
    diff = (juncao[f"{col}_reproduzido"] - juncao[f"{col}_publicado"]).abs().max()
    print(f"diferença máxima em {col}: {diff:.2e}")
    assert diff < 1e-9, col
print("Passo 0 OK: coeficientes congelados reproduzem o teste publicado.")
print(coef[coef.bloco == "+ Exercício"].to_string(index=False))
