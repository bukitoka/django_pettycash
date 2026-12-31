COMPOSE := docker compose
RUN     := $(COMPOSE) run --rm web

.DEFAULT_GOAL := help
.PHONY: help up start down build logs shell dbshell migrate migrations superuser seed test lint format typecheck check lock upgrade prod migrate-receipts reset

help: ## Show this help
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

up: ## Start the app at http://localhost:8000 (foreground)
	$(COMPOSE) up --build

start: ## Start the app in the background
	$(COMPOSE) up --build -d

down: ## Stop the containers (data is kept)
	$(COMPOSE) down

build: ## Rebuild the images
	$(COMPOSE) build

logs: ## Follow the app logs
	$(COMPOSE) logs -f web

shell: ## Django shell
	$(RUN) python manage.py shell

dbshell: ## MySQL shell
	$(COMPOSE) exec db sh -c 'mysql -u$$MYSQL_USER -p$$MYSQL_PASSWORD $$MYSQL_DATABASE'

migrate: ## Apply database migrations
	$(RUN) python manage.py migrate

migrations: ## Create new migrations
	$(RUN) python manage.py makemigrations

superuser: ## Create an admin user
	$(RUN) python manage.py createsuperuser

seed: ## Load demo data and a demo admin
	$(RUN) sh -c "python manage.py migrate --noinput && python manage.py seed_demo"

test: ## Run the tests (against SQLite, no services needed)
	$(COMPOSE) run --rm --no-deps -e DATABASE_URL=sqlite://:memory: -e REDIS_URL= -e S3_BUCKET= web python manage.py test

lint: ## Lint with ruff
	$(COMPOSE) run --rm --no-deps -w /app web sh -c "ruff check . && ruff format --check ."

format: ## Auto-fix and format with ruff
	$(COMPOSE) run --rm --no-deps -w /app web sh -c "ruff check --fix . && ruff format ."

typecheck: ## Type check with ty
	$(COMPOSE) run --rm --no-deps -w /app web ty check --python /opt/venv src

check: lint typecheck test ## Lint, type check and test

lock: ## Refresh uv.lock after editing pyproject.toml (needs uv)
	uv lock

upgrade: ## Upgrade dependencies within the allowed ranges (needs uv)
	uv lock --upgrade

prod: ## Build the production image
	docker build --target prod -t pettycash .

migrate-receipts: ## Copy old GridFS receipts to S3 (needs MONGO_HOST and MONGO_DB)
	$(COMPOSE) run --rm -e MONGO_HOST -e MONGO_DB web uv run --project /app --group mysql --group gridfs python manage.py migrate_gridfs_receipts

reset: ## Delete the database and uploaded files (destroys local data)
	$(COMPOSE) down --volumes
