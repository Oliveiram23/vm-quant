from decimal import Decimal
from src.gex.calculator import (
    calculate_black_scholes_greeks,
    aggregate_gex_by_strike,
    compute_key_levels,
)
from src.gex.models import OptionType, OptionQuote, GreeksData
from datetime import date, timedelta


def test_black_scholes_call_greeks():
    """Testa cálculo de Greeks para call."""
    greeks = calculate_black_scholes_greeks(
        S=100.0, K=100.0, T=30 / 365, r=0.05, sigma=0.2, option_type=OptionType.CALL
    )

    assert 0 < greeks.delta < 1
    assert greeks.gamma > 0
    assert greeks.theta < 0
    assert greeks.vega > 0


def test_black_scholes_put_greeks():
    """Testa cálculo de Greeks para put."""
    greeks = calculate_black_scholes_greeks(
        S=100.0, K=100.0, T=30 / 365, r=0.05, sigma=0.2, option_type=OptionType.PUT
    )

    assert -1 < greeks.delta < 0
    assert greeks.gamma > 0


def test_gex_aggregation():
    """Testa agregação de GEX por strike."""
    today = date.today()
    options = [
        OptionQuote(
            symbol="SPY240419C00520000",
            underlying_symbol="SPY",
            strike_price=Decimal("520.00"),
            expiration_date=today + timedelta(days=30),
            option_type=OptionType.CALL,
            bid=Decimal("5.00"),
            ask=Decimal("5.20"),
            last=Decimal("5.10"),
            volume=100,
            open_interest=500,
            days_to_expiration=30,
            greeks=GreeksData(
                delta=0.5, gamma=0.02, theta=-0.05, vega=0.1, implied_volatility=0.2
            ),
        )
    ]

    aggregations = aggregate_gex_by_strike(options, Decimal("520.00"))

    assert Decimal("520.00") in aggregations
    assert aggregations[Decimal("520.00")].call_oi == 500
    assert aggregations[Decimal("520.00")].call_gex > 0


def test_key_levels_computation():
    """Testa cálculo de níveis-chave."""
    from src.gex.models import StrikeAggregation

    gex_by_strike = {
        Decimal("510.00"): StrikeAggregation(
            strike=Decimal("510.00"), call_gex=1e6, put_gex=-2e6
        ),
        Decimal("520.00"): StrikeAggregation(
            strike=Decimal("520.00"), call_gex=3e6, put_gex=-1e6
        ),
    }

    levels = compute_key_levels(gex_by_strike, Decimal("520.00"))

    assert levels.gamma_flip is not None
    assert levels.call_wall == Decimal("520.00")
