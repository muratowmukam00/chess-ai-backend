# scripts/export_dataset.py
import asyncio
import json
from pathlib import Path
from app.db.base import AsyncSessionLocal
from app.db.models.game import Game
from sqlalchemy import select

# <--- вот эта переменная нужна для monkeypatch
DATASET_FILE = Path("dataset.jsonl")


async def main():
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Game))
        games = result.scalars().all()

    with DATASET_FILE.open("w", encoding="utf-8") as f:
        for g in games:
            row = {
                "id": g.id,
                "fen": g.fen,
                "pgn": g.pgn,
                "result": g.result,
                "created_at": g.created_at.isoformat(),
                "finished_at": g.finished_at.isoformat() if g.finished_at else None,
                "white_id": g.white_id,
                "black_id": g.black_id,
            }
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"✅ Экспортировано {len(games)} игр в {DATASET_FILE}")


if __name__ == "__main__":
    asyncio.run(main())
