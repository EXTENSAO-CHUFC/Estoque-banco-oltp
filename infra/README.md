# Infraestrutura

Esta pasta contém recursos que não pertencem às regras de negócio da aplicação:

- `postgres/ddl`: criação de tabelas, índices, constraints e publicação lógica;
- `postgres/roles`: usuários e permissões, incluindo replicação do Debezium;
- `postgres/config`: configuração do PostgreSQL para WAL lógico;
- `cdc`: documentação e configurações específicas do pipeline CDC.

O SQLAlchemy acessa as tabelas criadas por esta infraestrutura. O Debezium lê o WAL do PostgreSQL e publica as alterações no Kafka.
