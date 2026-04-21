"""
Pydantic 请求 / 响应模型：与前端约定字段一致，便于自动校验与文档生成。
"""

from typing import List

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    """POST /generate 请求体。"""

    text: str = Field(..., min_length=1, description="客户说的话")
    stage: str = Field(..., min_length=1, description="当前沟通阶段")


class ResponseItem(BaseModel):
    """单条推荐话术。"""

    type: str = Field(..., description="温和型 / 推进型 / 共鸣型")
    text: str = Field(..., description="可直接发送的回复正文")


class GenerateResponse(BaseModel):
    """POST /generate 成功响应。"""

    analysis: str = Field(..., description="客户状态判断")
    strategy: str = Field(..., description="建议策略")
    responses: List[ResponseItem] = Field(..., description="三条话术")
