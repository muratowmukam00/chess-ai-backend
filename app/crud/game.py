from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.game import Game


class GameCRUD:
    async def create(
        self,
        db: AsyncSession,
        white_id: int | None = None,
        black_id: int | None = None,
    ) -> Game:
        game = Game(
            fen="rn1qkbnr/pppbpppp/8/3p4/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",  # стартовый FEN
            pgn="",
            white_id=white_id,
            black_id=black_id,
        )
        db.add(game)
        await db.commit()
        await db.refresh(game)
        return game

    async def get(self, db: AsyncSession, game_id: int) -> Game | None:
        result = await db.execute(select(Game).where(Game.id == game_id))
        return result.scalar_one_or_none()

    async def list(self, db: AsyncSession) -> list[Game]:
        result = await db.execute(select(Game))
        return result.scalars().all()

    async def update_state(
        self,
        db: AsyncSession,
        game_id: int,
        fen: str,
        pgn: str,
    ) -> Game | None:
        game = await self.get(db, game_id)
        if not game:
            return None
        game.fen = fen
        game.pgn = pgn
        await db.commit()
        await db.refresh(game)
        return game

    async def finish(
        self,
        db: AsyncSession,
        game_id: int,
        result: str,
    ) -> Game | None:
        game = await self.get(db, game_id)
        if not game:
            return None
        game.result = result
        game.finished_at = datetime.now(UTC)
        await db.commit()
        await db.refresh(game)
        return game


game_crud = GameCRUD()
