"""Dashboard API router for shopping list, tasks, weather, stocks, calendar and news."""

from datetime import datetime, timedelta
from typing import Any, AsyncGenerator, Optional

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from db.engine import get_session_maker
from db.models.shopping_list import ShoppingListItem
from db.models.task import Task

router = APIRouter()


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Get a database session."""
    async with get_session_maker()() as session:
        yield session


# ==================== Pydantic Models ====================

class ShoppingListItemCreate(BaseModel):
    name: str
    quantity: str = "1"
    category: str = "other"


class ShoppingListItemUpdate(BaseModel):
    name: Optional[str] = None
    quantity: Optional[str] = None
    category: Optional[str] = None
    is_completed: Optional[bool] = None


class ShoppingListItemResponse(BaseModel):
    id: int
    name: str
    quantity: str
    category: str
    is_completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: str = "medium"
    due_date: Optional[datetime] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    is_completed: Optional[bool] = None
    due_date: Optional[datetime] = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    priority: str
    is_completed: bool
    due_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class WeatherResponse(BaseModel):
    location: str
    temperature: float
    feels_like: float
    humidity: int
    wind_speed: float
    description: str
    icon: str


class StockResponse(BaseModel):
    symbol: str
    name: str
    price: float
    change_percent: float
    currency: str


class CalendarEvent(BaseModel):
    id: str
    title: str
    start: datetime
    end: datetime
    description: Optional[str] = None
    location: Optional[str] = None


class NewsArticle(BaseModel):
    id: str
    title: str
    summary: str
    source: str
    url: str
    published_at: datetime


# ==================== Shopping List Endpoints ====================

@router.get("/shopping-list", response_model=list[ShoppingListItemResponse])
async def get_shopping_list(session: AsyncSession = Depends(get_session)):
    """Get all shopping list items."""
    statement = select(ShoppingListItem).order_by(ShoppingListItem.created_at.desc())
    result = await session.execute(statement)
    items = result.scalars().all()
    return items


@router.post("/shopping-list", response_model=ShoppingListItemResponse, status_code=201)
async def create_shopping_list_item(
    item: ShoppingListItemCreate,
    session: AsyncSession = Depends(get_session),
):
    """Add a new item to the shopping list."""
    db_item = ShoppingListItem(
        name=item.name,
        quantity=item.quantity,
        category=item.category,
    )
    session.add(db_item)
    await session.commit()
    await session.refresh(db_item)
    return db_item


@router.put("/shopping-list/{item_id}", response_model=ShoppingListItemResponse)
async def update_shopping_list_item(
    item_id: int,
    item_update: ShoppingListItemUpdate,
    session: AsyncSession = Depends(get_session),
):
    """Update a shopping list item."""
    db_item = await session.get(ShoppingListItem, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")

    update_data = item_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_item, key, value)
    db_item.updated_at = datetime.utcnow()

    session.add(db_item)
    await session.commit()
    await session.refresh(db_item)
    return db_item


@router.delete("/shopping-list/{item_id}", status_code=204)
async def delete_shopping_list_item(
    item_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Delete a shopping list item."""
    db_item = await session.get(ShoppingListItem, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")

    await session.delete(db_item)
    await session.commit()


# ==================== Tasks Endpoints ====================

@router.get("/tasks", response_model=list[TaskResponse])
async def get_tasks(session: AsyncSession = Depends(get_session)):
    """Get all tasks."""
    statement = select(Task).order_by(Task.is_completed, Task.due_date, Task.created_at.desc())
    result = await session.execute(statement)
    tasks = result.scalars().all()
    return tasks


@router.post("/tasks", response_model=TaskResponse, status_code=201)
async def create_task(
    task: TaskCreate,
    session: AsyncSession = Depends(get_session),
):
    """Create a new task."""
    db_task = Task(
        title=task.title,
        description=task.description,
        priority=task.priority,
        due_date=task.due_date,
    )
    session.add(db_task)
    await session.commit()
    await session.refresh(db_task)
    return db_task


@router.put("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_update: TaskUpdate,
    session: AsyncSession = Depends(get_session),
):
    """Update a task."""
    db_task = await session.get(Task, task_id)
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_task, key, value)
    db_task.updated_at = datetime.utcnow()

    session.add(db_task)
    await session.commit()
    await session.refresh(db_task)
    return db_task


