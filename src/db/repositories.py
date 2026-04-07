from datetime import date, datetime
from typing import Optional, List
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import GEXSnapshot
from src.gex.models import GEXSummary


class GEXRepository:
    """Repositório para operações de GEX no banco."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_summary(self, summary: GEXSummary) -> GEXSnapshot:
        """Salva um resumo GEX no banco."""
        snapshot = GEXSnapshot(
            symbol=summary.symbol,
            underlying_price=summary.underlying_price,
            timestamp=summary.timestamp,
            net_gex_total=summary.net_gex_total,
            gamma_regime=summary.gamma_regime,
            gamma_flip=summary.levels.gamma_flip,
            call_wall=summary.levels.call_wall,
            put_wall=summary.levels.put_wall,
            strikes_data=[s.model_dump() for s in summary.strikes],
            expirations_included=[d.isoformat() for d in summary.expirations_included],
        )

        self.session.add(snapshot)
        await self.session.commit()
        await self.session.refresh(snapshot)
        return snapshot

    async def get_latest(self, symbol: str) -> Optional[GEXSnapshot]:
        """Obtém o último snapshot de um símbolo."""
        result = await self.session.execute(
            select(GEXSnapshot)
            .where(GEXSnapshot.symbol == symbol)
            .order_by(GEXSnapshot.timestamp.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_history(
        self, symbol: str, start_date: date, end_date: date
    ) -> List[GEXSnapshot]:
        """Obtém histórico de GEX para um período."""
        result = await self.session.execute(
            select(GEXSnapshot)
            .where(
                and_(
                    GEXSnapshot.symbol == symbol,
                    GEXSnapshot.timestamp
                    >= datetime.combine(start_date, datetime.min.time()),
                    GEXSnapshot.timestamp
                    <= datetime.combine(end_date, datetime.max.time()),
                )
            )
            .order_by(GEXSnapshot.timestamp.asc())
        )
        return result.scalars().all()
