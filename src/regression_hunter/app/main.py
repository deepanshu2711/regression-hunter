from fastapi import FastAPI
from src.regression_hunter.app.api.routes.error import error_router

app = FastAPI()

app.include_router(error_router, prefix="/api/v1/error")

@app.get("/")
async def welcome():
    return {"message":"Welcome to regression hunter api"}

