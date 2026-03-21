# Development Environment Makefile
# Run 'make help' to see all available commands

.PHONY: help dev-start dev-stop dev-restart dev-status dev-logs dev-clean dev-destroy dev-reset dev-shell dev-psql dev-backup dev-restore dev-test dev-setup api-start

# Default target
.DEFAULT_GOAL := help

# Color codes for pretty output
GREEN := \033[32m
YELLOW := \033[33m
BLUE := \033[34m
RED := \033[31m
NC := \033[0m # No Color

# Variables
COMPOSE_FILE := devenv/docker-compose.yml
POSTGRES_CONTAINER := app_postgres
DB_NAME := app_development
DB_USER := postgres

help: ## Show this help message
	@echo "$(BLUE)Development Environment Commands$(NC)"
	@echo "================================"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

dev-setup: ## Initial setup for new developers
	@echo "$(BLUE)Setting up development environment...$(NC)"
	@docker --version >/dev/null 2>&1 || (echo "$(RED)Error: Docker is not installed$(NC)" && exit 1)
	@docker-compose --version >/dev/null 2>&1 || (echo "$(RED)Error: Docker Compose is not installed$(NC)" && exit 1)
	@echo "$(GREEN)✓ Docker and Docker Compose are available$(NC)"
	@mkdir -p devenv/logs
	@echo "$(GREEN)✓ Created logs directory$(NC)"
	@echo "$(YELLOW)Run 'make dev-start' to start the development environment$(NC)"

dev-start: ## Start the development environment
	@echo "$(BLUE)Starting development environment...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) up -d --build
	@echo "$(GREEN)✓ Development environment started$(NC)"
	@echo "$(YELLOW)Database: postgresql://$(DB_USER):$(DB_USER)@localhost:5432/$(DB_NAME)$(NC)"
	@echo "$(YELLOW)Adminer UI: http://localhost:8080$(NC)"
	@echo "$(YELLOW)Run 'make dev-status' to check health$(NC)"

dev-stop: ## Stop the development environment
	@echo "$(BLUE)Stopping development environment...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) stop
	@echo "$(GREEN)✓ Development environment stopped$(NC)"

dev-restart: ## Restart the development environment
	@echo "$(BLUE)Restarting development environment...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) restart
	@echo "$(GREEN)✓ Development environment restarted$(NC)"

dev-status: ## Show status of all services
	@echo "$(BLUE)Development Environment Status$(NC)"
	@echo "=============================="
	@docker-compose -f $(COMPOSE_FILE) ps
	@echo ""
	@echo "$(BLUE)Health Checks:$(NC)"
	@docker-compose -f $(COMPOSE_FILE) exec -T postgres pg_isready -U $(DB_USER) -d $(DB_NAME) && echo "$(GREEN)✓ PostgreSQL is healthy$(NC)" || echo "$(RED)✗ PostgreSQL is unhealthy$(NC)"

dev-logs: ## View logs from all services
	@echo "$(BLUE)Viewing development environment logs (Ctrl+C to exit)...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) logs -f

dev-logs-db: ## View database logs only
	@echo "$(BLUE)Viewing PostgreSQL logs (Ctrl+C to exit)...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) logs -f postgres

dev-clean: ## Stop and remove containers (keeps volumes)
	@echo "$(BLUE)Cleaning up development environment...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) down
	@echo "$(GREEN)✓ Containers removed (data preserved)$(NC)"

dev-destroy: ## Destroy database data permanently (DANGEROUS)
	@echo "$(RED)⚠️  WARNING: This will permanently destroy ALL database data!$(NC)"
	@echo "$(RED)This action cannot be undone!$(NC)"
	@echo ""
	@echo "$(YELLOW)Current database size:$(NC)"
	@docker-compose -f $(COMPOSE_FILE) exec -T postgres psql -U $(DB_USER) -d $(DB_NAME) -c "SELECT pg_size_pretty(pg_database_size('$(DB_NAME)')) AS database_size;" 2>/dev/null || echo "$(YELLOW)Database not running$(NC)"
	@echo ""
	@read -p "Type 'DESTROY' to confirm database destruction: " confirm && [ "$$confirm" = "DESTROY" ] || (echo "$(GREEN)Aborted$(NC)" && exit 1)
	@echo "$(RED)Destroying database...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) down -v
	@docker volume prune -f
	@echo "$(GREEN)✓ Database and all data destroyed$(NC)"
	@echo "$(YELLOW)Run 'make dev-start' to create a fresh database$(NC)"

dev-reset: ## Stop, remove containers and volumes (DESTROYS ALL DATA)
	@echo "$(RED)WARNING: This will destroy all database data!$(NC)"
	@read -p "Are you sure? (y/N): " confirm && [ "$$confirm" = "y" ] || exit 1
	@echo "$(BLUE)Resetting development environment...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) down -v
	@docker-compose -f $(COMPOSE_FILE) up -d --build
	@echo "$(GREEN)✓ Development environment reset$(NC)"

dev-shell: ## Open a shell in the PostgreSQL container
	@echo "$(BLUE)Opening shell in PostgreSQL container...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) exec postgres bash

dev-psql: ## Connect to PostgreSQL with psql
	@echo "$(BLUE)Connecting to PostgreSQL...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) exec postgres psql -U $(DB_USER) -d $(DB_NAME)

dev-backup: ## Create a database backup
	@echo "$(BLUE)Creating database backup...$(NC)"
	@mkdir -p devenv/backups
	@docker-compose -f $(COMPOSE_FILE) exec -T postgres pg_dump -U $(DB_USER) -d $(DB_NAME) > devenv/backups/backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "$(GREEN)✓ Backup created in devenv/backups/$(NC)"

dev-restore: ## Restore database from latest backup
	@echo "$(BLUE)Available backups:$(NC)"
	@ls -la devenv/backups/ 2>/dev/null || (echo "$(RED)No backups found$(NC)" && exit 1)
	@echo "$(YELLOW)Enter backup filename (from devenv/backups/):$(NC)"
	@read backup_file && \
		docker-compose -f $(COMPOSE_FILE) exec -T postgres psql -U $(DB_USER) -d $(DB_NAME) < devenv/backups/$$backup_file && \
		echo "$(GREEN)✓ Database restored from $$backup_file$(NC)"

# TODO: Implement migration and seed targets
# dev-migrate: ## Run database migrations (customize this target)
# 	@echo "$(BLUE)Running database migrations...$(NC)"
# 	@echo "$(YELLOW)TODO: Implement your migration system here$(NC)"
# 	@echo "$(YELLOW)Examples:$(NC)"
# 	@echo "  - Rails: docker-compose -f $(COMPOSE_FILE) exec app bundle exec rails db:migrate"
# 	@echo "  - Django: docker-compose -f $(COMPOSE_FILE) exec app python manage.py migrate"
# 	@echo "  - Node.js: docker-compose -f $(COMPOSE_FILE) exec app npm run migrate"

# dev-seed: ## Seed database with sample data (customize this target)
# 	@echo "$(BLUE)Seeding database...$(NC)"
# 	@echo "$(YELLOW)TODO: Implement your seeding system here$(NC)"
# 	@echo "$(YELLOW)Examples:$(NC)"
# 	@echo "  - Rails: docker-compose -f $(COMPOSE_FILE) exec app bundle exec rails db:seed"
# 	@echo "  - Django: docker-compose -f $(COMPOSE_FILE) exec app python manage.py loaddata fixtures"
# 	@echo "  - Custom SQL: docker-compose -f $(COMPOSE_FILE) exec -T postgres psql -U $(DB_USER) -d $(DB_NAME) < seeds.sql"

dev-test: ## Run database connection test
	@echo "$(BLUE)Testing database connection...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) exec -T postgres psql -U $(DB_USER) -d $(DB_NAME) -c "SELECT version();" && \
		echo "$(GREEN)✓ Database connection successful$(NC)" || \
		echo "$(RED)✗ Database connection failed$(NC)"

dev-monitor: ## Show real-time database activity
	@echo "$(BLUE)Monitoring database activity (Ctrl+C to exit)...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) exec postgres psql -U $(DB_USER) -d $(DB_NAME) -c "SELECT pid, now() - pg_stat_activity.query_start AS duration, query FROM pg_stat_activity WHERE (now() - pg_stat_activity.query_start) > interval '5 minutes';"

dev-env: ## Show environment information
	@echo "$(BLUE)Development Environment Information$(NC)"
	@echo "==================================="
	@echo "Database URL: postgresql://$(DB_USER):$(DB_USER)@localhost:5432/$(DB_NAME)"
	@echo "Adminer UI:   http://localhost:8080"
	@echo "Docker Info:"
	@docker --version
	@docker-compose --version
	@echo ""
	@echo "$(BLUE)Quick Commands:$(NC)"
	@echo "  make dev-start    # Start everything"
	@echo "  make dev-psql     # Connect to database"
	@echo "  make dev-logs     # View logs"
	@echo "  make dev-status   # Check health"

api-start: ## Start the Flask API (ensures database is running)
	@echo "$(BLUE)Starting Flask API...$(NC)"
	@echo "$(YELLOW)Ensuring database is running...$(NC)"
	@docker-compose -f $(COMPOSE_FILE) up -d postgres
	@sleep 2
	@docker-compose -f $(COMPOSE_FILE) exec -T postgres pg_isready -U $(DB_USER) -d $(DB_NAME) && echo "$(GREEN)✓ PostgreSQL is ready$(NC)" || (echo "$(RED)✗ PostgreSQL failed to start$(NC)" && exit 1)
	@echo "$(GREEN)✓ Database is ready$(NC)"
	@echo "$(BLUE)Starting Flask application...$(NC)"
	@cd py-api && uv run flask --app main run --debug --host 0.0.0.0 --port 5050

