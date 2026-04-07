from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Date, DECIMAL
from sqlalchemy.dialects.postgresql import JSONB
from src.db.database import Base


class GEXSnapshot(Base):
    """Snapshot diário de GEX por símbolo."""

    __tablename__ = "gex_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(10), nullable=False, index=True)
    underlying_price = Column(DECIMAL(10, 2), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    net_gex_total = Column(Float, nullable=False)
    gamma_regime = Column(String(20), nullable=False)
    gamma_flip = Column(DECIMAL(10, 2))
    call_wall = Column(DECIMAL(10, 2))
    put_wall = Column(DECIMAL(10, 2))

    strikes_data = Column(JSONB)
    expirations_included = Column(JSONB)

    class Config:
        table_args = {"extend_existing": True}


class OptionChainCache(Base):
    """Cache de chains de opções."""

    __tablename__ = "option_chain_cache"

    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False, index=True)
    expiration_date = Column(Date, nullable=False, index=True)
    strike_price = Column(DECIMAL(10, 2), nullable=False)
    option_type = Column(String(1), nullable=False)

    bid = Column(DECIMAL(10, 2))
    ask = Column(DECIMAL(10, 2))
    last = Column(DECIMAL(10, 2))
    volume = Column(Integer, default=0)
    open_interest = Column(Integer, default=0)

    implied_volatility = Column(Float)
    delta = Column(Float)
    gamma = Column(Float)
    theta = Column(Float)
    vega = Column(Float)

    cached_at = Column(DateTime, default=datetime.utcnow)

    class Config:
        table_args = {"extend_existing": True}
