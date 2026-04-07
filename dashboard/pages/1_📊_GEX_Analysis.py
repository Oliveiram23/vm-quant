import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import httpx

st.set_page_config(page_title="GEX Analysis", page_icon="📊", layout="wide")

API_URL = st.secrets.get("API_URL", "http://localhost:8000")

st.title("📊 Análise de Gamma Exposure")
st.markdown("Visualização detalhada do perfil de GEX por símbolo")

col1, col2 = st.columns(2)
with col1:
    symbol = st.text_input("Símbolo", value="SPY").upper()
with col2:
    price = st.number_input("Preço Atual", value=520.50, step=0.50)

if st.button("🔍 Analisar GEX"):
    with st.spinner("Calculando GEX..."):
        try:
            response = httpx.get(
                f"{API_URL}/api/v1/gex/{symbol}",
                params={"underlying_price": price},
                timeout=60.0,
            )
            response.raise_for_status()
            gex_data = response.json()

            st.success("GEX calculado com sucesso!")

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("GEX Líquido", gex_data["net_gex_label"])
            with col2:
                st.metric("Regime", gex_data["gamma_regime"])
            with col3:
                st.metric("Gamma Flip", f"${gex_data['levels']['gamma_flip']}")
            with col4:
                st.metric("Strikes", gex_data["strikes_processed"])

            st.subheader("📈 Perfil de GEX por Strike")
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
                    annotation_text="Flip",
                )

            fig.update_layout(height=600, xaxis_title="Strike", yaxis_title="GEX ($)")
            st.plotly_chart(fig, use_container_width=True)

        except Exception as e:
            st.error(f"Erro: {str(e)}")
