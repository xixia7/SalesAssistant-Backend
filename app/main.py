"""
FastAPI 应用入口：注册路由、CORS、生命周期。

本地启动示例（在 SalesAssistant-Backend 目录下，且已激活虚拟环境）：
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

说明：
- `app` 实例供 uvicorn 以「模块路径:变量名」方式加载；
- CORS 配置读取自 `.env` 的 `CORS_ORIGINS`，便于 H5 / 小程序 web-view 联调。
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings, parse_cors_origins
from app.routers.generate import router as generate_router

settings = get_settings()

app = FastAPI(
    title="AI 销售沟通助手 API",
    description="房产中介话术生成服务（MVP）",
    version="1.0.0",
)

# 跨域：H5 / 微信小程序 web-view 调试等场景需要
origins = parse_cors_origins(settings.cors_origins)
if origins == ["*"]:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )
else:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(generate_router)


@app.get("/health")
def health() -> dict:
    """健康检查，便于部署探活。"""
    return {"status": "ok"}
