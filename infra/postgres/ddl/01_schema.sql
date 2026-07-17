-- Definição do esquema do banco de dados para o sistema de estoque de medicamentos
CREATE TABLE medicamentos (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    principio_ativo VARCHAR(100),
    laboratorio VARCHAR(100),
    -- Capacidade máxima de referência do medicamento (soma dos lotes).
    -- Usado pelo repositório de análise (estoque-analytics-cdc) para
    -- calcular o limiar de 10% que dispara o reabastecimento automático.
    -- Fica aqui, não em cada lote, porque é uma capacidade planejada por
    -- medicamento — todos os lotes de Amoxicilina compartilham a mesma
    -- referência de "estoque cheio".
    estoque_maximo INTEGER NOT NULL DEFAULT 500
);

CREATE TABLE fornecedores (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    contato VARCHAR(100)
);

CREATE TABLE almoxarifados (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    localizacao VARCHAR(200)
);

CREATE TABLE lotes (
    id SERIAL PRIMARY KEY,
    medicamento_id INTEGER REFERENCES medicamentos(id),
    numero_lote VARCHAR(50) NOT NULL,
    data_validade DATE NOT NULL,
    quantidade INTEGER NOT NULL,
    almoxarifado_id INTEGER REFERENCES almoxarifados(id)
);

CREATE TABLE movimentacoes (
    id SERIAL PRIMARY KEY,
    lote_id INTEGER REFERENCES lotes(id),
    tipo VARCHAR(10) NOT NULL, -- ENTRADA, SAIDA
    quantidade INTEGER NOT NULL,
    data_movimentacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    usuario_id INTEGER -- referencia a tabela usuarios (nao criada ainda)
);

CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) -- ex: admin, operador
);