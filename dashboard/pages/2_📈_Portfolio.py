import streamlit as st
import pandas as pd

st.set_page_config(page_title="Portfolio GEX", page_icon="📈", layout="wide")
st.title("📈 GEX do Portfólio")
st.markdown("Exposição total de gamma das suas posições")

positions = {
    "SPY": {"quantity": 100, "price": 520.50},
    "QQQ": {"quantity": 50, "price": 430.20},
    "AAPL": {"quantity": 200, "price": 175.30},
}

st.subheader("Posições Atuais")
df = pd.DataFrame(
    [
        {"Símbolo": k, "Quantidade": v["quantity"], "Preço": v["price"]}
        for k, v in positions.items()
    ]
)
st.dataframe(df, use_container_width=True)

st.info("💡 Integração com corretora em desenvolvimento...")
