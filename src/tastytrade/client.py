import logging
from typing import Optional
from tastytrade import Session
from tastytrade.instruments import get_option_chain

from src.config import settings

logger = logging.getLogger(__name__)


class TastytradeClient:
    """Cliente de alto nível para tastytrade API."""

    def __init__(self):
        self._session: Optional[Session] = None

    async def connect(self) -> Session:
        """Estabelece sessão autenticada."""
        if self._session is None:
            self._session = Session(
                client_secret=settings.TASTY_CLIENT_SECRET,
                refresh_token=settings.TASTY_REFRESH_TOKEN,
                base_url=settings.TASTY_BASE_URL,
            )
            logger.info("Conectado à tastytrade API")
        return self._session

    @property
    def session(self) -> Session:
        if self._session is None:
            raise RuntimeError("Chame connect() primeiro")
        return self._session

    async def disconnect(self):
        """Fecha a sessão."""
        if self._session:
            self._session.close()
            self._session = None


async def get_tasty_session() -> Session:
    """Factory para obter sessão."""
    client = TastytradeClient()
    return await client.connect()


async def get_option_chain(session: Session, symbol: str) -> dict:
    """Obtém chain de opções para um símbolo."""
    return await get_option_chain(session, symbol)
