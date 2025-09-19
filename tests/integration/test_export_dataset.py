import json
import os
import pytest
from pathlib import Path

from app.db.base import AsyncSessionLocal, Base, engine
from app.db.models.game import Game
from app.crud.game import game_crud

DATASET_FILE = Path("dataset.jsonl")


@pytest.mark.asyncio
async def test_export_dataset(tmp_path, monkeypatch):
    # ⚡ Подготовка временного файла вместо реального dataset.jsonl
    fake_file = tmp_path / "dataset.jsonl"
    monkeypatch.setattr("scripts.export_dataset.DATASET_FILE", fake_file)
