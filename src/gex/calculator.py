import asyncio
import logging
from datetime import date
from decimal import Decimal
from typing import Optional

from mibian import BSM
from scipy.optimize import brentq

from src.config import settings
from src.gex.models import (
    GEXKeyLevels,
    GEXSummary,
    GreeksData,
    OptionQuote,
    OptionType,
    StrikeAggregation,
)
from src.tastytrade.client import get_option_chain

logger = logging.getLogger(__name__)

RISK_FREE_RATE = 0.045
DIVIDEND_YIELD = 0.0


def calculate_black_scholes_greeks(
    S: float, K: float, T: float, r: float, sigma: float, option_type: OptionType
) -> GreeksData:
    """Calcula Greeks via Black-Scholes-Merton."""
    days = max(1, int(T * 365))
    bsm = BSM([S, K, r, days], sigma)

    if option_type == OptionType.CALL:
        greeks = bsm.callGreeks
    else:
        greeks = bsm.putGreeks

    return GreeksData(
        delta=float(greeks["delta"]),
        gamma=float(greeks["gamma"]),
        theta=float(greeks["theta"]),
        vega=float(greeks["vega"]),
        implied_volatility=sigma,
    )


def estimate_implied_volatility(
    option: OptionQuote, underlying_price: Decimal
) -> float:
    """Estima IV a partir do preço mid."""
    S = float(underlying_price)
    K = float(option.strike_price)
    T = option.days_to_expiration / 365.0
    r = RISK_FREE_RATE
    market_price = float(option.mid_price)

    def price_diff(sigma: float) -> float:
        if sigma <= 0 or sigma > 5:
            return 1e6
        bsm = BSM([S, K, r, max(1, int(T * 365))], sigma)
        model_price = (
            bsm.callPrice if option.option_type == OptionType.CALL else bsm.putPrice
        )
        return model_price - market_price

    try:
        iv = brentq(price_diff, 0.01, 3.0, xtol=1e-4)
        return iv
    except (ValueError, RuntimeError):
        return 0.25


async def fetch_and_enrich_options(
    session, symbol: str, underlying_price: Decimal, max_dte: int = 45, min_oi: int = 50
) -> list[OptionQuote]:
    """Coleta chain de opções e enriquece com Greeks."""
    chain = await get_option_chain(session, symbol)

    enriched = []
    today = date.today()
    tasks = []

    for exp_date, options in chain.items():
        dte = (exp_date - today).days
        if dte < 0 or dte > max_dte:
            continue

        for opt in options:
            if opt.open_interest < min_oi:
                continue

            strike = float(opt.strike_price)
            underlying = float(underlying_price)
            if not (0.85 * underlying <= strike <= 1.15 * underlying):
                continue

            task = _enrich_single_option(opt, underlying_price, dte)
            tasks.append(task)

    semaphore = asyncio.Semaphore(20)

    async def bounded_enrich(task):
        async with semaphore:
            return await task

    results = await asyncio.gather(*[bounded_enrich(t) for t in tasks])
    enriched = [r for r in results if r is not None]

    logger.info(f"Enriquecidas {len(enriched)} opções para {symbol}")
    return enriched


async def _enrich_single_option(
    opt, underlying_price: Decimal, days_to_exp: int
) -> Optional[OptionQuote]:
    """Helper para enriquecer uma única opção."""
    try:
        quote = OptionQuote(
            symbol=opt.symbol,
            underlying_symbol=opt.underlying_symbol,
            strike_price=opt.strike_price,
            expiration_date=opt.expiration_date,
            option_type=OptionType(opt.option_type.value),
            bid=Decimal(str(opt.bid)),
            ask=Decimal(str(opt.ask)),
            last=Decimal(str(opt.last)),
            volume=opt.volume or 0,
            open_interest=opt.open_interest or 0,
            days_to_expiration=days_to_exp,
        )

        iv = estimate_implied_volatility(quote, underlying_price)
        greeks = calculate_black_scholes_greeks(
            S=float(underlying_price),
            K=float(quote.strike_price),
            T=days_to_exp / 365.0,
            r=RISK_FREE_RATE,
            sigma=iv,
            option_type=quote.option_type,
        )
        quote.greeks = greeks
        return quote

    except Exception as e:
        logger.warning(f"Falha ao calcular Greeks para {opt.symbol}: {e}")
        return None


