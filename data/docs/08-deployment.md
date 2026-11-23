# 部署

FastAPI 应用需要 ASGI 服务器来运行，Uvicorn 是其中一种选择。

## 直接运行 Uvicorn

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

- `main` 是文件名 `main.py`。
- `app` 是文件中创建的 FastAPI 实例。
- `--reload` 用于开发时的文件变更重启，与 `--workers` 互斥。

## 多 worker

为了利用多核 CPU，使用多 worker：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

Uvicorn 也支持用 Gunicorn 管理 worker。旧的 `uvicorn.workers` 模块已弃用，使用 Gunicorn 时可选独立的 `uvicorn-worker` 包。

Gunicorn 文档给出的 worker 数量起点是 `(2 × CPU 核数) + 1`，实际数量根据应用负载压测调整。

## Docker 部署

旧的 `tiangolo/uvicorn-gunicorn-fastapi` 基础镜像已弃用。可以从 Python 官方镜像编写 Dockerfile：

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## HTTPS 与反向代理

生产环境常在 Uvicorn 前配置 Nginx、Traefik 或 Caddy 等反向代理。代理负责接收外部连接并把应用请求转发给 Uvicorn，也可按需要承担以下工作：

- HTTPS 终止（TLS 证书放在反代上）。
- 静态文件托管。
- 入口限速。

## 健康检查

部署时建议提供 `/health` 端点，让 Kubernetes / 负载均衡器探活：

```python
@app.get("/health")
def health():
    return {"status": "ok"}
```
