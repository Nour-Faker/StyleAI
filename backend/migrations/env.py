from alembic import context

from app.db import models  # noqa: F401  (registers the tables on Base.metadata)
from app.db.database import Base, engine

if context.is_offline_mode():
    raise SystemExit("Offline migrations are not supported.")

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata, render_as_batch=True)
    with context.begin_transaction():
        context.run_migrations()