def aggregate_gex_by_strike(
    options: list[OptionQuote], underlying_price: Decimal
) -> dict[Decimal, StrikeAggregation]:
    """Agrega GEX por strike price."""
    aggregations: dict[Decimal, StrikeAggregation] = {}
    underlying = float(underlying_price)

    for opt in options:
        if opt.greeks is None or opt.greeks.gamma == 0:
            continue

        strike = opt.strike_price
        if strike not in aggregations:
            aggregations[strike] = StrikeAggregation(strike=strike)

        agg = aggregations[strike]
        gamma = opt.greeks.gamma
        oi = opt.open_interest

        gex_value = gamma * oi * 100 * underlying

        if opt.option_type == OptionType.CALL:
            agg.call_gex += gex_value
            agg.call_oi += oi
            agg.call_volume += opt.volume
            if agg.call_iv_avg is None:
                agg.call_iv_avg = opt.greeks.implied_volatility
            else:
                total_oi = agg.call_oi
                agg.call_iv_avg = (
                    agg.call_iv_avg * (total_oi - oi)
                    + opt.greeks.implied_volatility * oi
                ) / total_oi
        else:
            agg.put_gex -= gex_value
            agg.put_oi += oi
            agg.put_volume += opt.volume
            if agg.put_iv_avg is None:
                agg.put_iv_avg = opt.greeks.implied_volatility
            else:
                total_oi = agg.put_oi
                agg.put_iv_avg = (
                    agg.put_iv_avg * (total_oi - oi)
                    + opt.greeks.implied_volatility * oi
                ) / total_oi

    return aggregations


def compute_key_levels(
    gex_by_strike: dict[Decimal, StrikeAggregation], underlying_price: Decimal
) -> GEXKeyLevels:
    """Calcula níveis-chave a partir do perfil de GEX."""
    if not gex_by_strike:
        return GEXKeyLevels()

    sorted_strikes = sorted(gex_by_strike.keys())

    cumulative_gex = 0.0
    gamma_flip = None
    for strike in sorted_strikes:
        agg = gex_by_strike[strike]
        cumulative_gex += agg.net_gex
        if cumulative_gex >= 0 and gamma_flip is None:
            gamma_flip = strike
            break

    call_wall = max(
        (s for s in gex_by_strike.values() if s.call_gex > 0),
        key=lambda x: x.call_gex,
        default=None,
    )

    put_wall = max(
        (s for s in gex_by_strike.values() if s.put_gex < 0),
        key=lambda x: abs(x.put_gex),
        default=None,
    )

    max_pos = max(gex_by_strike.values(), key=lambda x: x.net_gex, default=None)
    max_neg = min(gex_by_strike.values(), key=lambda x: x.net_gex, default=None)
    highest_oi = max(gex_by_strike.values(), key=lambda x: x.total_oi, default=None)

    return GEXKeyLevels(
        gamma_flip=gamma_flip,
        call_wall=call_wall.strike if call_wall else None,
        put_wall=put_wall.strike if put_wall else None,
        max_positive_gamma=max_pos.strike if max_pos and max_pos.net_gex > 0 else None,
        max_negative_gamma=max_neg.strike if max_neg and max_neg.net_gex < 0 else None,
        highest_oi_strike=highest_oi.strike if highest_oi else None,
        zero_dte_magnet=None,
    )


async def generate_gex_summary(
    session, symbol: str, underlying_price: Decimal, max_dte: int = None
) -> GEXSummary:
    """Função de alto nível: gera resumo completo de GEX."""
    max_dte = max_dte or settings.MAX_DTE

    options = await fetch_and_enrich_options(
        session, symbol, underlying_price, max_dte=max_dte, min_oi=settings.MIN_OI
    )

    gex_by_strike = aggregate_gex_by_strike(options, underlying_price)
    strikes_list = list(gex_by_strike.values())

    levels = compute_key_levels(gex_by_strike, underlying_price)

    net_gex_total = sum(s.net_gex for s in strikes_list)
    net_gex_label = f"{'+' if net_gex_total >= 0 else ''}${net_gex_total / 1e9:.2f}B"

    price = float(underlying_price)
    flip = float(levels.gamma_flip) if levels.gamma_flip else price
    gamma_regime = "POSITIVE_GAMMA" if price > flip else "NEGATIVE_GAMMA"

    regime_desc = (
        "Mercado em gamma positivo: market makers vendem em altas e compram em baixas, "
        "tendendo a 'pinar' o preço próximo ao gamma flip. Volatilidade comprimida."
        if gamma_regime == "POSITIVE_GAMMA"
        else "Mercado em gamma negativo: hedging de market makers amplifica movimentos, "
        "potencial para aceleração de tendências e gaps. Maior risco de volatilidade."
    )

    expirations = list(set(opt.expiration_date for opt in options))

    return GEXSummary(
        symbol=symbol,
        underlying_price=underlying_price,
        strikes=strikes_list,
        levels=levels,
        net_gex_total=net_gex_total,
        net_gex_label=net_gex_label,
        gamma_regime=gamma_regime,
        regime_interpretation=regime_desc,
        expirations_included=expirations,
        strikes_processed=len(strikes_list),
    )
