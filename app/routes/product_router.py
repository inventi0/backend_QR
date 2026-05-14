import os
import qrcode
from io import BytesIO
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.models import Product, User
from app.routes.dependecies import current_user, current_superuser
from app.schemas.product_schemas import (
    MyProductOut,
    ProductActivationOut,
    ProductOut,
    ProductUpdateIn,
)
from app.helpers.product_helpers import (
    list_products,
    get_product_by_id,
    create_product,
    update_product_meta,
    replace_product_image,
    delete_product,
)
from app.s3.s3 import S3Client

from app.error.handler import handle_error
from app.logging_config import app_logger

products_router = APIRouter(prefix="/products", tags=["products"])

s3_client = S3Client(
    access_key=os.getenv("S3_ACCESS_KEY"),
    secret_key=os.getenv("S3_SECRET_KEY"),
    endpoint_url=os.getenv("S3_ENDPOINT_URL"),
    bucket_name=os.getenv("S3_BUCKET_NAME"),
)


@products_router.get("/", response_model=List[ProductOut])
async def products_list(
    type: Optional[str] = Query(default=None, description="Фильтр по типу (например, 'Футболка')"),
    size: Optional[str] = Query(default=None, description="Фильтр по размеру (например, 'M')"),
    color: Optional[str] = Query(default=None, description="Фильтр по цвету (например, 'Белый')"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        rows = await list_products(
            db,
            type_filter=type,
            size_filter=size,
            color_filter=color,
            limit=limit,
            offset=offset,
        )
        return rows
    except Exception as e:
        raise handle_error(e, app_logger, "products_list")


@products_router.get("/{product_id}", response_model=ProductOut)
async def product_get(
    product_id: int,
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        product = await get_product_by_id(db, product_id)
        return product
    except Exception as e:
        raise handle_error(e, app_logger, "product_get")


@products_router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
async def product_create(
    p_type: str = Form(..., description="Тип продукта, например 'Футболка'"),
    size: str = Form(..., description="Размер, например 'M'"),
    color: str = Form(..., description="Цвет, например 'Белый'"),
    description: Optional[str] = Form(default=None),
    price: int = Form(..., ge=0, description="Цена в минимальных денежных единицах"),  # <--- НОВОЕ
    image: UploadFile = File(...),
    user: User = Depends(current_superuser),
    db: AsyncSession = Depends(get_db),
):
    try:
        product = await create_product(
            db=db,
            s3=s3_client,
            requester=user,
            p_type=p_type,
            size=size,
            color=color,
            description=description,
            image_file=image,
            price=price,  # <--- передаем цену в хелпер
        )
        return product
    except Exception as e:
        raise handle_error(e, app_logger, "product_create")


@products_router.patch("/{product_id}", response_model=ProductOut)
async def product_update_meta_route(
    product_id: int,
    payload: ProductUpdateIn,  # поддерживает опциональный price
    user: User = Depends(current_superuser),
    db: AsyncSession = Depends(get_db),
):
    try:
        product = await update_product_meta(
            db=db,
            requester=user,
            product_id=product_id,
            p_type=payload.type,
            size=payload.size,
            color=payload.color,
            description=payload.description,
            price=payload.price,  # <--- НОВОЕ
        )
        return product
    except Exception as e:
        raise handle_error(e, app_logger, "product_update_meta")


@products_router.patch("/{product_id}/image", response_model=ProductOut)
async def product_update_image(
    product_id: int,
    image: UploadFile = File(...),
    user: User = Depends(current_superuser),
    db: AsyncSession = Depends(get_db),
):
    try:
        product = await replace_product_image(
            db=db,
            s3=s3_client,
            requester=user,
            product_id=product_id,
            new_image_file=image,
        )
        return product
    except Exception as e:
        raise handle_error(e, app_logger, "product_update_image")


@products_router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def product_delete(
    product_id: int,
    user: User = Depends(current_superuser),
    db: AsyncSession = Depends(get_db),
):
    try:
        await delete_product(db=db, requester=user, product_id=product_id)
        return
    except Exception as e:
        raise handle_error(e, app_logger, "product_delete")


# ─── QR generation for physical products ─────────────────────────────────────


@products_router.post("/{product_id}/generate-qr")
async def generate_product_qr_code(
    product_id: int,
    base_url: Optional[str] = Query(default=None, description="Origin фронтенда, например http://192.168.0.100:5173"),
    user: User = Depends(current_superuser),
    db: AsyncSession = Depends(get_db),
):
    """
    Генерирует PNG с QR-кодом для физической футболки.
    QR ведёт на /activate/{activation_code} — страницу привязки к профилю.
    base_url передаётся с фронта (window.location.origin), чтобы QR работал
    в любой среде: localhost, IP в локалке, продакшн-домен.
    Возвращает PNG напрямую (для показа и печати в админке).
    """
    try:
        product = await get_product_by_id(db, product_id)

        resolved_base = (
            base_url.rstrip("/")
            if base_url
            else os.getenv("PUBLIC_FRONTEND_BASE_URL", "").rstrip("/")
        )
        activate_url = f"{resolved_base}/activate/{product.activation_code}"

        qr_obj = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr_obj.add_data(activate_url)
        qr_obj.make(fit=True)
        img = qr_obj.make_image(fill_color="black", back_color="white").convert("RGB")

        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)

        return StreamingResponse(
            buf,
            media_type="image/png",
            headers={
                "Content-Disposition": f"inline; filename=qr_product_{product_id}.png",
                "X-Activation-Code": product.activation_code,
                "X-Activate-URL": activate_url,
            },
        )
    except Exception as e:
        raise handle_error(e, app_logger, "generate_product_qr_code")


# ─── Activation / Claim endpoints ────────────────────────────────────────────


@products_router.get("/activate/{code}", response_model=ProductActivationOut)
async def get_product_by_activation_code(
    code: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Публичный эндпоинт. Вызывается при первом и последующих сканированиях QR.
    Возвращает инфо о футболке + статус привязки (и данные владельца, если привязана).
    """
    try:
        product: Product | None = await db.scalar(
            select(Product).where(Product.activation_code == code)
        )
        if not product:
            raise HTTPException(status_code=404, detail="Футболка с таким кодом не найдена")

        owner_username: str | None = None
        owner_avatar: str | None = None
        if product.claimed_by:
            owner_username = product.claimed_by.username
            owner_avatar = product.claimed_by.img_url

        return ProductActivationOut(
            id=product.id,
            type=product.type,
            size=product.size,
            color=product.color,
            description=product.description,
            img_url=product.img_url,
            activation_code=product.activation_code,
            is_claimed=product.claimed_by_user_id is not None,
            claimed_by_user_id=product.claimed_by_user_id,
            owner_username=owner_username,
            owner_avatar=owner_avatar,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise handle_error(e, app_logger, "get_product_by_activation_code")


@products_router.post(
    "/activate/{code}/claim",
    response_model=ProductActivationOut,
    status_code=status.HTTP_200_OK,
)
async def claim_product(
    code: str,
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Привязывает физическую футболку к профилю авторизованного пользователя.
    Можно вызвать только один раз — повторная попытка вернёт 409.
    """
    try:
        product: Product | None = await db.scalar(
            select(Product).where(Product.activation_code == code)
        )
        if not product:
            raise HTTPException(status_code=404, detail="Футболка с таким кодом не найдена")
        if product.claimed_by_user_id is not None:
            raise HTTPException(status_code=409, detail="Эта футболка уже привязана к другому профилю")

        product.claimed_by_user_id = user.id
        product.claimed_at = datetime.utcnow()
        await db.commit()
        await db.refresh(product)

        return ProductActivationOut(
            id=product.id,
            type=product.type,
            size=product.size,
            color=product.color,
            description=product.description,
            img_url=product.img_url,
            activation_code=product.activation_code,
            is_claimed=True,
            claimed_by_user_id=user.id,
            owner_username=user.username,
            owner_avatar=user.img_url,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise handle_error(e, app_logger, "claim_product")


@products_router.get("/my-products", response_model=List[MyProductOut])
async def list_my_products(
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_db),
):
    """Возвращает список футболок, привязанных к текущему пользователю."""
    try:
        rows = (
            await db.scalars(
                select(Product)
                .where(Product.claimed_by_user_id == user.id)
                .order_by(Product.claimed_at.desc())
            )
        ).all()
        return rows
    except Exception as e:
        raise handle_error(e, app_logger, "list_my_products")
