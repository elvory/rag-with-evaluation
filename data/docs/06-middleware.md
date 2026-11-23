# 中间件

中间件是一个函数，它在每个请求被路径操作处理**之前**运行，也在每个响应返回**之前**运行。

## 创建中间件

使用 `@app.middleware("http")` 装饰器创建中间件：

```python
import time
from fastapi import FastAPI, Request

app = FastAPI()

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time = time.perf_counter() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response
```

中间件函数接收：

- `request`：一个 `Request` 对象。
- `call_next`：一个函数，它会接收 `request` 作为参数，并返回为该请求生成的响应。

## 常见用途

- 记录请求耗时、写入日志。
- 处理 CORS（跨域资源共享），但更推荐使用 `CORSMiddleware`。
- 添加全局响应头。
- 对 HTTP 请求做通用前置处理。路由层的鉴权依赖可以按应用或路由配置。

## CORS 中间件

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://example.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)
```

## 注意执行顺序

每次添加中间件都会包裹已有的中间件栈，最后添加的中间件在最外层。请求最先经过最外层的中间件，响应最后经过它。
