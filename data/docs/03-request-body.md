# 请求体与 Pydantic 模型

当客户端（例如浏览器）需要将数据发送给 API 时，会将数据放在"请求体"中。使用 Pydantic 模型声明请求体：

```python
from pydantic import BaseModel
from fastapi import FastAPI

class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None

app = FastAPI()

@app.post("/items/")
async def create_item(item: Item):
    return item
```

## FastAPI 会自动完成

声明请求体后，FastAPI 会：

1. 把请求体读取为 JSON。
2. 转换为对应类型（如果必要）。
3. 校验数据，如果不合法则返回清晰的错误，指出错误所在位置。
4. 在函数中以 `item` 参数提供 Pydantic 模型实例。
5. 生成 JSON Schema 定义，用于自动文档（Swagger UI、ReDoc）。

## 嵌套模型

字段可以是其他 Pydantic 模型，从而构建任意深度的嵌套 JSON 结构：

```python
class Image(BaseModel):
    url: str
    name: str

class Item(BaseModel):
    name: str
    images: list[Image] | None = None
```

## 请求体 + 路径 + 查询参数同时使用

```python
@app.put("/items/{item_id}")
async def update_item(
    item_id: int,
    item: Item,
    q: str | None = None,
):
    ...
```

未显式指定来源时，路径模板中的同名参数来自路径，Pydantic 模型参数来自请求体，其他标量参数来自查询字符串。
