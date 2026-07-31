# ==============================
# CONFIGURAÇÕES
# ==============================

.PHONY: run stop restart infra-up infra-down schema carga simulacao dashboard clean git-status git-add git-commit git-push git-all git-new-branch help

# ==============================
# SISTEMA COMPLETO (ORQUESTRADOR)
# ==============================

run:
	@echo "🚀 Chamando o orquestrador para iniciar o sistema..."
	poetry run python -m scripts.iniciar

stop:
	@echo "🛑 Chamando o orquestrador para desligar o sistema..."
	poetry run python -m scripts.encerrar

restart:
	@echo "🔄 Reiniciando o sistema..."
	$(MAKE) stop
	@echo "Aguardando desligamento completo..."
	sleep 3
	$(MAKE) run

status:
	docker compose ps

logs:
	docker compose logs --tail=100


# ==============================
# INFRAESTRUTURA INDIVIDUAL (DOCKER)
# ==============================

infra-up:
	@echo "🐳 Subindo apenas o Postgres..."
	docker compose up -d

infra-down:
	@echo "🐳 Desligando a infraestrutura..."
	docker compose down

# ==============================
# BANCO DE DADOS (MANUAL / GRANULAR)
# ==============================

schema:
	@echo "🏗️  Aplicando o schema do banco (infra/postgres/ddl + infra/postgres/roles)..."
	psql -h localhost -p 5434 -U estoque_banco_user -d estoque_banco -f infra/postgres/ddl/01_schema.sql
	psql -h localhost -p 5434 -U estoque_banco_user -d estoque_banco -f infra/postgres/ddl/02_indexes.sql
	psql -h localhost -p 5434 -U estoque_banco_user -d estoque_banco -f infra/postgres/ddl/03_constraints.sql
	psql -h localhost -p 5434 -U estoque_banco_user -d estoque_banco -f infra/postgres/ddl/04_publication.sql
	psql -h localhost -p 5434 -U estoque_banco_user -d estoque_banco -f infra/postgres/ddl/05_consumer_idempotencia.sql
	psql -h localhost -p 5434 -U estoque_banco_user -d estoque_banco -f infra/postgres/ddl/06_lotes_fornecedores_not_null.sql
	psql -h localhost -p 5434 -U estoque_banco_user -d estoque_banco -f infra/postgres/roles/01_replication_user.sql

carga:
	@echo "🌱 Carregando dados iniciais (seeds)..."
	poetry run python -m scripts.carregar_seeds

# ==============================
# SERVIÇOS EM PRIMEIRO PLANO (DEBUG)
# ==============================

simulacao:
	@echo "🤖 Rodando a simulação de saída em primeiro plano (Ctrl+C para parar)..."
	poetry run python -m scripts.simular_saidas

dashboard:
	@echo "🌐 Rodando o dashboard web em primeiro plano (Ctrl+C para parar)..."
	poetry run python -m uvicorn app.web.app_web:app --reload --port 8000

consumidor:
	@echo "📥 Rodando o consumidor de reabastecimento (requer Kafka do repo estoque-analytics-cdc)..."
	poetry run python -m app.consumers.reabastecimento_consumer

# ==============================
# LIMPEZA (HARD RESET)
# ==============================

clean:
	@echo "🧹 Destruindo os volumes e limpando dados do banco..."
	docker compose down -v
	@echo "✅ Limpeza profunda concluída. O banco está zerado."

# ==============================
# GIT
# ==============================

git-status:
	@echo "📋 Status do Git"
	git status

git-add:
	@echo "➕ Adicionando arquivos"
	git add .

git-commit:
	@echo "💾 Commitando alterações"
	git commit -m "update: nova versão do projeto"

git-push:
	@echo "⬆️  Enviando para o GitHub"
	git push origin main

git-all:
	@echo "🚀 Subindo versão completa..."
	git status
	git add .
	git commit -m "$(msg)"
	git push origin main

# Padrão de mensagens (Commits Convencionais):
# feat: nova funcionalidade
# fix: correção
# test: testes
# refactor: refatoração
# chore: manutenção
# Uso prático: make git-all msg="feat: adiciona script orquestrador em python"

# ==============================
# BRANCH
# ==============================

git-new-branch:
	@echo "🌿 Criando nova branch: $(name)"
	git checkout -b $(name)

# Uso prático: make git-new-branch name=feature/nova-tela-dashboard
# Prefixos recomendados:
# feature/ → nova funcionalidade
# fix/     → correção
# test/    → testes
# hotfix/  → correção urgente

# ==============================
# AJUDA
# ==============================

help:
	@echo ""
	@echo "Comandos disponíveis para o estoque-banco:"
	@echo ""
	@echo "--- OPERAÇÃO PRINCIPAL ---"
	@echo "make run           → Inicia Docker, schema, seeds, simulação, dashboard e consumer Kafka"
	@echo "make stop          → Desliga o sistema com segurança"
	@echo "make restart       → Desliga e liga o sistema novamente"
	@echo ""
	@echo "--- INFRAESTRUTURA ---"
	@echo "make infra-up      → Sobe apenas o container do Postgres"
	@echo "make infra-down    → Desliga apenas o container do Postgres"
	@echo ""
	@echo "--- BANCO DE DADOS ---"
	@echo "make schema        → Aplica o schema (infra/postgres/ddl + infra/postgres/roles) manualmente via psql"
	@echo "make carga         → Carrega os dados de seed"
	@echo ""
	@echo "--- SERVIÇOS EM PRIMEIRO PLANO (DEBUG) ---"
	@echo "make simulacao     → Roda o gerador de saída no terminal atual"
	@echo "make dashboard     → Roda o dashboard web (uvicorn --reload) no terminal atual"
	@echo "make consumidor    → Roda o consumidor de reabastecimento (requer Kafka externo)"
	@echo ""
	@echo "--- MANUTENÇÃO ---"
	@echo "make clean         → [CUIDADO] Deleta os volumes do banco (Hard Reset)"
	@echo ""
	@echo "--- VERSIONAMENTO (GIT) ---"
	@echo "make git-status    → Mostra o status do repositório"
	@echo "make git-all msg=\"...\" → Faz add, commit e push de uma vez"
	@echo "make git-new-branch name=... → Cria e muda para uma nova branch"
	@echo ""

	