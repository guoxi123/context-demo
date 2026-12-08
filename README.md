# Context Demo

[English](README.en.md) · [GraphContext 验收步骤](docs/graphcontext/acceptance.md)

一个用于 GraphContext 验收的前后端 monorepo：Next.js + TypeScript 前端、Python + FastAPI 后端、SQLite 本地持久化。业务是「录音登记 → 转写重新生成 → 查看历史 → 幂等重试」。录音内容为合成文本，转写提供器返回确定性样例，无需外部模型或音频服务。

本仓库同时提供代码、OpenAPI、需求、ADR、验证计划和合成事故证据。需求中的能力与规则有稳定编号，可以核对能力视图、制品视图、关系图谱和 PR 变更队列的输出。

## 本地运行

要求 Node.js 24、pnpm 12.5.1、Python 3.12 和 uv 0.13.6。

```bash
git clone https://github.com/guoxi123/context-demo.git
cd context-demo
pnpm install --frozen-lockfile
uv sync --project apps/api --frozen --python 3.12
pnpm dev:api
# 另一个终端，在仓库根目录执行：
pnpm dev:web
```

访问 http://127.0.0.1:3012，API 文档在 http://127.0.0.1:8012/docs。默认数据库为仓库根目录 `.data/context-demo.sqlite3`；删除该文件可以重置演示。可通过 `CONTEXT_DEMO_DATABASE_PATH` 指定其他路径；前端服务读取 `BACKEND_URL`（默认 `http://127.0.0.1:8012`）。环境变量通过 shell 显式设置，参考 [.env.example](.env.example)。

首次启动有一条中文会议和一条英文访谈。选择录音并生成，再点击「重放上次请求」：内容、结果 ID 和版本不变；改变样式或创建新请求时，创建新的递增版本。页面显示的语言与用途始终来自原录音。

## 仓库内容

| 路径                                         | 内容                                          | GraphContext 用途                     |
| -------------------------------------------- | --------------------------------------------- | ------------------------------------- |
| `apps/web/`                                  | Next.js 录音工作台、同源 API 代理和契约消费者 | 前端制品、依赖和接口消费证据          |
| `apps/api/`                                  | FastAPI、业务函数、SQLite 和并发重试测试      | Python 静态调用链、接口实现和代码锚点 |
| `packages/contracts/openapi.json`            | 从应用导出的真实 OpenAPI                      | API 制品及兼容性检查                  |
| `docs/requirements/`                         | 能力层次、产品不变量、验收条件                | `product_document` 来源               |
| `docs/adr/`                                  | 选择原录音上下文与原子幂等的理由              | `decision_thread` 来源                |
| `docs/incidents/`、`fixtures/observability/` | 明确标注的合成事故、告警和日志                | `incident_evidence` 示例；需要审核    |
| `docs/validation/`                           | 规则条件与执行用例映射                        | 变更验证约束候选                      |
| `fixtures/graphcontext/`                     | 来源配置参考、期望对象与关系                  | 验收对照；不代表真实抽取或已发布规则  |

核心约束见 [转写需求](docs/requirements/transcription.md)。系统内置的 API 兼容性等基线由 GraphContext / PR Gate 提供，本仓库只提供触发基线的代码与契约。项目规则需经 context-curation 候选审核发布后，才成为项目依据。

## 验证

```bash
pnpm typecheck
pnpm lint
pnpm format:check
pnpm test
pnpm build
```

测试包含原语言/用途保留、同键重试、并发去重、冲突返回 409、重启恢复、前端响应解析、OpenAPI 快照一致性、验收资料的路径与引用核验。修改公开接口后执行 `pnpm contracts:export`，修改格式执行 `pnpm format`。安装依赖会为本独立仓库安装提交钩子，提交前执行前四项检查。

## GraphContext 接入

在「添加资料来源」选择代码仓库 / GitHub，仓库 URL 为 `https://github.com/guoxi123/context-demo`，分支为 `main`，内容范围选择「代码与需求文档」。使用 [来源配置参考](fixtures/graphcontext/source-config.json) 中的目录范围，并按用途处理仓库内文档。完整的审核、视图与队列预期见 [验收步骤](docs/graphcontext/acceptance.md)。

`main` 是可运行基线，三个 `codex/` 测试分支分别演示可选字段新增、必需字段改名和仅需求变化，并配有草稿 PR。草稿 PR 用于触发真实 GitHub 事件及差异读取，具体门禁结果仍由系统当前已实现的能力决定。

技术参考：[Next.js](https://nextjs.org/docs/app/getting-started/installation)、[FastAPI](https://fastapi.tiangolo.com/tutorial/)。

本分支是有意破坏契约的验收样例：公开转写字段 `language` 改名为 `source_language`，前端和分支测试一并适配。原录音字段及数据库仍保留 language。主分支产品需求未修改，C-LANGUAGE-CONTRACT 仍承诺旧字段；因此本分支测试通过不能替代兼容性和产品上下文审核。仅用于草稿 PR 验收，请勿合并到 main。
