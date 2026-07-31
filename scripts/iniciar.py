#!/usr/bin/env python3
"""
OBS PARA O USUARIO: Orquestrador do estoque-banco.

Faz tudo que hoje é manual (ver README):
  1. Sobe o Postgres via Docker Compose
  2. Espera o banco ficar pronto
  3. Aplica o schema (infra/postgres/ddl + infra/postgres/roles), só na primeira vez
  4. Carrega os dados de seed (medicamentos, lotes, fornecedores...)
  5. Sobe a simulação de saída (background) e o dashboard web (background)
  6. Abre o navegador no dashboard

O consumidor Kafka é iniciado automaticamente. Se o Kafka ainda não estiver
disponível, ele permanece tentando reconectar em background.
"""
import json
import os
import platform
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import psycopg2

BASE_DIR = Path(__file__).resolve().parents[1]
PIDS_FILE = BASE_DIR / ".orchestrator_pids.json"

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5434")
POSTGRES_DB = os.getenv("POSTGRES_DB", "estoque_banco")
POSTGRES_USER = os.getenv("POSTGRES_USER", "estoque_banco_user")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "estoque_banco_pwd")
WEB_APP_PORT = os.getenv("WEB_APP_PORT", "8000")

IS_WINDOWS = platform.system() == "Windows"
IS_WSL = "microsoft-standard" in platform.uname().release.lower()


def get_connection(dbname=None):
    return psycopg2.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        database=dbname or POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
    )


def subir_docker():
    print("🐳 Subindo o Postgres (Docker Compose)...")
    resultado = subprocess.run(["docker", "compose", "up", "-d"], cwd=BASE_DIR)
    if resultado.returncode != 0:
        print("❌ Falha ao subir o Docker Compose. Verifique se o Docker está rodando.")
        sys.exit(1)


def esperar_postgres(timeout=60):
    print("⏳ Aguardando o Postgres ficar pronto...")
    inicio = time.time()
    while time.time() - inicio < timeout:
        try:
            conn = get_connection()
            conn.close()
            print("✅ Postgres pronto.")
            return
        except psycopg2.OperationalError:
            time.sleep(1)
    print(f"❌ Postgres não respondeu em {timeout}s. Confira 'docker compose logs postgres'.")
    sys.exit(1)


def schema_ja_aplicado():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT to_regclass('public.medicamentos');")
            return cur.fetchone()[0] is not None
    finally:
        conn.close()


def aplicar_sql(caminho_relativo):
    caminho = BASE_DIR / caminho_relativo
    print(f"   → aplicando {caminho_relativo}")
    conn = get_connection()
    try:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(caminho.read_text(encoding="utf-8-sig"))
    finally:
        conn.close()


def aplicar_schema():
    if schema_ja_aplicado():
        print("✅ Schema já aplicado, pulando.")
        return
    print("🏗️  Aplicando o schema do banco (primeira vez)...")
    for arquivo in [
        "infra/postgres/ddl/01_schema.sql",
        "infra/postgres/ddl/02_indexes.sql",
        "infra/postgres/ddl/03_constraints.sql",
        "infra/postgres/ddl/04_publication.sql",
        "infra/postgres/ddl/05_consumer_idempotencia.sql",
        "infra/postgres/roles/01_replication_user.sql",
    ]:
        aplicar_sql(arquivo)
    print("✅ Schema aplicado com sucesso.")


def aplicar_atualizacoes_schema():
    """Aplica evoluções idempotentes mesmo quando o banco já existe."""
    print("🔧 Aplicando atualizações idempotentes do schema...")
    for arquivo in [
        "infra/postgres/ddl/03_constraints.sql",
        "infra/postgres/ddl/05_consumer_idempotencia.sql",
        "infra/postgres/ddl/06_lotes_fornecedores_not_null.sql",
    ]:
        aplicar_sql(arquivo)
    print("✅ Atualizações do schema aplicadas.")


def carregar_seeds():
    print("🌱 Carregando dados iniciais (seeds)...")
    resultado = subprocess.run([sys.executable, "-m", "scripts.carregar_seeds"], cwd=BASE_DIR)
    if resultado.returncode != 0:
        print("⚠️  Falha ao carregar os seeds — confira o log acima.")
    else:
        print("✅ Seeds carregados.")


def iniciar_processo_background(cmd, log_nome):
    """Inicia um processo desatrelado do terminal atual, salvando o PID."""
    log_path = BASE_DIR / f"{log_nome}.log"
    log_file = open(log_path, "a")

    if IS_WINDOWS:
        DETACHED_PROCESS = 0x00000008
        CREATE_NEW_PROCESS_GROUP = 0x00000200
        processo = subprocess.Popen(
            cmd,
            cwd=BASE_DIR,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP,
        )
    else:
        processo = subprocess.Popen(
            cmd,
            cwd=BASE_DIR,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            preexec_fn=os.setsid,
        )
    return processo.pid


def salvar_pids(pids: dict):
    PIDS_FILE.write_text(json.dumps(pids, indent=2))


def iniciar_servicos_python():
    from app.config.settings import settings

    pids = {}

    print("🤖 Iniciando a simulação de saída em background...")
    pids["simulacao"] = iniciar_processo_background(
        [sys.executable, "-m", "scripts.simular_saidas"], "simulacao"
    )

    print("🌐 Iniciando o dashboard web (FastAPI/uvicorn) em background...")
    pids["dashboard"] = iniciar_processo_background(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.web.app_web:app",
            "--host",
            "0.0.0.0",
            "--port",
            WEB_APP_PORT,
        ],
        "dashboard",
    )

    if settings.enable_replenishment_consumer:
        print("📥 Iniciando o consumidor de reabastecimento em background...")
        pids["consumidor_reabastecimento"] = iniciar_processo_background(
            [
                sys.executable,
                "-m",
                "app.consumers.reabastecimento_consumer",
            ],
            "consumidor_reabastecimento",
        )
    else:
        print("ℹ️  Consumidor de reabastecimento desativado pelo .env.")

    salvar_pids(pids)


def abrir_navegador():
    url = f"http://localhost:{WEB_APP_PORT}"
    print(f"🌐 Redirecionando para o Dashboard ({url})...")
    if IS_WSL:
        os.system(f"explorer.exe {url} > /dev/null 2>&1")
    else:
        webbrowser.open(url)


def main():
    print("🚀 Iniciando a infraestrutura do estoque-banco...")

    subir_docker()
    esperar_postgres()
    aplicar_schema()
    aplicar_atualizacoes_schema()
    carregar_seeds()

    print("\n⏳ Aguardando os serviços aquecerem (5 segundos)...")
    time.sleep(5)

    iniciar_servicos_python()

    print("\n⏳ Aguardando o dashboard subir (5 segundos)...")
    time.sleep(5)

    abrir_navegador()

    print("\n✅ Sistema rodando em background!")
    print(f"👉 Dashboard: http://localhost:{WEB_APP_PORT}")
    print("👉 Logs: simulacao.log | dashboard.log | consumidor_reabastecimento.log")
    print("👉 Para desligar tudo, digite: python -m scripts.encerrar")
    print("👉 Para ver os logs do Postgres: docker compose logs -f postgres")


if __name__ == "__main__":
    main()