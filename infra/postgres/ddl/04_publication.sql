-- Publicação para Debezium
CREATE PUBLICATION debezium_pub FOR TABLE medicamentos, lotes, movimentacoes, fornecedores, almoxarifados, usuarios;
