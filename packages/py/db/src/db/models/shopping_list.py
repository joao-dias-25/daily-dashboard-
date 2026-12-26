"""Shopping list item model."""

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class ShoppingListItem(SQLModel, table=True):
    __tablename__ = "shopping_list_items"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=255)
    quantity: str = Field(default="1", max_length=50)
    category: str = Field(default="other", max_length=50)
    is_completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
