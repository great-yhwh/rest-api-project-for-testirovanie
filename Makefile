.PHONY: help sync deps build up up-d down stop restart ps exec pull migrate loaddata superuser test init test-python test-e2e allure allure-down clean-allure clean-results test-all

DOCKER_COMPOSE = docker compose
APP_CONTAINER = app

deps: ## Установка зависимостей в venv
	.venv/bin/python -m pip install -e .

sync: deps up-d ## Установить зависимости и поднять контейнеры

build: ## Сборка образов
	$(DOCKER_COMPOSE) build

up: ## Запуск контейнеров с выводом логов
	$(DOCKER_COMPOSE) up --build

up-d: ## Запуск контейнеров в фоновом режиме
	$(DOCKER_COMPOSE) up -d --build

down: ## Остановка и удаление контейнеров
	$(DOCKER_COMPOSE) down

stop: ## Остановка контейнеров
	$(DOCKER_COMPOSE) stop

restart: ## Перезапуск
	$(DOCKER_COMPOSE) restart

ps: ## Статус
	$(DOCKER_COMPOSE) ps

exec: ## Войти в терминал запущенного приложения
	$(DOCKER_COMPOSE) exec $(APP_CONTAINER) sh

pull: ## Скачивание образов
	$(DOCKER_COMPOSE) pull

migrate: ## Применить миграции
	$(DOCKER_COMPOSE) exec $(APP_CONTAINER) python manage.py migrate

loaddata: ## Загрузить фикстуры
	$(DOCKER_COMPOSE) exec $(APP_CONTAINER) python manage.py loaddata initial

superuser: ## Создать админа
	$(DOCKER_COMPOSE) exec $(APP_CONTAINER) python manage.py createsuperuser

test: ## Запуск встроенных тестов Django
	$(DOCKER_COMPOSE) exec $(APP_CONTAINER) python manage.py test

init: up-d migrate loaddata superuser test ## Инициализация проекта
	@echo "Проект инициализирован"

# Очищаем временные результаты тестов, но сохраняем историю для графиков Trend
clean-results:
	@mkdir -p allure-results/history allure-results-python allure-results-java
	@rm -rf allure-results-python/* allure-results-java/*
	@find allure-results -mindepth 1 -not -name 'history' -not -path 'allure-results/history*' -delete 2>/dev/null || true

clean-allure: ## Полная очистка всего (включая историю трендов)
	$(DOCKER_COMPOSE) --profile test down -v || true
	rm -rf allure-results/* allure-results-python/* allure-results-java/*

test-python: ## Запуск только тестов Django
	$(DOCKER_COMPOSE) up -d app db
	$(DOCKER_COMPOSE) exec -T $(APP_CONTAINER) pytest -v --alluredir=/app/allure-results-python

test-e2e: ## Запуск только тестов Java Selenide
	$(DOCKER_COMPOSE) up -d app db
	$(DOCKER_COMPOSE) run --rm e2e-tests

test-all: clean-results ## Запуск ВСЕХ 18 тестов проекта в одном прогоне
	@echo "\033[34m===> [1/4] Запуск контейнеров...\033[0m"
	$(DOCKER_COMPOSE) up -d app db
	@sleep 2

	@echo "\033[34m===> [2/4] Запуск тестов Django...\033[0m"
	$(DOCKER_COMPOSE) exec -T $(APP_CONTAINER) pytest -v --alluredir=/app/allure-results-python || true

	@echo "\033[34m===> [3/4] Запуск E2E тестов Selenide...\033[0m"
	$(DOCKER_COMPOSE) run --rm e2e-tests || true

	@echo "\033[34m===> [4/4] Объединение всех результатов...\033[0m"
	@cp -f allure-results-python/* allure-results/ 2>/dev/null || true
	@cp -f allure-results-java/* allure-results/ 2>/dev/null || true

	@echo "\033[32m===> Генерация Allure отчета...\033[0m"
	$(DOCKER_COMPOSE) --profile test up -d allure
	@sleep 1
	@curl -s -X GET "http://localhost:5050/allure-docker-service/generate-report" > /dev/null || true
	@sleep 2
	@echo "\033[32m✔ Единый отчет готов! Открываем...\033[0m"
	@open http://localhost:5050/allure-docker-service/latest-report || true

allure: ## Открыть текущий отчет
	$(DOCKER_COMPOSE) --profile test up -d allure
	@open http://localhost:5050/allure-docker-service/latest-report || true

allure-down: ## Остановить Allure
	$(DOCKER_COMPOSE) --profile test down