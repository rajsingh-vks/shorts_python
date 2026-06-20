# from fastapi import FastAPI

# app = FastAPI(
#     title="SocielistShort API",
#     version="1.0.0"
# )

# @app.get("/")
# async def home():
#     return {
#         "message": "SocielistShort API Running 🚀"
#     }


from fastapi import FastAPI
from app.routes.news import router as news_router

app = FastAPI(
    title="SocielistShort API"
)

app.include_router(
    news_router,
    prefix="/api/v1",
    tags=["News"]
)


@app.get("/")
async def home():
    return {
        "message": "SocielistShort API Running"
    }