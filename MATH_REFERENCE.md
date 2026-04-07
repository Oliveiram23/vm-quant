# 📐 Referências Matemáticas (GEX/Opções)
## Black-Scholes Greeks
- `Gamma`: ∂²V/∂S² (aceleração do delta)
- `Delta`: ∂V/∂S (sensibilidade ao subjacente)

## GEX
`GEX = Σ(Gamma × OI × 100 × Preço_Subjacente × Sinal)`
- Calls: `+1`, Puts: `-1`

## Níveis-Chave
- `Gamma Flip`: Strike onde GEX acumulado cruza zero
- `Call Wall`: Maior concentração de call GEX
- `Put Wall`: Maior concentração de put GEX
