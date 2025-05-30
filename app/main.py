from fastapi import FastAPI

from app.api.data.routes import router as data_router
from app.api.user.routes import router as user_router

app = FastAPI()

app.include_router(user_router, prefix="/user")
app.include_router(data_router, prefix="/data")


@app.get("/")
async def root():
    return {"message": "Hello World"}
