from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1 import auth, game, ai
from app.core.database import get_db

app = FastAPI(title="Chess AI Backend", version="0.1.0")


@app.get("/")
async def root():
    return {"message": "Hello Chess AI!"}


@app.get("/ping-db")
async def ping_db(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "ok", "message": "Database connection successful"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


app.include_router(auth.router, tags=["Auth"])
app.include_router(game.router, tags=["Game"])
app.include_router(ai.router, tags=["AI"])
