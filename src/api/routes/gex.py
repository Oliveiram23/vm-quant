from fastapi import APIRouter, HTTPException
from decimal import Decimal
from typing import Optional
from datetime import date

from src.gex.calculator import generate_gex_summary
from src.gex.models import GEXSummary
from src.tastytrade.client import get_tasty_session
from src.db.repositories import GEXRepository

router = APIRouter()


@router.get("/{symbol}", response_model=GEXSummary)
async def get_gex_data(
    symbol: str, underlying_price: Decimal, max_dte: Optional[int] = None
):
    """
    Obter dados de Gamma Exposure para um símbolo.
    """
    try:
        session = await get_tasty_session()
        summary = await generate_gex_summary(
            session=session,
            symbol=symbol.upper(),
            underlying_price=underlying_price,
            max_dte=max_dte or 45,
        )

        # Salvar no banco
        repo = GEXRepository()
        await repo.save_summary(summary)

        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{symbol}/history")
async def get_gex_history(symbol: str, start_date: date, end_date: date):
    """Histórico de GEX para um símbolo."""
    repo = GEXRepository()
    return await repo.get_history(symbol, start_date, end_date)