@router.delete("/tasks/{task_id}", status_code=204)
async def delete_task(
    task_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Delete a task."""
    db_task = await session.get(Task, task_id)
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    await session.delete(db_task)
    await session.commit()


# ==================== Weather Endpoint ====================

@router.get("/weather", response_model=WeatherResponse)
async def get_weather():
    """Get current weather for Porto, Portugal using Open-Meteo API."""
    latitude = 41.1496
    longitude = -8.6109

    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitude}&longitude={longitude}"
        f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m"
        f"&timezone=Europe/Lisbon"
    )

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, timeout=10.0)
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPError as e:
            raise HTTPException(status_code=503, detail=f"Weather service unavailable: {str(e)}")

    current = data.get("current", {})
    weather_code = current.get("weather_code", 0)

    weather_map = {
        0: ("Clear sky", "☀️"),
        1: ("Mainly clear", "🌤️"),
        2: ("Partly cloudy", "⛅"),
        3: ("Overcast", "☁️"),
        45: ("Fog", "🌫️"),
        48: ("Depositing rime fog", "🌫️"),
        51: ("Light drizzle", "🌦️"),
        53: ("Moderate drizzle", "🌦️"),
        55: ("Dense drizzle", "🌧️"),
        61: ("Slight rain", "🌧️"),
        63: ("Moderate rain", "🌧️"),
        65: ("Heavy rain", "🌧️"),
        71: ("Slight snow", "🌨️"),
        73: ("Moderate snow", "🌨️"),
        75: ("Heavy snow", "🌨️"),
        80: ("Slight rain showers", "🌦️"),
        81: ("Moderate rain showers", "🌧️"),
        82: ("Violent rain showers", "⛈️"),
        95: ("Thunderstorm", "⛈️"),
        96: ("Thunderstorm with slight hail", "⛈️"),
        99: ("Thunderstorm with heavy hail", "⛈️"),
    }

    description, icon = weather_map.get(weather_code, ("Unknown", "🌡️"))

    return WeatherResponse(
        location="Porto, Portugal",
        temperature=current.get("temperature_2m", 0),
        feels_like=current.get("apparent_temperature", 0),
        humidity=current.get("relative_humidity_2m", 0),
        wind_speed=current.get("wind_speed_10m", 0),
        description=description,
        icon=icon,
    )


# ==================== Stocks Endpoints ====================

@router.get("/stocks", response_model=list[StockResponse])
async def get_stocks():
    """Get Bitcoin and S&P 500 prices."""
    stocks = []

    # Bitcoin via CoinGecko
    try:
        async with httpx.AsyncClient() as client:
            btc_response = await client.get(
                "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true",
                timeout=10.0,
            )
            btc_response.raise_for_status()
            btc_data = btc_response.json()
            btc = btc_data.get("bitcoin", {})
            stocks.append(StockResponse(
                symbol="BTC",
                name="Bitcoin",
                price=btc.get("usd", 0),
                change_percent=btc.get("usd_24h_change", 0),
                currency="USD",
            ))
    except httpx.HTTPError:
        stocks.append(StockResponse(
            symbol="BTC",
            name="Bitcoin",
            price=0,
            change_percent=0,
            currency="USD",
        ))

    # S&P 500 via stooq CSV
    try:
        async with httpx.AsyncClient() as client:
            sp_response = await client.get(
                "https://stooq.com/q/l/?s=%5Espx&f=sd2t2c&e=csv",
                timeout=10.0,
            )
            sp_response.raise_for_status()
            lines = sp_response.text.strip().split("\n")
            if len(lines) >= 2:
                # CSV format: Symbol,Date,Time,Open,High,Low,Close,Volume
                values = lines[1].split(",")
                if len(values) >= 7:
                    close_price = float(values[6])
                    stocks.append(StockResponse(
                        symbol="SPX",
                        name="S&P 500",
                        price=close_price,
                        change_percent=0,
                        currency="USD",
                    ))
                else:
                    stocks.append(StockResponse(
                        symbol="SPX",
                        name="S&P 500",
                        price=0,
                        change_percent=0,
                        currency="USD",
                    ))
            else:
                stocks.append(StockResponse(
                    symbol="SPX",
                    name="S&P 500",
                    price=0,
                    change_percent=0,
                    currency="USD",
                ))
    except (httpx.HTTPError, ValueError, IndexError):
        stocks.append(StockResponse(
            symbol="SPX",
            name="S&P 500",
            price=0,
            change_percent=0,
            currency="USD",
        ))

    return stocks


# ==================== Calendar Endpoint ====================

@router.get("/calendar", response_model=list[CalendarEvent])
async def get_calendar_events():
    """Get calendar events for the next 7 days."""
    today = datetime.utcnow()
    events = [
        CalendarEvent(
            id="1",
            title="Team Meeting",
            start=today + timedelta(days=1, hours=2),
            end=today + timedelta(days=1, hours=3),
            description="Weekly team sync",
            location="Office",
        ),
        CalendarEvent(
            id="2",
            title="Dentist Appointment",
            start=today + timedelta(days=3, hours=5),
            end=today + timedelta(days=3, hours=6),
            description="Regular checkup",
            location="Clinic",
        ),
    ]
    return events


# ==================== News Endpoint ====================

@router.get("/news", response_model=list[NewsArticle])
async def get_news():
    """Get latest news articles."""
    today = datetime.utcnow()
    articles = [
        NewsArticle(
            id="1",
            title="Technology Trends 2025",
            summary="Exploring the latest developments in AI and technology.",
            source="Tech News",
            url="https://example.com/1",
            published_at=today - timedelta(hours=2),
        ),
        NewsArticle(
            id="2",
            title="Market Update",
            summary="Stock markets show positive movement today.",
            source="Financial Times",
            url="https://example.com/2",
            published_at=today - timedelta(hours=5),
        ),
    ]
    return articles
