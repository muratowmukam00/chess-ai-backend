from fastapi import APIRouter

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
async def login():
    # TODO: implement login logic
    pass


@router.post("/signup")
async def signup():
    # TODO: implement signup logic
    pass
