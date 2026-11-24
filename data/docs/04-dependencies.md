# 依赖注入

FastAPI 有一个强大且直观的"依赖注入"系统。它的设计极其简单——你只需要写普通的函数，FastAPI 会自动调用它们。

## 创建依赖

依赖可以是可调用对象，函数是一种常见形式。依赖函数可以像路径操作函数一样声明参数：

```python
from fastapi import Depends, FastAPI

app = FastAPI()

async def common_parameters(
    q: str | None = None, skip: int = 0, limit: int = 100
):
    return {"q": q, "skip": skip, "limit": limit}

@app.get("/items/")
async def read_items(commons: dict = Depends(common_parameters)):
    return commons

@app.get("/users/")
async def read_users(commons: dict = Depends(common_parameters)):
    return commons
```

## 使用 `Depends`

常见写法是把可调用的依赖项传给 `Depends`，例如 `Depends(common_parameters)`。`Depends` 也支持 `use_cache` 等关键字选项。FastAPI 会在调用路径操作时：

1. 用正确的参数调用依赖函数。
2. 获取函数返回的结果。
3. 把这个结果赋给路径操作函数中的参数。

## 类作为依赖

可调用对象不限于函数，类同样可以做依赖：

```python
class CommonQueryParams:
    def __init__(self, q: str | None = None, skip: int = 0, limit: int = 100):
        self.q = q
        self.skip = skip
        self.limit = limit

@app.get("/items/")
async def read_items(commons: CommonQueryParams = Depends()):
    ...
```

FastAPI 按路径操作函数的参数解析规则处理类的构造参数，并把构造出的实例作为依赖结果。

## 子依赖

依赖可以依赖其它依赖，FastAPI 会自动按顺序解析整个依赖图，并对同一请求中的相同依赖做缓存（默认开启）。

## 应用级依赖

应用级鉴权可以通过 `FastAPI(dependencies=[Depends(verify_token)])` 配置，对该应用的路径操作生效。
