from pydantic import BaseModel

class ItemBase(BaseModel):
    name: str
    description: str | None = None
    rarity: str | None = None
    image_url: str | None = None
    price: int | None = None

class ItemCreate(ItemBase):
    pass

class ItemUpdate(ItemBase):
    name: str | None = None  # name можно не менять, но разрешаем

class ItemResponse(ItemBase):
    id: int

    class Config:
        from_attributes = True  # Для Pydantic v2 (ранее orm_mode)