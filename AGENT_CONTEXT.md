# 🤖 Contexto do Agente - GEX Dashboard (Opções)
## Objetivo
Construir um pipeline para coleta, cálculo e visualização de Gamma Exposure (GEX) via tastytrade API.

## Stack
- Python 3.11+, `tastytrade>=12.3.2` (tastyware), `mibian`, `plotly`
- Async-native, Pydantic para contratos de dados, pytest-asyncio para testes

## Fluxo
1. Obter chain de opções → 2. Calcular IV & Greeks (Black-Scholes) → 3. Agregar GEX por strike → 4. Identificar níveis-chave → 5. Exibir regime

## Regras de Segurança
- 🔐 Sandbox por padrão
- 🔐 dry_run=True obrigatório
- ⚡ Cache de 5min para Greeks
- 📏 Filtrar OI < 50 e strikes fora de ±10% do spot
