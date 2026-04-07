from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, computed_field


class OptionType(str, Enum):
    CALL = "C"
    PUT = "P"


class GreeksData(BaseModel):
    """Greeks calculados via Black-Scholes."""

    delta: float = Field(..., description="Sensibilidade do preço da opção")
    gamma: float = Field(..., description="Taxa de mudança do delta")
    theta: float = Field(..., description="Decaimento temporal")
    vega: float = Field(..., description="Sensibilidade à volatilidade")
    implied_volatility: float = Field(..., description="Volatilidade implícita")

    class Config:
        frozen = True


class OptionQuote(BaseModel):
    """Dados de uma opção na chain."""

    symbol: str
    underlying_symbol: str
    strike_price: Decimal
    expiration_date: date
    option_type: OptionType
    bid: Decimal
    ask: Decimal
    last: Decimal
    volume: int = 0
    open_interest: int = 0
    days_to_expiration: int
    mid_price: Decimal = Field(init=False)
    greeks: Optional[GreeksData] = None

    def model_post_init(self, __context):
        self.mid_price = (self.bid + self.ask) / 2

    @computed_field
    @property
    def is_0dte(self) -> bool:
        return self.days_to_expiration == 0


class StrikeAggregation(BaseModel):
    """GEX agregado por strike price."""

    strike: Decimal
    call_gex: float = 0.0
    put_gex: float = 0.0
    call_oi: int = 0
    put_oi: int = 0
    call_iv_avg: Optional[float] = None
    put_iv_avg: Optional[float] = None
    call_volume: int = 0
    put_volume: int = 0

    @computed_field
    @property
    def net_gex(self) -> float:
        return self.call_gex + self.put_gex

    @computed_field
    @property
    def total_oi(self) -> int:
        return self.call_oi + self.put_oi

    @computed_field
    @property
    def total_volume(self) -> int:
        return self.call_volume + self.put_volume


class GEXKeyLevels(BaseModel):
    """Níveis-chave derivados do perfil de GEX."""

    gamma_flip: Optional[Decimal] = None
    call_wall: Optional[Decimal] = None
    put_wall: Optional[Decimal] = None
    max_positive_gamma: Optional[Decimal] = None
    max_negative_gamma: Optional[Decimal] = None
    highest_oi_strike: Optional[Decimal] = None
    zero_dte_magnet: Optional[Decimal] = None

    class Config:
        frozen = True


class GEXSummary(BaseModel):
    """Resumo completo do perfil de GEX."""

    symbol: str
    underlying_price: Decimal
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    strikes: list[StrikeAggregation] = Field(default_factory=list)
    levels: GEXKeyLevels
    net_gex_total: float
    net_gex_label: str
    gamma_regime: str
    regime_interpretation: str
    expirations_included: list[date]
    strikes_processed: int

    @computed_field
    @property
    def is_positive_gamma(self) -> bool:
        return self.gamma_regime == "POSITIVE_GAMMA"
