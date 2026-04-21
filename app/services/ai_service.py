"""
AI 调用服务：使用 OpenAI 官方 Python SDK 调用聊天补全接口。

要点：
- `OPENAI_API_KEY`、`OPENAI_BASE_URL`（可选）、`OPENAI_MODEL` 均来自 `Settings`（.env）；
- 用户 Prompt 由 `build_user_prompt` 生成，内含角色、阶段、客户原话与严格输出格式；
- 模型返回**纯文本**后，由 `parse_model_output` 解析为结构化字段供 API 返回。
"""

from openai import OpenAI

from app.config import Settings
from app.parser import parse_model_output
from app.prompts import SYSTEM_PROMPT, build_user_prompt
from app.schemas import GenerateResponse, ResponseItem


def generate_sales_reply(*, customer_text: str, stage: str, settings: Settings) -> GenerateResponse:
    """
    调用大模型生成分析、策略与三条话术，并解析为结构化响应。
    """
    user_prompt = build_user_prompt(customer_text=customer_text, stage=stage)

    # 仅当配置了 base_url 时传入，否则使用 SDK 默认官方地址
    client_kwargs = {"api_key": settings.openai_api_key}
    if settings.openai_base_url:
        client_kwargs["base_url"] = settings.openai_base_url

    client = OpenAI(**client_kwargs)

    completion = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
        max_tokens=1200,
    )

    raw = completion.choices[0].message.content or ""
    parsed = parse_model_output(raw)

    responses = [
        ResponseItem(type=t, text=txt) for t, txt in parsed.responses
    ]

    return GenerateResponse(
        analysis=parsed.analysis,
        strategy=parsed.strategy,
        responses=responses,
    )
