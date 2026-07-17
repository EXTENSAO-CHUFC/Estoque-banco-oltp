-- restrições de integridade
ALTER TABLE lotes ADD CONSTRAINT chk_quantidade_positiva CHECK (quantidade >= 0);
ALTER TABLE movimentacoes ADD CONSTRAINT chk_movimentacao_quantidade CHECK (quantidade > 0);
ALTER TABLE movimentacoes ADD CONSTRAINT chk_tipo_movimentacao CHECK (tipo IN ('ENTRADA', 'SAIDA'));
