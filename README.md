# Game Store System

Minimal desktop game store built with Poetry, PySide6 and SQLite.

## Quick Start

1. Install dependencies with Poetry:

```powershell
poetry install
```

2. Run the app:

```powershell
poetry run game-store
```

## Features

### Store

- **Table view** with sortable columns (Title, Price, Developer)
- **Infinite scroll** — automatically loads more games as you scroll down
- **Advanced filters** (collapsible panel):
  - Price range sliders (min/max)
  - Release date range with calendar pickers
  - Category and genre chips with searchable dropdown
  - Minimum recommendations filter
  - Sort by title, price, developer, release date, or recommendations
- **Search** across title, developer, publisher, genres, and description
- **DB-level sorting** — sorting applies to entire dataset, not just visible items

### Library

- **Table view** with columns: Title, Developer, Release Date
- Game count display
- Quick game details on selection

### General UI

- Minimalist dark theme with improved spacing and readability
- Side-by-side layout: game list on left, details on right
- SQL query viewer showing executed queries
- Monospace font fallback (`Consolas` → `Courier New`)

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
