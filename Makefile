.PHONY: venv install runserver spa-install spa-dev spa-build dev docker-up docker-down

VENV_DIR=.venv
PYTHON=$(VENV_DIR)/bin/python3
PIP=$(VENV_DIR)/bin/pip

venv:
	python3 -m venv $(VENV_DIR)

install: venv
	$(PIP) install -r requirements.txt

runserver:
	$(PYTHON) -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000

spa-install:
	cd project && npm install

spa-dev:
	cd project && npm run dev

spa-build:
	cd project && npm run build

dev:
	$(PYTHON) -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000 & cd project && npm run dev

docker-up:
	docker compose up --build

docker-down:
	docker compose down
