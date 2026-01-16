# Game Store System

Minimal desktop game store built with Poetry, PySide6 and SQLite.

Quick start

1. Install dependencies with Poetry:

```powershell
poetry install
```

2. Run the app:

```powershell
poetry run game-store
```

What changed (UI)

- Minimalist dark UI with improved spacing and readability.
- Store view now shows the available games on the left and the selected game's details on the right (side-by-side layout).
- Search bar in the Store header — searches title, developer, publisher, genres and description.
- Pagination in the Store (default 20 games per page). Changing page issues a new SQL query.
- Library view uses the same side-by-side layout and shows a game count.
- Improved Creator page form layout and input handling.
- Monospace SQL viewer falls back to `Consolas` then `Courier New` if missing.

Notes on fonts

- The app will attempt to use `Consolas` for the SQL/debug viewer. If `Consolas` is not available on the system it will automatically fall back to `Courier New`. The code gracefully handles missing fonts; no manual install is required.

Developer tools

- Format code: `poetry run black .`
- Sort imports: `poetry run isort .`
- Lint (ruff): `poetry run ruff check .`
- Type check: `poetry run mypy src`
- Run tests: `poetry run pytest -q`
- Install pre-commit hooks: `poetry run pre-commit install`

Dataset

1. Download the Steam dataset CSV (e.g. `steam_games.csv`) and place it at `data/steam_games.csv` or pass the path to the loader.

2. Install `pandas` (already referenced in `pyproject.toml`) and run the loader:

```powershell
poetry run python scripts/load_steam_dataset.py data/steam_games.csv
```

This will insert games into the local SQLite database (skipping/updating existing entries where possible).

Creator (My Games)

- Open the app and log in as a creator user. Use the `Creator` page to add games or edit games you own. The Creator page lists your created games and allows updating by Game ID.

Files of interest:

- [src/game_store/main.py](src/game_store/main.py)
- [src/game_store/db/core.py](src/game_store/db/core.py)
- [src/game_store/models/schemas.py](src/game_store/models/schemas.py)
- [src/game_store/gui](src/game_store/gui)
- [src/game_store/auth/core.py](src/game_store/auth/core.py)
- [scripts/load_steam_dataset.py](scripts/load_steam_dataset.py)
