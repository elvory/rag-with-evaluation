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

如果 `/users/me` 和 `/users/{user_id}` 都处理 `GET`，且参数路由能匹配 `me`，应先声明 `/users/me`。否则，先声明的 `/users/{user_id}` 会匹配到 `user_id="me"`。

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
