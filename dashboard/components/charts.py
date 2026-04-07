import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


def create_gex_chart(
    df: pd.DataFrame, spot_price: float, gamma_flip: float = None
) -> go.Figure:
    """Cria gráfico de barras de GEX."""
    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=df["strike"],
            y=df["net_gex"],
            marker_color=["green" if v >= 0 else "red" for v in df["net_gex"]],
            name="Net GEX",
            hovertemplate="<b>Strike: %{x}</b><br>GEX: $%{y:,.0f}<extra></extra>",
        )
    )

    fig.add_vline(x=spot_price, line_dash="dash", line_color="blue")
    if gamma_flip:
        fig.add_vline(x=gamma_flip, line_dash="solid", line_color="orange")

    fig.update_layout(
        height=500,
        xaxis_title="Strike Price",
        yaxis_title="Net Gamma Exposure ($)",
        hovermode="x unified",
    )

    return fig


def create_gex_heatmap(data: pd.DataFrame) -> go.Figure:
    """Cria heatmap de GEX por strike e expiração."""
    fig = px.density_heatmap(
        data, x="strike", y="expiration", z="net_gex", color_continuous_scale="RdBu"
    )
    return fig
