import os
from game_store.db.core import init_db


def test_init_creates_db_file():
    # call init_db (creates sqlite file if not exists)
    init_db()
    base_dir = os.path.dirname(os.path.dirname(__file__))
    db_path = os.path.join(base_dir, "src", "game_store", "game_store.db")
    assert os.path.exists(db_path)
