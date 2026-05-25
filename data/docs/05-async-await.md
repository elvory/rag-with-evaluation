# 并发与 async / await

FastAPI 同时支持异步和同步两种写法。是否使用 `async def`，取决于你调用的依赖是否本身就是异步的。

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

FastAPI 会在外部的线程池中运行你的同步函数，从而**不阻塞**事件循环。这一点非常重要：在 `async def` 函数中调用阻塞 IO 会卡死整个进程的事件循环。

## 不要混淆

- 不要在 `async def` 中调用阻塞函数（比如 `time.sleep`、同步 `requests.get`）。
- 阻塞 CPU 密集计算应该放在线程池或进程池，不应直接出现在路径操作函数中。

## 简单规则

- 你**必须** `await`：用 `async def`。
- 你**不能** `await`，但用了三方阻塞库：用 `def`。
- 都不确定：用 `def`，FastAPI 会自动调度到线程池。
