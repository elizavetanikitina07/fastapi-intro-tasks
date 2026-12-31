from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

# Временная база данных
product_list = []
product_id_counter = 1

# BEGIN
class ProductSpecifications(BaseModel):
    size: str
    color: str
    material: str


class ProductCreate(BaseModel):
    name: str
    price: float = Field(gt=0)
    specifications: ProductSpecifications


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = Field(default=None, gt=0)
    specifications: Optional[ProductSpecifications] = None


class ProductResponse(BaseModel):
    id: int
    name: str
    price: float


class ProductDetailResponse(ProductResponse):
    specifications: ProductSpecifications


@app.post(
    "/products",
    response_model=ProductDetailResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(product: ProductCreate):
    global product_id_counter

    product_data = product.model_dump()
    product_data["id"] = product_id_counter

    product_list.append(product_data)
    product_id_counter += 1

    return product_data


@app.get("/products", response_model=list[ProductResponse])
def get_products(
    min_price: Optional[float] = Query(default=None, ge=0)
):
    if min_price is None:
        return product_list

    return [
        product for product in product_list
        if product["price"] >= min_price
    ]


@app.patch(
    "/products/{product_id}",
    response_model=ProductDetailResponse
)
def update_product(product_id: int, product: ProductUpdate):
    for stored_product in product_list:
        if stored_product["id"] == product_id:
            update_data = product.model_dump(
                exclude_unset=True,
                exclude_none=True
            )

            stored_product.update(update_data)

            return stored_product

    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )
# END