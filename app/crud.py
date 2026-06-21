from sqlmodel import select, func, desc, asc
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List, Optional
from app.models import Item, ItemCreate, ItemUpdate


async def create_item(session: AsyncSession, item_data: ItemCreate) -> Item:
    item = Item.model_validate(item_data)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item


async def get_item(session: AsyncSession, item_id: int) -> Optional[Item] | None:
    return await session.get(Item, item_id)


async def get_items(
    session: AsyncSession,
    owner_id: int | None = None,
    search: Optional[str] | None = None,
    sort_by: List[str] = "id",
    sort_order: str = "asc",
    skip: int = 0,
    limit: int = 100
) -> tuple[list[Item], int]:

    query = select(Item)
    count_query = select(func.count()).select_from(Item)

    if owner_id is not None:
        query = query.where(Item.owner_id == owner_id)
        count_query = count_query.where(Item.owner_id == owner_id)

    if search:
        query = query.where(Item.title.contains(search))
        count_query = count_query.where(Item.title.contains(search))

    order_field = getattr(Item, sort_by, Item.id)
    if sort_order == "desc":
        query = query.order_by(desc(order_field))
    else:
        query = query.order_by(asc(order_field))

    query = query.offset(skip).limit(limit)

    total_result = await session.execute(count_query)
    total = total_result.scalar_one()

    items_result = await session.execute(query)
    items = items_result.scalars().all()

    return list(items), total


async def update_item(session: AsyncSession, item: Item, item_data: ItemUpdate) -> Optional[Item]:
    item_data_dict = item_data.model_dump(exclude_unset=True)

    for key, value in item_data_dict.items():
        setattr(item, key, value)

    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item


async def delete_item(session: AsyncSession, item: Item) -> None:
    await session.delete(item)
    await session.commit()
