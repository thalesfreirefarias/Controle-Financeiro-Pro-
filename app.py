
import streamlit as st

st.set_page_config(
    page_title="Controle Financeiro Pro",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Controle Financeiro Pro")
st.write("Dashboard de Finanças Pessoais")

# Entrada de dados
receitas = st.number_input(
    "Receitas", min_value=0, value=5000
)

despesas = st.number_input(
    "Despesas", min_value=0, value=3200
)

# Indicadores financeiros
saldo = receitas - despesas

if receitas > 0:
    taxa_economia = (saldo / receitas) * 100
else:
    taxa_economia = 0

# Dashboard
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
