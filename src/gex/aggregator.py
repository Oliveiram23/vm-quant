from typing import List, Dict
from src.gex.models import GEXSummary


class GEXAggregator:
    """Agrega dados de GEX de múltiplos símbolos ou períodos."""

    @staticmethod
    def aggregate_by_sector(summaries: List[GEXSummary]) -> Dict[str, float]:
        """Agrega GEX por setor (requer mapeamento símbolo-setor)."""
        sector_gex = {}
        for summary in summaries:
            sector = "UNKNOWN"
            sector_gex[sector] = sector_gex.get(sector, 0) + summary.net_gex_total
        return sector_gex

    @staticmethod
    def calculate_total_market_gex(summaries: List[GEXSummary]) -> float:
        """Calcula GEX total do mercado."""
        return sum(s.net_gex_total for s in summaries)

    @staticmethod
    def find_max_gex_strikes(
        summaries: List[GEXSummary], top_n: int = 10
    ) -> List[tuple]:
        """Encontra os strikes com maior GEX entre múltiplos símbolos."""
        all_strikes = []
        for summary in summaries:
            for strike_agg in summary.strikes:
                all_strikes.append(
                    (summary.symbol, strike_agg.strike, strike_agg.net_gex)
                )

        all_strikes.sort(key=lambda x: abs(x[2]), reverse=True)
        return all_strikes[:top_n]
