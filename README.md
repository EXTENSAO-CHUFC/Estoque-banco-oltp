# Estoque-Banco_OLTP

Este repositório contém o sistema central de inventário (OLTP) para a solução de gerenciamento de estoque.

## TO DO
O resto do readme será feito ainda, estou decidindo algumas coisas da inicialização.

### Estrutura principal

```text
estoque-banco/
├── app/
│   ├── config/
│   ├── consumers/
│   ├── controllers/
│   ├── models/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   └── web/
├── infra/
│   ├── cdc/
│   └── postgres/
│       ├── config/
│       ├── ddl/
│       └── roles/
└── scripts/
    ├── iniciar.py
    ├── encerrar.py
    ├── carregar_seeds.py
    ├── simular_saidas.py
    └── validacao/
```
