from fastapi import APIRouter, Depends, HTTPException, status, Header, Query
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List
from sqlmodel import Session
from app.database import get_session
from app import crud
from app.models import ItemRead, ItemCreate, ItemUpdate, ItemPaginationResponse


router = APIRouter()


def verify_owner(item_owner_id: int, current_user_id: int):
    if item_owner_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Ви не є власником цього об'єкта"
        )


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create(item: ItemCreate, session: AsyncSession = Depends(get_session)) -> ItemRead:
    return await crud.create_item(session, item)


@router.get("/", response_model=ItemPaginationResponse)
async def list_items(
    owner_id: int | None = Query(None, description="Фільтр по ID власника"),
    search: str | None = Query(None, description="Пошук по назві"),
    sort_by: str = Query("id", regex="^(id|title|price)$"),
    sort_order: str = Query("asc", regex="^(asc|desc)$"),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    session: AsyncSession = Depends(get_session)
):

    items, total = await crud.get_items(
        session, owner_id=owner_id, search=search,
        sort_by=sort_by, sort_order=sort_order, skip=skip, limit=limit
    )

    return {"items": items, "total": total, "skip": skip, "limit": limit}


@router.get("/{item_id}")
async def read_item(item_id: int, session: AsyncSession = Depends(get_session)) -> ItemRead:
    item = await crud.get_item(session, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return item


@router.put("/{item_id}")
async def update_item_endpoint(
    item_id: int,
    item_update: ItemUpdate,
    x_user_id: int = Header(..., description="ID поточного користувача"),
    session: AsyncSession = Depends(get_session)
):

    item = await crud.get_item(session, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    verify_owner(item.owner_id, x_user_id)

    return await crud.update_item(session, item, item_update)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item_endpoint(
    item_id: int,
    x_user_id: int = Header(..., description="ID поточного користувача"),
    session: AsyncSession = Depends(get_session)
) -> None:

    item = await crud.get_item(session, item_id)

    verify_owner(item.owner_id, x_user_id)

    await crud.delete_item(session, item)

    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    return None
