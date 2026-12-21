# Simple ReAct Agent

一个从零手写的简易 ReAct Agent：前端是聊天界面，后端是 **思考 → 调用工具 → 观察 → 再思考** 的循环。

没有用 LangChain 之类的框架，目的不是做出多强的产品，而是把 Agent 的每个环节亲手走一遍，搞清楚它到底是怎么运转的。

> **关于这个项目**
> AI 在这里是工具，不是作者。代码在 AI 的协助下完成，但设计取舍由我做，每一部分我都要能讲清楚"为什么这样写"。
> 做不到这一点的代码，我宁可不要。这个项目会随着我的理解一起更新。

---

## 它能做什么

- 网页聊天，AI 回复**流式输出**
- Agent 会自己判断是否需要工具（目前有：查询当前时间、计算器）
- 同一会话内有上下文记忆（目前存在内存里，重启即丢）
- 前后端通过 SSE 事件流通信，事件里已经包含工具调用的全过程（前端暂未展示）

## 技术栈

| 部分 | 技术 | 选它的理由 |
|---|---|---|
| 前端 | Next.js（App Router）+ React + TypeScript | 只用最基础的能力：文件路由、构建；不用 API Routes，输出静态文件 |
| 后端 | Python + FastAPI | 异步、流式响应方便 |
| 模型 | OpenAI 兼容协议（当前接 DeepSeek） | 换厂商只改环境变量 |
| 依赖管理 | uv | 依赖和版本锁定都记录在 `pyproject.toml` / `uv.lock` |

## 目录结构

```
.
├── frontend/
│   ├── app/                  # 页面入口、全局样式
│   ├── components/           # 纯 UI：Chat / MessageList / Composer
│   ├── hooks/useChat.ts      # 状态与逻辑：发送、中止、错误处理
│   └── lib/
│       ├── types.ts          # 消息类型
│       └── chatService.ts    # 与后端通信（含本地模拟实现）
└── backend/
    └── app/
        ├── main.py           # HTTP 入口：路由、SSE、CORS，依赖在这里组装
        ├── config.py         # 配置（读环境变量 / .env）
        ├── agent/
        │   ├── react.py      # ReAct 循环（核心）
        │   ├── llm.py        # 模型调用封装，拼装流式的工具调用分片
        │   └── events.py     # 对前端输出的事件格式
        ├── memory/           # 记忆接口 + 内存实现
        └── tools/            # 工具定义、注册表、内置工具
```

## 设计思路

两端都是分层的，**改一处不牵动其他处**：

**后端**

| 想改什么 | 改哪里 |
|---|---|
| 换模型厂商 | `agent/llm.py` |
| 换存储（Redis / 数据库） | 新增一个 `Memory` 实现，`main.py` 换一行 |
| 加工具 | `tools/builtin.py` 追加一个 `Tool` |
| 改推理流程 | `agent/react.py` |

**前端**

| 层 | 文件 | 职责 |
|---|---|---|
| 服务层 | `lib/chatService.ts` | 只负责和后端通信 |
| 逻辑层 | `hooks/useChat.ts` | 状态、发送、中止 |
| 展示层 | `components/*` | 纯 UI |

### ReAct 循环

```
用户消息 → 模型流式输出 ─ 有 tool_calls ─→ 执行工具 → 结果放回上下文 ─┐
              ↑                                                       │
              └───────────────────────────────────────────────────────┘
              没有 tool_calls → 最终答案 → 写入记忆 → 结束
```

几个关键决定：

- 一轮对话先写进临时的 `turn`，**整轮成功才写入记忆**，避免留下"有工具调用却没有结果"的残缺历史
- 工具报错、超时都作为"观察结果"交还给模型，让它有机会自己纠正，而不是直接崩掉
- 有最大推理步数，防止模型死循环
- 计算器用 AST 白名单，不用 `eval`

### 通信协议

`POST /chat`，请求体：

```json
{ "session_id": "xxx", "message": "现在几点？" }
```

响应是 SSE 流，每个事件一行 `data: {...}`：

