"""
话术生成路由：对外暴露 POST /generate。

职责：
- 校验请求体（由 Pydantic 模型完成）；
- 调用服务层 `generate_sales_reply`；
- 将底层异常转换为 HTTP 502，避免向前端泄露堆栈细节（MVP 阶段简化处理）。
"""

from fastapi import APIRouter, HTTPException

from app.config import get_settings
from app.schemas import GenerateRequest, GenerateResponse
from app.services.ai_service import generate_sales_reply

router = APIRouter(tags=["generate"])


@router.post("/generate", response_model=GenerateResponse)
def generate_endpoint(body: GenerateRequest) -> GenerateResponse:
    """
    接收客户原话与阶段，返回状态判断、策略与三条可复制话术。
    """
    settings = get_settings()
    try:
        return generate_sales_reply(
            customer_text=body.text,
            stage=body.stage,
            settings=settings,
        )
    except Exception as exc:  # noqa: BLE001 — MVP 统一返回友好错误
        # 生产环境可记录日志；此处不向客户端泄露堆栈
        raise HTTPException(status_code=502, detail=f"AI 服务调用失败：{exc!s}") from exc
