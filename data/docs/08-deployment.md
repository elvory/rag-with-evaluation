# 部署

FastAPI 应用本身是一个 ASGI 应用，需要一个 ASGI 服务器来运行。生产环境最常用的是 **Uvicorn**（基于 uvloop + httptools）。

## 直接运行 Uvicorn

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

- `main` 是文件名 `main.py`。
- `app` 是文件中创建的 FastAPI 实例。
- 开发环境可以加 `--reload`，文件改动时自动重启；**生产环境一定不要加** `--reload`，性能极差且不稳定。

## 多 worker

为了利用多核 CPU，使用多 worker：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

或者用 Gunicorn 启动 Uvicorn worker（推荐生产）：

```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
```

worker 数量经验值：`(2 × CPU 核数) + 1`，但要根据负载实测。

## Docker 部署

官方提供了基础镜像 `tiangolo/uvicorn-gunicorn-fastapi`，但更推荐自己写 Dockerfile，掌控更精细：

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## HTTPS 与反向代理

不要让 Uvicorn 直接面向公网。前面应该放 Nginx / Traefik / Caddy 做：

- HTTPS 终止（TLS 证书放在反代上）。
- 静态文件托管。
- 限速、防火墙。

## 健康检查

部署时建议提供 `/health` 端点，让 Kubernetes / 负载均衡器探活：

```python
@app.get("/health")
def health():
    return {"status": "ok"}
```
