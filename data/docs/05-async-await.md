# 并发与 async / await

FastAPI 的同一个应用可以混用普通 `def` 和 `async def` 路径操作函数。根据每个路由调用的库选择写法。

## 什么时候用 `async def`

如果你的路径操作函数中调用的库支持 `await`（例如异步数据库驱动 `asyncpg`、`httpx.AsyncClient`），用 `async def`：

```python
@app.get("/items/")
async def read_items():
    results = await some_async_lib()
    return results
```

## 什么时候用普通 `def`

如果你使用的库只支持同步阻塞调用（例如大多数 ORM、`requests`），就写普通 `def`：

```python
@app.get("/items/")
def read_items():
    results = some_sync_lib()
    return results
```

FastAPI 会在线程池中运行用普通 `def` 声明的路径操作函数，避免阻塞事件循环。

## 不要混淆

- 在 `async def` 路径操作中直接调用阻塞函数（比如 `time.sleep`、同步 `requests.get`）会阻塞当前 worker 的事件循环，影响其他请求。
- 阻塞 CPU 密集计算应该放在线程池或进程池，不应直接出现在路径操作函数中。

## 简单规则

- 你**必须** `await`：用 `async def`。
- 你**不能** `await`，但用了三方阻塞库：用 `def`。
- 都不确定：用 `def`，FastAPI 会自动调度到线程池。
