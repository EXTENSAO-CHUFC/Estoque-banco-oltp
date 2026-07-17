#!/usr/bin/env python3
"""
Desliga tudo que o iniciar.py subiu:
  1. Mata os processos Python em background (simulação + dashboard)
  2. Derruba os containers do Docker Compose (mantém os volumes/dados)
"""
import json
import os
import platform
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
PIDS_FILE = BASE_DIR / ".orchestrator_pids.json"

IS_WINDOWS = platform.system() == "Windows"


def matar_processo(pid: int, nome: str):
    try:
        if IS_WINDOWS:
            subprocess.run(
                ["taskkill", "/PID", str(pid), "/T", "/F"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        else:
            # Mata o grupo inteiro (o processo foi criado com os.setsid no iniciar.py)
            os.killpg(pid, 15)  # SIGTERM
        print(f"🛑 Processo '{nome}' (PID {pid}) encerrado.")
    except (ProcessLookupError, PermissionError, OSError):
        print(f"ℹ️  Processo '{nome}' (PID {pid}) já não estava rodando.")


def parar_processos_python():
    if not PIDS_FILE.exists():
        print("ℹ️  Nenhum processo em background registrado (nada para encerrar aqui).")
        return
    pids = json.loads(PIDS_FILE.read_text())
    for nome, pid in pids.items():
        matar_processo(pid, nome)
    PIDS_FILE.unlink()


def derrubar_docker():
    print("🐳 Desligando os containers do Docker Compose...")
    subprocess.run(["docker", "compose", "down"], cwd=BASE_DIR)


def main():
    print("🔻 Encerrando a infraestrutura do estoque-banco...")
    parar_processos_python()
    derrubar_docker()
    print("\n✅ Sistema desligado com segurança.")
    print("👉 Os dados do Postgres continuam salvos (volume não removido).")
    print("👉 Para apagar tudo (hard reset), use: make clean")


if __name__ == "__main__":
    main()