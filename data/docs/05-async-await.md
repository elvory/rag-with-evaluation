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

如果路由要调用只提供同步阻塞接口的库（例如 `requests`），可以写成普通 `def`：

```python
@app.get("/items/")
def read_items():
    results = some_sync_lib()
    return results
```

FastAPI 会在线程池中运行用普通 `def` 声明的路径操作函数，避免阻塞事件循环。

## 不要混淆

- 在 `async def` 路径操作中直接调用阻塞函数（比如 `time.sleep`、同步 `requests.get`）会阻塞当前 worker 的事件循环，影响其他请求。
- 避免在 `async def` 路由的事件循环里直接执行耗时的 CPU 计算。在有 GIL 的 CPython 中，纯 Python CPU 密集工作可交给进程池或独立进程。线程池适合阻塞 I/O，也可用于会释放 GIL 的扩展函数。

## 简单规则

- 你**必须** `await`：用 `async def`。
- 你**不能** `await`，但用了三方阻塞库：用 `def`。
- 都不确定：用 `def`，FastAPI 会自动调度到线程池。
