import logging
from datetime import datetime
from decimal import Decimal

from src.core.celery_app import celery_app
from src.gex.calculator import generate_gex_summary
from src.tastytrade.client import get_tasty_session
from src.db.database import async_session_maker
from src.db.repositories import GEXRepository

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3)
def collect_gex_for_symbol(self, symbol: str, price: float):
    """Task Celery para coletar GEX de um símbolo."""
    try:
        logger.info(f"Coletando GEX para {symbol} @ {price}")

        async def _collect():
            session = await get_tasty_session()
            summary = await generate_gex_summary(
                session=session, symbol=symbol, underlying_price=Decimal(str(price))
            )

            async with async_session_maker() as db_session:
                repo = GEXRepository(db_session)
                await repo.save_summary(summary)

            return {
                "symbol": symbol,
                "net_gex": summary.net_gex_total,
                "regime": summary.gamma_regime,
                "timestamp": summary.timestamp.isoformat(),
            }

        import asyncio

        result = asyncio.run(_collect())
        logger.info(f"GEX coletado com sucesso: {result}")
        return result

    except Exception as exc:
        logger.error(f"Erro ao coletar GEX para {symbol}: {exc}")
        raise self.retry(exc=exc, countdown=60)


@celery_app.task
def collect_all_watchlist_symbols():
    """Coleta GEX para todos os símbolos da watchlist."""
    watchlist = ["SPY", "QQQ", "IWM", "AAPL", "MSFT", "TSLA", "NVDA"]

    results = []
    for symbol in watchlist:
        # Obter preço atual (implementar)
        price = 500.0  # Placeholder
        result = collect_gex_for_symbol.delay(symbol, price)
        results.append(result.id)

    return {"task_ids": results}


@celery_app.task
def cleanup_old_gex_data(days_to_keep: int = 90):
    """Remove dados antigos de GEX."""
    from datetime import timedelta
    from src.db.models import GEXSnapshot
    from sqlalchemy import delete

    cutoff = datetime.utcnow() - timedelta(days=days_to_keep)

    async def _cleanup():
        async with async_session_maker() as session:
            stmt = delete(GEXSnapshot).where(GEXSnapshot.timestamp < cutoff)
            result = await session.execute(stmt)
            await session.commit()
            return result.rowcount

    import asyncio

    deleted = asyncio.run(_cleanup())
    logger.info(f"Removidos {deleted} registros antigos de GEX")
    return deleted
