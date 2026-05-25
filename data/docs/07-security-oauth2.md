# 安全：OAuth2 与 JWT

FastAPI 提供了多种安全工具，最常用的是 OAuth2 password flow + JWT 令牌。

## 基本流程

1. 用户在前端输入用户名和密码。
2. 前端将用户名密码 POST 到 `/token` 端点。
3. 后端验证凭据，生成一个 JWT 访问令牌返回。
4. 前端保存令牌（通常在内存或安全 Cookie 中）。
5. 后续每次请求在 `Authorization` 头中带上 `Bearer <token>`。

## OAuth2PasswordBearer

```python
from fastapi import Depends, FastAPI
from fastapi.security import OAuth2PasswordBearer

app = FastAPI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.get("/users/me")
async def read_users_me(token: str = Depends(oauth2_scheme)):
    return {"token": token}
```

`OAuth2PasswordBearer(tokenUrl="token")` 告诉 FastAPI 客户端应该向 `/token` 这个端点请求 token。

## JWT 编码与解码

使用 `python-jose` 或 `pyjwt` 来生成/验证 JWT：

```python
from jose import jwt
SECRET_KEY = "..."  # 应从环境变量读取，不能硬编码
ALGORITHM = "HS256"

encoded = jwt.encode({"sub": "alice"}, SECRET_KEY, algorithm=ALGORITHM)
decoded = jwt.decode(encoded, SECRET_KEY, algorithms=[ALGORITHM])
```

## 密码哈希

**永远不要**明文存储密码。使用 `passlib` 加 bcrypt：

```python
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
hashed = pwd_context.hash("plain-password")
pwd_context.verify("plain-password", hashed)
```

## 过期时间

JWT 应该设置 `exp` 字段，通常 15~60 分钟。需要长期登录时，配合刷新令牌（refresh token）。
