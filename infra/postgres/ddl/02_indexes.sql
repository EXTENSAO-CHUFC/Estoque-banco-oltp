-- Index para otimizar consultas
CREATE INDEX IF NOT EXISTS idx_lotes_medicamento
ON lotes(medicamento_id);
CREATE INDEX IF NOT EXISTS idx_lotes_validade
ON lotes(data_validade);
CREATE INDEX idx_movimentacoes_lote ON movimentacoes(lote_id);
CREATE INDEX idx_movimentacoes_data ON movimentacoes(data_movimentacao);
