# Game Store System

Minimal game store desktop app scaffold using Poetry, Pydantic, PySide6 and SQLite.

Quick start

1. Install dependencies with Poetry:

```powershell
poetry install
```

2. Run the app:

```powershell
poetry run game-store
```

Developer tools

- Format code: `poetry run black .`
- Sort imports: `poetry run isort .`
- Lint (ruff): `poetry run ruff check .`
- Type check: `poetry run mypy src`
- Run tests: `poetry run pytest -q`
- Install pre-commit hooks: `poetry run pre-commit install`

Files of interest:

- [src/game_store/main.py](src/game_store/main.py)
- [src/game_store/db.py](src/game_store/db.py)
- [src/game_store/models.py](src/game_store/models.py)
- [src/game_store/gui.py](src/game_store/gui.py)
- [src/game_store/auth.py](src/game_store/auth.py)
