-- Habilitar extensão para JSONB
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- Criar índices de performance
CREATE INDEX IF NOT EXISTS idx_gex_snapshots_symbol_timestamp 
ON gex_snapshots(symbol, timestamp DESC);

CREATE INDEX IF NOT EXISTS idx_option_chain_cache_symbol_exp 
ON option_chain_cache(symbol, expiration_date);

CREATE INDEX IF NOT EXISTS idx_option_chain_cache_greeks 
ON option_chain_cache USING gin(strikes_data jsonb_path_ops);

-- View para análise de GEX por símbolo
CREATE OR REPLACE VIEW v_gex_daily_summary AS
SELECT 
    symbol,
    DATE(timestamp) as date,
    COUNT(*) as snapshots_count,
    AVG(net_gex_total) as avg_net_gex,
    MAX(net_gex_total) as max_net_gex,
    MIN(net_gex_total) as min_net_gex,
    MODE() WITHIN GROUP (ORDER BY gamma_regime) as dominant_regime
FROM gex_snapshots
GROUP BY symbol, DATE(timestamp)
ORDER BY date DESC, symbol;