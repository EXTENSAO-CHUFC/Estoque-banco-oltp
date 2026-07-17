# CDC

O broker Kafka, Kafka Connect e Debezium pertencem ao repositório analítico separado.

Neste repositório OLTP ficam os requisitos necessários para o CDC na origem:

- PostgreSQL com `wal_level=logical`;
- slots e WAL senders habilitados;
- usuário com permissão de replicação;
- publicação PostgreSQL definida em `../postgres/ddl/04_publication.sql`.
