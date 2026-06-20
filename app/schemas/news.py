from pydantic import BaseModel
from typing import Optional

class NewsCreate(BaseModel):
    title: str
    summary: str
    category: str
    image_url: Optional[str] = None