| type | data | 含义 |
|---|---|---|
| `text` | `{delta}` | 文本片段 |
| `tool_call` | `{id, name, arguments}` | 模型决定调用工具 |
| `tool_result` | `{id, name, result}` | 工具返回结果 |
| `error` | `{message}` | 出错，流随后结束 |
| `done` | `{}` | 本轮正常结束 |

其他接口：`DELETE /sessions/{session_id}` 清空会话，`GET /health` 健康检查。

---

## 快速开始

需要：Python 3.10+、[uv](https://docs.astral.sh/uv/)、Node.js 18+。

### 后端

```bash
cd backend
uv sync                      # 按 uv.lock 还原环境
cp .env.example .env         # 然后填写配置
uv run fastapi dev app/main.py     # 默认 http://localhost:8000
```

`.env` 配置：

| 变量 | 说明 | 示例 |
|---|---|---|
| `LLM_API_KEY` | 必填 | `sk-xxx` |
| `LLM_BASE_URL` | 兼容 OpenAI 协议的服务地址 | `https://api.deepseek.com` |
| `LLM_MODEL` | 模型名 | `deepseek-chat` |
| `CORS_ORIGINS` | 允许的前端来源 | `["http://localhost:3000"]` |

其余项（最大步数、超时、记忆上限）见 `app/config.py`。

先单独验证后端：

```bash
curl -N -X POST localhost:8000/chat -H "Content-Type: application/json" \
  -d '{"session_id":"t1","message":"现在几点？再算一下 (3+4)*25"}'
```

### 前端

```bash
cd frontend
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
npm run dev                  # http://localhost:3000
```

不配置 `NEXT_PUBLIC_API_URL` 时，前端会使用本地模拟回复，方便单独调界面。

### 生产构建

- 前端：`npm run build` 生成静态文件到 `frontend/out/`，交给 Nginx 或任意静态服务器即可（此模式下不能用 `next start`）
- 后端：`uv run fastapi run app/main.py`
- **后端目前必须单进程**：记忆和会话并发锁都在进程内存里，多 worker 会导致历史丢失

---

## 踩过的坑

这些都是真遇到过的，记下来，下次不再花时间：

- **`NEXT_PUBLIC_` 变量改完要重启 dev server**，它是构建时写进代码的，热更新不生效
- **环境变量优先级高于 `.env`**：系统里若已有同名变量，改 `.env` 不会生效
- **uv 项目只用 `uv add`**，`pip install` 装的库不会写进 `pyproject.toml`，换机器就丢
- **模型自称是 Claude / ChatGPT 不代表接错了**，身份来自训练数据。要确认实际模型，看响应里的 `model` 字段或平台用量
- **记忆截断必须从 `user` 消息处开始**，否则会出现孤立的 `tool` 消息，API 会直接报错
- **中文输入法选词时按回车不该发送**，要判断 `isComposing`

> 后面遇到新问题继续往这里加。

---

## 已知限制

- 记忆在内存中，重启丢失，不支持多进程
- 没有鉴权和限流，**不要直接暴露到公网**
- 前端暂不展示工具调用过程
- 长对话只是按条数截断，没有摘要
- 工具串行执行
- 暂无测试

## 后续计划

按我想学的顺序，不一定按优先级：

- [ ] 前端展示工具调用过程（`ChatMessage` 加 `parts`，服务层 yield 事件对象）
- [ ] Markdown 渲染与代码高亮
- [ ] 持久化记忆（Redis 或 SQLite），顺带把并发锁改为分布式
- [ ] 多会话管理与"新对话"
- [ ] 长对话摘要压缩
- [ ] 更多工具（联网搜索、文件读写等），重点研究工具的安全边界
- [ ] 工具并行执行（`asyncio.gather`）
- [ ] 鉴权与限流
- [ ] 测试：先给 `react.py` 和 `memory` 写单元测试（用假的 LLM）
- [ ] 日志与调用链追踪，看清每一步到底发生了什么
- [ ] Docker 化部署

## 学习笔记

<!-- 这里留给我自己：每次迭代后写下学到了什么、哪里还没想通。 -->

-

---

## 参考

- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [Next.js 文档](https://nextjs.org/docs)
- [uv 文档](https://docs.astral.sh/uv/)
- [ReAct 论文：Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629)