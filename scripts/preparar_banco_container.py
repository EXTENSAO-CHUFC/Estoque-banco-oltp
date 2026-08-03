"""Prepara o PostgreSQL quando o projeto é executado em containers.

AVISO: este arquivo reutiliza as rotinas já existentes do projeto. Ele aplica o
schema/atualizações e carrega seeds idempotentes antes de liberar a aplicação.
"""

from scripts.iniciar import (
    aplicar_atualizacoes_schema,
    aplicar_schema,
    carregar_seeds,
    esperar_postgres,
)


def main() -> None:
    esperar_postgres(timeout=120)
    aplicar_schema()
    aplicar_atualizacoes_schema()
    carregar_seeds()
    print("✅ Banco preparado para os containers da aplicação.")


if __name__ == "__main__":
    main()
