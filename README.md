# SalesAssistant-Backend

AI 销售沟通助手的 **HTTP API 服务**。

## 技术栈

| 组件 | 说明 |
|------|------|
| **Web 框架** | [FastAPI](https://fastapi.tiangolo.com/) — Python 异步友好、自带 OpenAPI（Swagger）文档 |
| **ASGI 服务器** | [Uvicorn](https://www.uvicorn.org/) — 用于本地与生产启动 |
| **配置** | [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) — 从 `.env` 加载环境变量 |
| **大模型调用** | [OpenAI 官方 Python SDK](https://github.com/openai/openai-python) — 兼容 OpenAI 及硅基流动等「OpenAI 兼容」网关（通过 `base_url` + `api_key`） |

Python 建议 **3.9+**（推荐 3.10+）。

## 目录结构

```text
SalesAssistant-Backend/
├── Dockerfile           # 容器镜像（微信云托管等）
├── .dockerignore
├── .env                 # 本地私密配置（勿提交 Git）
├── .env.example         # 变量说明模板
├── requirements.txt
└── app/
    ├── main.py          # FastAPI 应用入口、CORS
    ├── config.py        # 读取 .env
    ├── schemas.py       # 请求/响应 Pydantic 模型
    ├── prompts.py       # 内置 Prompt
    ├── parser.py        # 解析模型返回文本
    ├── routers/
    │   └── generate.py  # POST /generate
    └── services/
        └── ai_service.py
```

## 快速开始

```bash
cd SalesAssistant-Backend
python3 -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env：至少填写 OPENAI_API_KEY；使用硅基流动时设置 OPENAI_BASE_URL 与 OPENAI_MODEL
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- 交互式 API 文档：<http://127.0.0.1:8000/docs>
- 健康检查：`GET /health`
- 生成话术：`POST /generate`（见根目录总 README 或 `/docs` 内示例）

## 环境变量说明

详见 `.env.example`。常用项：

- `OPENAI_API_KEY`：必填。
- `OPENAI_BASE_URL`：使用硅基流动等第三方时填，例如 `https://api.siliconflow.cn/v1`；留空则走 OpenAI 官方地址。
- `OPENAI_MODEL`：模型名，可被环境变量覆盖；未设置时使用 `config.py` 中的默认值。
- `CORS_ORIGINS`：跨域来源，开发可用 `*`。

`.env` 与 `.env.example` 的区别：前者为真实配置且被程序读取；后者为模板可提交仓库。

## Docker 与微信云托管

在 **`SalesAssistant-Backend`** 目录构建镜像：

```bash
docker build -t sales-assistant-api .
```

本地试运行（密钥用环境变量传入，勿打进镜像）：

```bash
docker run --rm -p 8080:80 \
  -e OPENAI_API_KEY=你的密钥 \
  -e OPENAI_BASE_URL=https://api.siliconflow.cn/v1 \
  -e OPENAI_MODEL=deepseek-ai/DeepSeek-V3.2 \
  sales-assistant-api
```

- 容器默认监听 **`PORT` 环境变量**，未设置时为 **80**（与示例一致）。若云托管控制台要求其它端口，在云托管里配置 **`PORT`** 或调整「容器端口」与 `EXPOSE` 一致。
- 镜像内**不包含** `.env`，请在微信云托管「环境变量」中至少配置：`OPENAI_API_KEY`；使用硅基流动时再加 `OPENAI_BASE_URL`、`OPENAI_MODEL`；按需配置 `CORS_ORIGINS`（小程序正式域名建议写具体源，而非 `*`）。
- 健康检查路径：`GET /health`。

具体创建服务、绑定域名、CI 构建推送等以[微信云托管文档](https://developers.weixin.qq.com/miniprogram/dev/wxcloudrun/src/guide/)为准。

## 与前端联调

确保前端 `VITE_API_BASE_URL` 指向本服务地址（如 `http://127.0.0.1:8000`）。更完整的部署与排错见仓库根目录 `../README.md`。
