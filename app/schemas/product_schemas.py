from typing import Annotated, Optional, Union
from pydantic import BaseModel, HttpUrl, Field

NonNegativeInt = Annotated[int, Field(ge=0)]

class ProductCreateIn(BaseModel):
    type: str = Field(..., max_length=255)
    size: str = Field(..., max_length=255)
    color: str = Field(..., max_length=255)
    description: Optional[str] = None
    img_url: Optional[Union[HttpUrl, str]] = None
    price: NonNegativeInt = Field(..., description="Цена товара в минимальных денежных единицах")

class ProductUpdateIn(BaseModel):
    type: Optional[str] = Field(default=None, max_length=255)
    size: Optional[str] = Field(default=None, max_length=255)
    color: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = None
    img_url: Optional[Union[HttpUrl, str]] = None
    price: Optional[NonNegativeInt] = Field(default=None, description="Цена товара в минимальных денежных единицах")

class ProductMini(BaseModel):
    id: int
    type: str
    size: str
    color: str
    img_url: Optional[str] = None
    price: NonNegativeInt

    class Config:
        from_attributes = True
        orm_mode = True

class ProductOut(BaseModel):
    id: int
    type: str
    size: str
    color: str
    description: Optional[str] = None
    img_url: Optional[Union[HttpUrl, str]] = None
    qr_id: Optional[int] = None
    price: NonNegativeInt
    activation_code: Optional[str] = None
    claimed_by_user_id: Optional[int] = None

    @property
    def is_claimed(self) -> bool:
        return self.claimed_by_user_id is not None

    class Config:
        from_attributes = True
        orm_mode = True


class ProductActivationOut(BaseModel):
    """Публичный ответ при сканировании QR-кода футболки."""
    id: int
    type: str
    size: str
    color: str
    description: Optional[str] = None
    img_url: Optional[str] = None
    activation_code: str
    is_claimed: bool
    claimed_by_user_id: Optional[int] = None
    owner_username: Optional[str] = None
    owner_avatar: Optional[str] = None

    class Config:
        from_attributes = True
        orm_mode = True


class MyProductOut(BaseModel):
    """Футболка в профиле пользователя."""
    id: int
    type: str
    size: str
    color: str
    description: Optional[str] = None
    img_url: Optional[str] = None
    activation_code: Optional[str] = None
    claimed_at: Optional[str] = None

    class Config:
        from_attributes = True
        orm_mode = True