# 路径参数

在路由路径字符串中用 `{参数名}` 声明路径参数，并在函数签名中声明同名参数：

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/items/{item_id}")
async def read_item(item_id: int):
    return {"item_id": item_id}
```

路径参数 `item_id` 的值将作为参数 `item_id` 传递给你的函数。路径参数必须出现在 URL 路径中，缺失时该路由不匹配。

## 类型转换与校验

FastAPI 按类型注解校验路径参数。默认情况下，路径参数无法转换为所声明的类型时会返回 HTTP 422，JSON 的 `detail` 中包含错误位置和类型。例如 `/items/foo` 无法将 `item_id` 转换为 `int`：

```json
{
  "detail": [
    {
      "type": "int_parsing",
      "loc": ["path", "item_id"],
      "msg": "Input should be a valid integer"
    }
  ]
}
```

## 顺序很重要

创建路径操作时，固定路径必须放在带参数路径之前。例如 `/users/me` 必须声明在 `/users/{user_id}` 之前，否则 `/users/me` 会被匹配到 `user_id="me"` 上。

## 预定义值（Enum）

如果你想限制路径参数只能取某些值，可以使用 Python 的 `Enum`：

```python
from enum import Enum

class ModelName(str, Enum):
    alexnet = "alexnet"
    resnet = "resnet"
    lenet = "lenet"

@app.get("/models/{model_name}")
async def get_model(model_name: ModelName):
    return {"model_name": model_name}
```

不在枚举中的值会被拒绝。
