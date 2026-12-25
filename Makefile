.PHONY: install migrate api web demo-data test lint

install:            ## Install backend and frontend dependencies
	cd backend && uv sync
	cd frontend && npm install

migrate:            ## Create or update the database
	cd backend && uv run alembic upgrade head

api:                ## Start the API on http://localhost:8000
	cd backend && uv run uvicorn app.main:app --reload

web:                ## Start the web app on http://localhost:3000
	cd frontend && npm run dev

demo-data:          ## Fill an empty wardrobe with demo clothes
	cd backend && uv run python -m scripts.seed_demo

test:               ## Run the backend tests
	cd backend && uv run pytest

lint:               ## Check code style
	cd backend && uv run ruff check .
	cd backend && uv run ruff format --check .
	cd frontend && npm run lint
