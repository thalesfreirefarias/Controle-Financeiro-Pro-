
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Controle Financeiro Pro",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Controle Financeiro Pro")
st.write("Dashboard de Finanças Pessoais")

# Armazenamento temporário
if "movimentacoes" not in st.session_state:
    st.session_state.movimentacoes = []

# Cadastro de movimentações
st.subheader("Nova movimentação")

with st.form("cadastro"):

    tipo = st.selectbox(
        "Tipo", ["Receita", "Despesa"]
    )

    categoria = st.selectbox(
        "Categoria",
        ["Salário", "Alimentação", "Moradia",
         "Transporte", "Saúde", "Lazer", "Outros"]
    )

    descricao = st.text_input("Descrição")

    valor = st.number_input(
        "Valor (R$)", min_value=0.0, step=10.0
    )

    cadastrar = st.form_submit_button("Cadastrar")

    if cadastrar:
        if valor > 0:
            st.session_state.movimentacoes.append({
                "Tipo": tipo,
                "Categoria": categoria,
                "Descrição": descricao,
                "Valor": valor
            })

            st.success("Movimentação cadastrada!")
        else:
            st.warning("Informe um valor maior que zero.")

# Base de dados
df = pd.DataFrame(
    st.session_state.movimentacoes,
    columns=["Tipo", "Categoria", "Descrição", "Valor"]
)

# Indicadores financeiros
receitas = df.loc[
    df["Tipo"] == "Receita", "Valor"
].sum()

despesas = df.loc[
    df["Tipo"] == "Despesa", "Valor"
].sum()

saldo = receitas - despesas

if receitas > 0:
    taxa_economia = (saldo / receitas) * 100
else:
    taxa_economia = 0

# Dashboard
st.divider()
st.subheader("Resumo financeiro")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Receitas", f"R$ {receitas:.2f}")
col2.metric("Despesas", f"R$ {despesas:.2f}")
col3.metric("Saldo", f"R$ {saldo:.2f}")
col4.metric("Taxa de economia", f"{taxa_economia:.1f}%")

# Diagnóstico financeiro
if saldo > 0:
    st.success("Superávit")
elif saldo == 0:
    st.info("Equilíbrio")
else:
    st.error("Déficit")

# Histórico de movimentações
st.divider()
st.subheader("Histórico de movimentações")

if df.empty:
    st.info("Nenhuma movimentação cadastrada.")
else:
    st.dataframe(df, use_container_width=True)
