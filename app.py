
import streamlit as st
import pandas as pd
from datetime import date
from uuid import uuid4

st.set_page_config(
    page_title="Controle Financeiro Pro",
    page_icon="💰",
    layout="wide"
)

# Formatação monetária brasileira
def moeda(valor):
    return f"R$ {valor:,.2f}".replace(
        ",", "X"
    ).replace(".", ",").replace("X", ".")

# Armazenamento temporário
if "movimentacoes" not in st.session_state:
    st.session_state.movimentacoes = []

# Categorias por tipo
if "categorias" not in st.session_state:
    st.session_state.categorias = {
        "Receita": [
            "Salário", "Dividendos", "Renda extra",
            "Aluguel recebido", "Investimentos", "Outros"
        ],
        "Despesa": [
            "Alimentação", "Moradia", "Transporte",
            "Saúde", "Educação", "Lazer",
            "Assinaturas", "Compras", "Outros"
        ]
    }

st.title("💰 Controle Financeiro Pro 2.0")
st.caption("Planeje, acompanhe e personalize suas finanças.")

# Filtro de período
st.sidebar.header("Filtros")

meses = [
    "Todos", "Janeiro", "Fevereiro", "Março",
    "Abril", "Maio", "Junho", "Julho",
    "Agosto", "Setembro", "Outubro",
    "Novembro", "Dezembro"
]

anos = sorted(
    set(range(date.today().year - 5, date.today().year + 6))
    | {date.fromisoformat(m["Data"]).year
       for m in st.session_state.movimentacoes}
)

ano = st.sidebar.selectbox(
    "Ano", anos, index=anos.index(date.today().year)
)

mes = st.sidebar.selectbox(
    "Mês", meses, index=date.today().month
)

# Espaço reservado para indicadores no topo
resumo = st.container()

st.divider()

# Cadastro
st.subheader("➕ Nova movimentação")

col1, col2 = st.columns(2)

with col1:
    tipo = st.selectbox(
        "Tipo", ["Receita", "Despesa"]
    )

with col2:
    categoria = st.selectbox(
        "Categoria",
        st.session_state.categorias[tipo]
        + ["+ Criar categoria"],
        key=f"categoria_{tipo}"
    )

if categoria == "+ Criar categoria":
    nova_categoria = st.text_input(
        "Nome da categoria personalizada"
    )
else:
    nova_categoria = categoria

with st.form("cadastro", clear_on_submit=True):

    col3, col4 = st.columns(2)

    with col3:
        data = st.date_input(
            "Data da movimentação",
            value=date.today()
        )

    with col4:
        valor = st.number_input(
            "Valor (R$)",
            min_value=0.0,
            step=0.01,
            format="%.2f"
        )

    descricao = st.text_input("Descrição")

    cadastrar = st.form_submit_button(
        "Cadastrar movimentação",
        use_container_width=True
    )

    if cadastrar:
        nome = nova_categoria.strip()

        if valor <= 0:
            st.warning("Informe um valor maior que zero.")

        elif not nome:
            st.warning("Informe uma categoria.")

        else:
            if nome not in st.session_state.categorias[tipo]:
                st.session_state.categorias[tipo].append(nome)

            st.session_state.movimentacoes.append({
                "ID": str(uuid4()),
                "Data": data.isoformat(),
                "Tipo": tipo,
                "Categoria": nome,
                "Descrição": descricao,
                "Valor": float(valor)
            })

            st.success("Movimentação cadastrada com sucesso!")

# Base de dados
df = pd.DataFrame(
    st.session_state.movimentacoes,
    columns=[
        "ID", "Data", "Tipo",
        "Categoria", "Descrição", "Valor"
    ]
)

df["Data"] = pd.to_datetime(df["Data"])
df["Valor"] = pd.to_numeric(df["Valor"])

# Aplicação dos filtros
df_filtrado = df[df["Data"].dt.year == ano].copy()

if mes != "Todos":
    df_filtrado = df_filtrado[
        df_filtrado["Data"].dt.month == meses.index(mes)
    ]

# Cálculo dos indicadores
receitas = df_filtrado.loc[
    df_filtrado["Tipo"] == "Receita", "Valor"
].sum()

despesas = df_filtrado.loc[
    df_filtrado["Tipo"] == "Despesa", "Valor"
].sum()

saldo = receitas - despesas

taxa_economia = (
    (saldo / receitas) * 100
    if receitas > 0 else None
)

# Indicadores no topo
with resumo:

    st.subheader("📊 Resumo financeiro")
    st.caption(f"Período selecionado: {mes} / {ano}")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Receitas", moeda(receitas))
    col2.metric("Despesas", moeda(despesas))
    col3.metric("Saldo", moeda(saldo))

    col4.metric(
        "Taxa de economia",
        f"{taxa_economia:.1f}%".replace(".", ",")
        if taxa_economia is not None else "—"
    )

    if saldo > 0:
        st.success("Superávit: receitas maiores que despesas.")

    elif saldo == 0:
        st.info("Equilíbrio financeiro.")

    else:
        st.error("Déficit: despesas maiores que receitas.")

# Gráfico de despesas
st.divider()
st.subheader("📈 Despesas por categoria")

gastos = df_filtrado[
    df_filtrado["Tipo"] == "Despesa"
]

if not gastos.empty:

    gastos_categoria = gastos.groupby(
        "Categoria"
    )["Valor"].sum().sort_values(ascending=False)

    st.bar_chart(gastos_categoria)

else:
    st.info("Nenhuma despesa no período selecionado.")

# Histórico
st.divider()
st.subheader("📋 Histórico de movimentações")

if df_filtrado.empty:

    st.info("Nenhuma movimentação no período.")

else:

    historico = df_filtrado.sort_values(
        "Data", ascending=False
    ).copy()

    historico["Data"] = historico["Data"].dt.strftime(
        "%d/%m/%Y"
    )

    historico["Valor"] = historico["Valor"].apply(moeda)

    st.dataframe(
        historico.drop(columns=["ID"]),
        use_container_width=True,
        hide_index=True
    )

    # Exclusão de movimentações
    st.subheader("Excluir movimentação")

    opcoes = {
        linha["ID"]: (
            f'{linha["Data"]} | '
            f'{linha["Categoria"]} | '
            f'{linha["Descrição"]} | '
            f'{linha["Valor"]}'
        )
        for _, linha in historico.iterrows()
    }

    excluir = st.selectbox(
        "Selecione o lançamento",
        options=list(opcoes.keys()),
        format_func=lambda x: opcoes[x],
        index=None,
        placeholder="Selecione uma movimentação"
    )

    confirmar = st.checkbox("Confirmar exclusão")

    if st.button(
        "Excluir lançamento",
        disabled=excluir is None or not confirmar
    ):

        st.session_state.movimentacoes = [
            item for item in st.session_state.movimentacoes
            if item["ID"] != excluir
        ]

        st.rerun()

st.sidebar.warning(
    "Versão de desenvolvimento: "
    "os registros são armazenados temporariamente."
)
