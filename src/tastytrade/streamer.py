import logging
from typing import AsyncGenerator
from tastytrade import DXLinkStreamer
from tastytrade.dxfeed import Quote

from src.tastytrade.client import TastytradeClient

logger = logging.getLogger(__name__)


class MarketDataStreamManager:
    """Gerencia streams de dados de mercado."""

    def __init__(self, client: TastytradeClient):
        self.client = client
        self._streamer: Optional[DXLinkStreamer] = None

    async def __aenter__(self):
        session = await self.client.connect()
        self._streamer = DXLinkStreamer(session)
        await self._streamer.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._streamer:
            await self._streamer.__aexit__(exc_type, exc_val, exc_tb)

    async def subscribe_quotes(self, symbols: list[str]) -> AsyncGenerator[Quote, None]:
        """Assina quotes em tempo real."""
        await self._streamer.subscribe(Quote, symbols)
        while True:
            quote = await self._streamer.get_event(Quote)
            yield quote

    async def get_current_price(self, symbol: str) -> float:
        """Obtém preço atual de um símbolo."""
        async with DXLinkStreamer(await self.client.connect()) as streamer:
            await streamer.subscribe(Quote, [symbol])
            quote = await streamer.get_event(Quote)
            return float(quote.lastPrice)
