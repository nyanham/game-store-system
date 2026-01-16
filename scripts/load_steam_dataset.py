"""Load Steam games CSV into the local SQLite database.

Usage:
    python scripts/load_steam_dataset.py [/path/to/steam_games.csv]

If no path provided, the script will auto-download the Kaggle dataset
(jypenpen54534/steam-games-dataset-2021-2025-65k) via kagglehub.

The CSV is expected to contain columns including: appid, name, release_date, price, genres, categories, developer, publisher, recommendations
"""
import sys
import os
import glob
from typing import Optional

try:
    import pandas as pd
except Exception:
    raise SystemExit("pandas is required. Install with `pip install pandas`.")

try:
    import kagglehub
except Exception:
    kagglehub = None  # type: ignore

from game_store.db.core import SessionLocal, Game

KAGGLE_DATASET = "jypenpen54534/steam-games-dataset-2021-2025-65k"


def parse_price(price_val: Optional[object]) -> int:
    """Parse a numeric price (string or float) and return cents as int."""
    if price_val is None or (isinstance(price_val, float) and pd.isna(price_val)):
        return 0
    try:
        s = str(price_val).strip()
        if s == "":
            return 0
        # Remove $
        if s.startswith("$"):
            s = s[1:]
        f = float(s)
        return int(round(f * 100))
    except Exception:
        return 0


def load_csv(path: str):
    if not os.path.exists(path):
        raise FileNotFoundError(f"CSV not found: {path}")
    df = pd.read_csv(path)
    # normalize expected column names
    col_map = {"name": "title", "price": "price", "appid": "appid"}
    df.rename(columns={k: v for k, v in col_map.items() if k in df.columns}, inplace=True)

    db = SessionLocal()
    inserted = 0
    updated = 0
    try:
        for _, row in df.iterrows():
            appid = int(row["appid"]) if "appid" in row and not pd.isna(row["appid"]) else None
            title = str(row.get("title") or row.get("name") or "Untitled").strip()
            release_date = str(row.get("release_date") or "").strip()
            price_cents = parse_price(row.get("price"))
            genres = str(row.get("genres") or "").strip()
            categories = str(row.get("categories") or "").strip()
            developer = str(row.get("developer") or "").strip()
            publisher = str(row.get("publisher") or "").strip()
            recommendations = int(row.get("recommendations") if ("recommendations" in row and not pd.isna(row.get("recommendations"))) else 0)

            # If appid provided, try update by appid, otherwise skip duplicates by title
            existing = None
            if appid:
                existing = db.query(Game).filter(Game.appid == appid).first()
            if not existing:
                # try by title
                existing = db.query(Game).filter(Game.title == title).first()

            if existing:
                # update fields
                existing.appid = appid or existing.appid
                existing.description = existing.description or ""
                existing.release_date = release_date or existing.release_date
                existing.price_cents = price_cents or existing.price_cents
                existing.genres = genres or existing.genres
                existing.categories = categories or existing.categories
                existing.developer = developer or existing.developer
                existing.publisher = publisher or existing.publisher
                existing.recommendations = recommendations or existing.recommendations
                updated += 1
            else:
                g = Game(
                    appid=appid,
                    title=title,
                    description="",
                    release_date=release_date,
                    price_cents=price_cents,
                    genres=genres,
                    categories=categories,
                    developer=developer,
                    publisher=publisher,
                    recommendations=recommendations,
                )
                db.add(g)
                inserted += 1
        db.commit()
    finally:
        db.close()

    print(f"Inserted: {inserted}, Updated: {updated}")


def download_dataset() -> str:
    """Download Steam dataset via kagglehub and return path to CSV file."""
    if kagglehub is None:
        raise SystemExit("kagglehub is required for auto-download. Install with `pip install kagglehub`.")
    print(f"Downloading dataset {KAGGLE_DATASET} via kagglehub...")
    dataset_path = kagglehub.dataset_download(KAGGLE_DATASET)
    print(f"Dataset downloaded to: {dataset_path}")
    # Find the CSV file(s) in the downloaded folder
    csv_files = glob.glob(os.path.join(dataset_path, "*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {dataset_path}")
    # Use the first CSV found (or the largest one if multiple)
    csv_files.sort(key=lambda f: os.path.getsize(f), reverse=True)
    return csv_files[0]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        csv_path = sys.argv[1]
    else:
        csv_path = download_dataset()
    load_csv(csv_path)
