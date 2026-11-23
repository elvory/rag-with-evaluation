# 安全：OAuth2 与 JWT

这里用历史上的 OAuth2 password flow 和 JWT Bearer 令牌说明一次请求中的角色和步骤。OAuth 2.0 安全最佳实践（RFC 9700）规定不应使用这一密码授权方式。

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

可以用 `PyJWT` 生成和验证 JWT。签名密钥应从环境变量或部署环境的机密配置读取，不能硬编码：

```python
import os

import jwt

SECRET_KEY = os.environ["JWT_SECRET_KEY"]
ALGORITHM = "HS256"

encoded = jwt.encode({"sub": "alice"}, SECRET_KEY, algorithm=ALGORITHM)
decoded = jwt.decode(encoded, SECRET_KEY, algorithms=[ALGORITHM])
```

## 密码哈希

密码只保存哈希，不存明文。FastAPI 教程用 `pwdlib` 配合 Argon2：

```python
from pwdlib import PasswordHash
password_hash = PasswordHash.recommended()
hashed = password_hash.hash("example-password")
password_hash.verify("example-password", hashed)
```

## 过期时间

JWT 应该设置 `exp` 字段，通常 15~60 分钟。需要长期登录时，配合刷新令牌（refresh token）。
