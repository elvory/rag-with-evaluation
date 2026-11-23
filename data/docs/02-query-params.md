# 查询参数

未显式声明参数来源时，未出现在路径模板中的普通标量参数通常作为查询参数：

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/items/")
async def read_items(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}
```

查询字符串是 URL 中 `?` 之后的键值对集合，用 `&` 分隔。例如：

```
http://localhost:8000/items/?skip=0&limit=10
```

`skip=0` 和 `limit=10` 就是查询参数。

## 默认值

由于查询参数不是路径中的固定部分，它们可以是可选的，也可以有默认值。上面例子中 `skip` 默认 0、`limit` 默认 10。

## 可选参数

将默认值设为 `None`，可以声明可选查询参数：

```python
from typing import Union

@app.get("/items/{item_id}")
async def read_item(item_id: str, q: Union[str, None] = None):
    if q:
        return {"item_id": item_id, "q": q}
    return {"item_id": item_id}
```

## 布尔类型自动转换

```python
@app.get("/items/{item_id}")
async def read_item(item_id: str, short: bool = False):
    ...
```

`short` 可以接收 `1`、`true`、`on`、`yes` 等多种表示真值的写法，FastAPI 会自动转换为 Python 的 `bool`。

## 必需查询参数

不设置默认值的查询参数即为必需参数，缺失时会返回 422 错误。
