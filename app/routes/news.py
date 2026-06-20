from fastapi import APIRouter, HTTPException
from bson import ObjectId

from app.database import news_collection
from app.schemas.news import NewsCreate

from typing import Optional
from pydantic import BaseModel

router = APIRouter()

class NewsUpdate(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    category: Optional[str] = None
    image_url: Optional[str] = None

def serialize_news(news):
    return {
        "id": str(news["_id"]),
        "title": news["title"],
        "summary": news["summary"],
        "category": news["category"],
        "image_url": news.get("image_url")
    }


# POST /api/v1/news
@router.post("/news")
async def create_news(news: NewsCreate):

    result = await news_collection.insert_one(
        news.model_dump()
    )

    created_news = await news_collection.find_one(
        {"_id": result.inserted_id}
    )

    return {
        "message": "News created successfully",
        "data": serialize_news(created_news)
    }


# GET /api/v1/news
# @router.get("/news")
# async def get_news():

#     news_list = []

#     async for news in news_collection.find():
#         news_list.append(
#             serialize_news(news)
#         )

#     return {
#         "count": len(news_list),
#         "data": news_list
#     }

@router.get("/news")
async def get_news(
    page: int = 1,
    limit: int = 10
):

    skip = (page - 1) * limit

    news_list = []

    cursor = news_collection.find() \
        .skip(skip) \
        .limit(limit)

    async for news in cursor:
        news_list.append(
            serialize_news(news)
        )

    return {
        "page": page,
        "limit": limit,
        "data": news_list
    }

# GET /api/v1/news/{id}
@router.get("/news/{news_id}")
async def get_news_by_id(news_id: str):

    if not ObjectId.is_valid(news_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid ID"
        )

    news = await news_collection.find_one(
        {"_id": ObjectId(news_id)}
    )

    if not news:
        raise HTTPException(
            status_code=404,
            detail="News not found"
        )

    return serialize_news(news)


# DELETE /api/v1/news/{id}
@router.delete("/news/{news_id}")
async def delete_news(news_id: str):

    if not ObjectId.is_valid(news_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid ID"
        )

    result = await news_collection.delete_one(
        {"_id": ObjectId(news_id)}
    )

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="News not found"
        )

    return {
        "message": "News deleted successfully"
    }

# UPDATE /api/v1/news/{id}
@router.put("/news/{news_id}")
async def update_news(news_id: str, news: NewsUpdate):

    if not ObjectId.is_valid(news_id):
        raise HTTPException(400, "Invalid ID")

    update_data = {
        k: v
        for k, v in news.model_dump().items()
        if v is not None
    }

    await news_collection.update_one(
        {"_id": ObjectId(news_id)},
        {"$set": update_data}
    )

    updated = await news_collection.find_one(
        {"_id": ObjectId(news_id)}
    )

    return serialize_news(updated)


# Search By Category - GET /api/v1/news/category/Sports

@router.get("/news/category/{category}")
async def get_news_by_category(
    category: str
):

    data = []

    async for news in news_collection.find(
        {"category": category}
    ):
        data.append(
            serialize_news(news)
        )

    return data