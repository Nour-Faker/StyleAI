# StyleAI

Your wardrobe, today's weather, one outfit.

Photograph your clothes and StyleAI recognizes each piece. Every day it picks an outfit that suits
the weather and the occasion, and explains why it works. The interface is in French.

The AI is free and runs on your own computer: no API key, no account.

![Today's outfit](docs/images/today.png)

| Wardrobe | Stylist |
|---|---|
| ![Wardrobe](docs/images/wardrobe.png) | ![Stylist chat](docs/images/chat.png) |

*Screenshots use the bundled demo clothes and sample stylist text.*

## Features

- **Outfit of the day** for five occasions. Like it, wear it, or ask for another one. Clothes you
  wore this week come up less often.
- **Automatic tagging** of type, style and colors from a photo. The model runs on your computer.
- **Easy corrections** when a tag is wrong.
- **Stylist chat** that knows your wardrobe and the weather in your city.
- **Private**: your photos, wardrobe and conversations stay on your computer.

## Getting started

You need [uv](https://docs.astral.sh/uv/), [Node.js](https://nodejs.org) 20.9 or later, and
[Ollama](https://ollama.com/download).

**1. Get the project**

```bash
git clone https://github.com/Nour-Faker/styleai.git
cd styleai
```

**2. Stylist model** (about 3 GB), with Ollama running:

```bash
ollama pull ministral-3:3b
```

Without it you still get outfits, just no explanations or chat.

**3. Backend**

```bash
cd backend
uv sync
cp .env.example .env
uv run alembic upgrade head     # creates the database
uv run uvicorn app.main:app --reload
```

**4. Frontend**, in a second terminal, from the project folder:

```bash
cd frontend
npm install
npm run dev
```

These commands work in PowerShell, macOS and Linux terminals.

Open <http://localhost:3000>. The recognition model (about 600 MB) downloads the first time the
backend starts; uploads wait for it.

### Try it without your own photos

Before starting the backend, fill the empty wardrobe with demo clothes (from `backend/`):

```bash
uv run python -m scripts.seed_demo
```

It refuses to run if the wardrobe already has clothes. To keep demo clothes separate from yours, set
another `DATABASE_URL` and `UPLOAD_DIR` in `.env` before creating the database.

## Configuration

Settings come from `backend/.env`; [.env.example](backend/.env.example) lists them all. The main ones:

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_MODEL` | `ministral-3:3b` | Model for explanations and chat; any Ollama chat model works |
| `OLLAMA_URL` | `http://localhost:11434` | Where Ollama runs |
| `DATABASE_URL` | `sqlite:///./styleai.db` | SQLite, or Postgres through `docker compose up -d` |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | Addresses the web app may be served from |

If the API is not on `http://localhost:8000`, set `NEXT_PUBLIC_API_URL` in `frontend/.env.local`.

## API

Interactive documentation is at <http://localhost:8000/docs> while the backend runs.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/recommendations/today?occasion=work` | Today's outfit |
| `POST` | `/recommendations/{id}/feedback` | `like`, `skip` or `worn_today` |
| `GET` | `/recommendations/history` | Liked and worn outfits |
| `GET` | `/wardrobe` | All clothes |
| `POST` | `/wardrobe/upload` | Add a garment from a photo |
| `GET` | `/wardrobe/options` | Values accepted for corrections |
| `GET` `PATCH` `DELETE` | `/wardrobe/{id}` | Read, correct or remove a garment |
| `GET` `PUT` | `/profile` | City and its weather |
| `POST` | `/chat` | Ask the stylist |
| `GET` | `/health` | Server status |

## Project structure

```
backend/
  app/
    api/routes/      HTTP endpoints
    services/        Outfit scoring, recommendations, wardrobe, weather, images
    ai/              Garment recognition, colors, stylist
    core/            Settings, clothing catalog, French names
    db/              Database models and session
    schemas/         Request and response formats
  migrations/        Database migrations
  scripts/           Demo data, re-tagging
  tests/             Backend tests
frontend/            Next.js web app
  app/               Pages: today, wardrobe, chat
  components/        Interface pieces
  lib/               API client and French labels
docs/                How it works, and why
```

- [docs/architecture.md](docs/architecture.md): how each part works, how outfits are chosen, and the
  design decisions.
- [docs/tools.md](docs/tools.md): every tool, why it was chosen, and what else was considered.

## Development

```bash
# in backend/
uv run pytest                                  # no network or Ollama needed
uv run ruff check . && uv run ruff format .

# in frontend/
npm run lint && npm run build
```

`make` has shortcuts for all of these. After changing the detection code, run
`uv run python -m scripts.retag` in `backend/` to analyze existing photos again; it replaces manual corrections.

## Troubleshooting

| Problem | Fix |
|---|---|
| The first photo upload takes minutes | The recognition model (about 600 MB) is downloading. This happens once. |
| "Le styliste est indisponible", or no explanation | Check that Ollama is running and that `ollama list` shows `ministral-3:3b`. |
| The page can't reach the server | Start the backend first. It must be on port 8000, or set `NEXT_PUBLIC_API_URL`. |
| `no such table` | Run `uv run alembic upgrade head` in `backend/`. |

## Limits

- **One user, no login.** Anyone who can reach the API can see and change the wardrobe, so keep it on
  your own computer. `get_current_user_id` in `backend/app/api/deps.py` is where accounts would plug in.
- **Recognition makes mistakes.** In a check on about 1,800 photos it named the right type for roughly
  3 in 4. Busy backgrounds and several clothes in one photo make it harder.
- **The stylist is a small model.** It is less subtle than large online ones and can make mistakes.
- **What leaves your computer:** only your city, sent to Open-Meteo for the weather.

## Author

**Nour Faker**, CS student, Tunisia 🇹🇳. Built as a learning project to explore AI and full-stack web
development.

## License

MIT: free to use and modify.
