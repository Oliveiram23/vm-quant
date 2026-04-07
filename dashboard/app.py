import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import httpx

st.set_page_config(page_title="GEX Dashboard", page_icon="📊", layout="wide")

API_URL = st.secrets.get("API_URL", "http://localhost:8000")


@st.cache_data(ttl=300)
def fetch_gex_data(symbol: str, price: float) -> dict:
    """Busca dados GEX da API."""
    try:
        response = httpx.get(
            f"{API_URL}/api/v1/gex/{symbol}",
            params={"underlying_price": price},
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Erro ao buscar dados: {e}")
        return None


st.title("📊 Gamma Exposure Dashboard")
st.markdown("Análise de fluxo de opções e níveis institucionais")

# Sidebar
with st.sidebar:
    st.header("Configurações")
    symbol = st.text_input("Símbolo", value="SPY").upper()
    price = st.number_input("Preço do Subjacente", value=520.50)
    refresh = st.button("🔄 Atualizar")

# Main content
if symbol:
    gex_data = fetch_gex_data(symbol, price)

    if gex_data:
        # Métricas
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("GEX Líquido", gex_data["net_gex_label"])
        with col2:
            st.metric("Regime", gex_data["gamma_regime"])
        with col3:
            st.metric("Gamma Flip", f"${gex_data['levels']['gamma_flip']}")
        with col4:
            st.metric("Strikes", gex_data["strikes_processed"])

        # Gráfico GEX
        st.subheader(" Perfil de Gamma Exposure")

        df = pd.DataFrame(gex_data["strikes"])

        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                x=df["strike"],
                y=df["net_gex"],
                marker_color=["green" if v >= 0 else "red" for v in df["net_gex"]],
                name="Net GEX",
            )
        )

        fig.add_vline(
            x=price, line_dash="dash", line_color="blue", annotation_text="Spot"
        )

        if gex_data["levels"]["gamma_flip"]:
            fig.add_vline(
                x=float(gex_data["levels"]["gamma_flip"]),
                line_dash="solid",
                line_color="orange",
                annotation_text="Gamma Flip",
            )

        fig.update_layout(
            height=500,
            xaxis_title="Strike",
            yaxis_title="Net GEX ($)",
            hovermode="x unified",
        )

        st.plotly_chart(fig, use_container_width=True)

        # Tabela de níveis-chave
        st.subheader("🎯 Níveis-Chave")
        levels = gex_data["levels"]
        st.json(levels)
    else:
        st.info("Digite um símbolo e preço para visualizar os dados")
