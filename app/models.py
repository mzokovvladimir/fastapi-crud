from sqlmodel import SQLModel, Field
from typing import Optional


class Item(SQLModel, table=True):
    id: Optional[int] | None = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    description: Optional[str] | None = None
    price: float
    is_active: bool = True
    owner_id: Optional[int] = Field(index=True)


# схеми, які використовуємо для вхідних/вихідних даних
class ItemCreate(SQLModel):
    title: str
    description: Optional[str] = None
    price: float
    owner_id: Optional[int]


class ItemRead(SQLModel):
    id: int
    title: str
    description: Optional[str] | None = None
    price: float
    is_active: bool
    owner_id: Optional[int]


class ItemUpdate(SQLModel):
    title: Optional[str] | None = None
    description: Optional[str] | None = None
    price: Optional[float] | None = None
    is_active: Optional[bool] | None = None


class ItemPaginationResponse(SQLModel):
    items: list[ItemRead]
    total: int
    skip: int
    limit: int
