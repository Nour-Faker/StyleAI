# Tools, and why each one

## AI

| Tool | Used for | Why this one | Considered instead |
|---|---|---|---|
| [FashionCLIP](https://huggingface.co/patrickjohncyh/fashion-clip) | Recognizing the type and style of a garment | CLIP adapted to fashion photos. It recognizes any type described in words, so adding one needs no training. Free MIT license, about 600 MB, runs without a graphics card. | Training our own model, which needs thousands of labelled photos |
| [Ollama](https://ollama.com) | Running the language model | Free, one-command install, uses the GPU automatically, works offline | Paid online APIs, which need a key and send your data away |
| [Ministral 3](https://ollama.com/library/ministral-3) 3B | Explanations and chat | From Mistral, a French company; free Apache 2.0 license; about 3 GB, so it fits a 6 GB graphics card | Larger models, too slow or too big for a laptop |
| [PyTorch](https://pytorch.org) | Running the vision model | The standard that pretrained vision models are published for | |
| [Pillow](https://python-pillow.org) | Opening photos, finding colors | Handles every photo format needed, and its fill and grouping functions cover the color step | OpenCV, much larger for the same result here |

## Backend

| Tool | Used for | Why this one | Considered instead |
|---|---|---|---|
| [FastAPI](https://fastapi.tiangolo.com) | The API | Checks requests from type hints and writes the `/docs` page by itself. Python, like the AI tools. | Flask, where both would be manual; Django, built for larger sites |
| [Pydantic](https://docs.pydantic.dev) | Validating data and settings | Part of FastAPI. Wrong data is rejected with a clear message before any code sees it. | |
| [SQLAlchemy](https://www.sqlalchemy.org) | Talking to the database | The same code runs on SQLite and Postgres, and queries are safe from SQL injection | Raw SQL |
| [Alembic](https://alembic.sqlalchemy.org) | Changing the database over time | Upgrades existing databases without losing data | Recreating the tables, which deletes everything |
| [SQLite](https://sqlite.org) | Storing data | A single file, nothing to install | Postgres, optional through Docker |
| [HTTPX](https://www.python-httpx.org) | Calling Ollama and the weather service | Clear timeouts and errors | Requests, which would do the same job; HTTPX is also what FastAPI's test client uses |
| [Open-Meteo](https://open-meteo.com) | Weather and city search | Free, no key or account | OpenWeatherMap, which needs a key |

## Frontend

| Tool | Used for | Why this one |
|---|---|---|
| [Next.js](https://nextjs.org) | The web app | Pages, build and fonts work without configuration |
| [React](https://react.dev) | The interface | The screen follows the data, which suits an app with many small states |
| [Tailwind CSS](https://tailwindcss.com) | Styling | Colors and spacing are defined once in `app/globals.css` and stay consistent |

There is no component library or state library: three pages don't need them.

## Quality

| Tool | Used for | Why this one |
|---|---|---|
| [uv](https://docs.astral.sh/uv/) | Python packages | Fast, and `uv.lock` gives everyone the same versions |
| [pytest](https://docs.pytest.org) | Backend tests | Short, readable tests. They use fake models, so they run in seconds, offline. |
| [Ruff](https://docs.astral.sh/ruff/) | Style and common mistakes | One fast tool instead of several |
| [ESLint](https://eslint.org) | Frontend mistakes | Ships with Next.js rules |

## Removed on purpose

The first version included tools that nothing used. Each one is something to install, start and
update, so they were removed:

| Tool | Meant for | When it would make sense |
|---|---|---|
| Qdrant | Finding similar clothes | Hundreds of thousands of items. For one wardrobe, comparing them directly is instant. |
| Redis and Celery | Background jobs | Many users uploading at once |
| Online language model | Explanations and chat | If writing quality matters more than cost and privacy |
