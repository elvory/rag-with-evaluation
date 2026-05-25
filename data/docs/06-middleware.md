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
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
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
- 统一鉴权前置校验（更推荐使用依赖注入）。

## CORS 中间件

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://example.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 注意执行顺序

中间件按"洋葱模型"嵌套，先添加的中间件在最外层。也就是说请求先经过最先添加的中间件，响应最后从它返回。
