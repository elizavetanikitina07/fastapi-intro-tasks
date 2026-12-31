from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI()

# Временная база данных
product_list = []
product_id_counter = 1

# BEGIN
class ProductSpecifications(BaseModel):
    size: str
    color: str
    material: str


class Product(BaseModel):
    name: str
    price: float = Field(gt=0)
    specifications: ProductSpecifications


class ProductResponse(BaseModel):
    id: int
    name: str
    price: float


class ProductDetailResponse(ProductResponse):
    specifications: ProductSpecifications


@app.post("/product", status_code=status.HTTP_201_CREATED)
def add_product(product: Product):
    global product_id_counter

    product_data = product.model_dump()
    product_data["id"] = product_id_counter

    product_list.append(product_data)
    product_id_counter += 1

    return product_data


@app.get("/products", response_model=list[ProductResponse])
def get_products():
    return product_list


@app.get("/product/{product_id}", response_model=ProductDetailResponse)
def get_product(product_id: int):
    for product in product_list:
        if product["id"] == product_id:
            return product

    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )
# END