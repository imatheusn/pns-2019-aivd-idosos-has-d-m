"""Triagem de dificuldade em AIVDs — PNS 2019.

Calculadora com o modelo de referência do projeto: regressão logística
ponderada, bloco completo (clínico + social + exercício), ajustado no
treino da PNS 2019 (n = 10.602). Coeficientes congelados em
validacao_externa/coeficientes_congelados.csv.

Como rodar:
    streamlit run app/app.py

Estudo exploratório e transversal. O resultado não é diagnóstico de
dependência, não prevê declínio futuro e não sustenta inferência causal
nem recomendação clínica. Na validação externa na PNS 2013 (n = 5.940),
o modelo manteve a discriminação (AUC 0,758) mas superestimou o risco
em 6,1 p.p. em média.
"""

import math

import streamlit as st

# Bloco completo — coeficientes congelados (intercepto + 17 betas).
INTERCEPTO = 0.07841398456759782
B_IDADE_5ANOS = 0.5071619298794554  # (idade - 70) / 5
B_SEXO_MASCULINO = -0.6032595712658162
B_DM_ISOLADO = 0.09849017842558618
B_HAS_E_DM = 0.36958050665790204
B_ESC_FUND_MEDIO = -0.4214165367847808
B_ESC_MEDIO_SUP = -0.59871116328887
B_RENDA = {
    "Até ¼ SM": 0.2877869632391725,
    "De ¼ a ½ SM": 0.260299306917405,
    "De ½ a 1 SM": 0.0,  # referência
    "De 1 a 2 SM": -0.2556677300435572,
    "De 2 a 3 SM": -0.5984325802200878,
    "De 3 a 5 SM": -0.7635480501953678,
    "Mais de 5 SM": -0.841437697112362,
}
B_RACA = {
    "Branca": 0.0,  # referência
    "Preta": 0.01897213561159425,
    "Parda": -0.12001657675830645,
    "Amarela": -0.19961146297762522,
    "Indígena": -0.10983887485187309,
}
B_EXERCICIO_SIM = -0.7925666986185946

LIMIAR = 0.318  # limiar OOF do treino (Youden ponderado)


def probabilidade(idade, sexo, perfil, escolaridade, renda, raca, exercicio):
    """Probabilidade prevista de dificuldade em pelo menos 1 AIVD."""
    logit = INTERCEPTO + B_IDADE_5ANOS * (idade - 70.0) / 5.0
    termos = [
        ("Idade", B_IDADE_5ANOS * (idade - 70.0) / 5.0),
        ("Sexo", B_SEXO_MASCULINO if sexo == "Masculino" else 0.0),
        ("Perfil HAS/DM", B_DM_ISOLADO if perfil == "DM isolado"
         else B_HAS_E_DM if perfil == "HAS e DM" else 0.0),
        ("Escolaridade", B_ESC_FUND_MEDIO if escolaridade == "Fund. comp. a Médio inc."
         else B_ESC_MEDIO_SUP if escolaridade == "Médio comp. ou Superior" else 0.0),
        ("Renda", B_RENDA[renda]),
        ("Cor ou raça", B_RACA[raca]),
        ("Exercício no lazer", B_EXERCICIO_SIM if exercicio == "Sim" else 0.0),
    ]
    logit += sum(valor for _, valor in termos[1:])
    return 1.0 / (1.0 + math.exp(-logit)), termos


st.set_page_config(page_title="Triagem AIVD — PNS 2019")
st.title("Triagem de dificuldade em AIVDs")
st.write(
    "Probabilidade de dificuldade atual em pelo menos uma Atividade "
    "Instrumental da Vida Diária (AIVD) em pessoas de 60 anos ou mais "
    "com hipertensão e/ou diabetes, pelo modelo do projeto PNS 2019."
)

idade = st.slider("Idade (anos)", 60, 110, 70)
sexo = st.radio("Sexo", ["Feminino", "Masculino"], horizontal=True)
perfil = st.radio(
    "Hipertensão e diabetes (autorreferidos)",
    ["HAS isolada", "DM isolado", "HAS e DM"],
    horizontal=True,
)
escolaridade = st.selectbox(
    "Escolaridade",
    ["Sem instrução / Fund. inc.", "Fund. comp. a Médio inc.",
     "Médio comp. ou Superior"],
)
renda = st.selectbox("Renda domiciliar per capita", list(B_RENDA))
raca = st.selectbox("Cor ou raça", list(B_RACA))
exercicio = st.radio(
    "Fez exercício físico no lazer nos últimos 3 meses?",
    ["Não", "Sim"],
    horizontal=True,
)

if st.button("Calcular probabilidade"):
    p, termos = probabilidade(
        idade, sexo, perfil, escolaridade, renda, raca, exercicio
    )
    st.metric("Probabilidade prevista", f"{100 * p:.1f}%")
    if p >= LIMIAR:
        st.warning(
            f"Acima do limiar de triagem ({LIMIAR:.3f}): priorizar "
            "avaliação funcional e acompanhamento."
        )
    else:
        st.success(
            f"Abaixo do limiar de triagem ({LIMIAR:.3f}): sem sinal de "
            "priorização por este modelo."
        )
    st.subheader("O que pesou no resultado")
    for nome, valor in sorted(termos, key=lambda t: -abs(t[1])):
        if valor:
            st.write(f"- {nome}: {valor:+.2f} no logit")

st.divider()
st.caption(
    "Modelo: regressão logística ponderada, bloco completo, AUC 0,762 no "
    "teste da PNS 2019 e 0,758 na validação externa (PNS 2013). Estudo "
    "exploratório e transversal: não é diagnóstico nem previsão de "
    "declínio futuro. Repositório: "
    "github.com/imatheusn/pns-2019-aivd-idosos-has-d-m"
)
