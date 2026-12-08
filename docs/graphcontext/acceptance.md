# GraphContext 验收流程

本指南用于核对平台从混合代码仓库获取上下文的行为。`fixtures/graphcontext/expected-context.json` 是人工编写的验收对照，不能导入后冒充实际抽取或已审核结果。SOP、分类器、模板或视图尚未实现的步骤记录缺口；空白页面和本仓库测试通过均不能替代集成验收。

## 1. 添加 GitHub 来源

新建一个空产品工作区，记录其 workspace ID。在「添加资料来源」选择代码仓库 → GitHub，URL `https://github.com/guoxi123/context-demo`，分支 `main`，同步对象选「代码与需求文档」（mixed）。GitHub 连接使用工作区已有授权连接；公共只读内容和 Webhook/PR 接收权限分别确认。

目录按 [source-config.json](../../fixtures/graphcontext/source-config.json) 配置：代码 `apps/api/src/**`、`apps/web/src/**`、`packages/contracts/**`；文档 `docs/requirements/**`、`docs/adr/**`、`docs/incidents/**`、`docs/validation/**`。测试目录属于验证证据；运行依赖、数据库和 `.git` 不进入业务抽取。README、AGENT、验收指南和 expected-context 默认是参考/验收资料，不从中重复创建产品规则。

首次同步应固定真实 commit SHA 和每文件 path/blob，保存分类清单。同批可以产生代码快照与多个文档快照。检查 Python/TS 是 code，OpenAPI JSON 是 contract，需求是 product_document，ADR 是 decision_thread，复盘是 incident_evidence。Markdown 的代码块不应变成独立代码实体，JSON 扩展名本身也不意味着代码。

观测 JSONL 是合成数据；接入器支持时按配置的 incident_evidence 覆盖分类，否则显示格式缺口。初次同步不要伪造生产部署、跨仓调用和修复提交。

## 2. 候选审核和能力视图

先查看带来源片段的候选，再审核归并、父级和关系：

- 1 个域：CAP-CONTENT。
- 2 个业务能力：CAP-RECORDINGS、CAP-TRANSCRIPTION。
- 3 个子能力：CAP-CREATE、CAP-REGENERATE、CAP-HISTORY。
- 4 条项目不变量：INV-LANGUAGE、INV-PURPOSE、INV-IDEMPOTENCY、INV-HISTORY。
- 2 条决策：DEC-ATOMIC、DEC-CONTEXT。
- 1 条合成教训：SCAR-RETRY，保持 synthetic 标记及未证实修复缺口。
- 4 条验证约束：VAL-CONTEXT、VAL-RETRY、VAL-HISTORY、VAL-CONTRACT。

发布一个精确依赖闭包后，工作区汇总应为 1 个仓库 / 2 项产品能力；域和子能力单独计数。候选、系统基线、前后端重复实现和旧版本不增加业务能力数。存储未初始化或读取失败显示未知/不可用；已初始化但没有正式发布才能显示 0。

系统基线属于平台治理区，按技术栈和变更条件匹配。新仓库即使尚无项目上下文，也可命中 API 契约、构建、Lint 等内置要求；这些系统条目不能伪装为从本项目 PRD 抽取的产品规则。

## 3. 制品视图

至少核对三个候选制品，而不强行规定平台的实体拆分数量：

| 制品               | 实际证据                                                                | 期望关联                                              |
| ------------------ | ----------------------------------------------------------------------- | ----------------------------------------------------- |
| Next.js 录音工作台 | `apps/web/src/components/TranscriptWorkbench.tsx`、`src/lib/api.ts`     | CAP-CREATE / REGENERATE / HISTORY；客户端调用录音 API |
| FastAPI 录音服务   | `apps/api/src/context_demo_api/main.py`、`services.py`、`repository.py` | CAP-RECORDINGS / TRANSCRIPTION；生成、存储、幂等      |
| OpenAPI 公共契约   | `packages/contracts/openapi.json`                                       | 暴露录音、生成与历史操作，定义 TranscriptRead         |

代码实体绑定应使用文件/符号/接口选择器和解析过的 commit；行号只作显示。Next.js 动态代理和 SQLite 语句可能超出当前静态解析能力；可显示候选线索或人工绑定，不得标成已解析的确定调用。

## 4. 关系图谱与混合检索

核对真实 Python 调用：`create_app.regenerate_recording` → `services.regenerate_transcript` → `TranscriptStore.regenerate` → `provider.render_transcript`。路由在工厂内定义，若索引器不支持嵌套函数应保留缺口。再查看已审核业务关系：INV-IDEMPOTENCY → belongs_to → CAP-REGENERATE；DEC-ATOMIC → explains → INV-IDEMPOTENCY；INV-IDEMPOTENCY → verified_by → VAL-RETRY；SCAR-RETRY → violates → INV-IDEMPOTENCY。每条关系都可展开来源、理由与版本。

从 `repository.py` 的代码变化查询影响，应能解释生成接口、转写能力、幂等规则和验证约束之间的逐跳证据。只有能力关联、没有精确规则锚点时应作为调查线索。系统未支持整条路径时显示实际终止点。

混合检索同时查询关键词与语义，例如「同键超时重试为何不能生成两次」应能召回需求、ADR、合成复盘、幂等函数与测试；「原语言不可被摘要默认值覆盖」应召回 INV-LANGUAGE、DEC-CONTEXT 和公开模型。结果须包含 repo/commit/path/原文位置及工作区权限，不把相似度当作正式关联证据。

## 5. 变更队列：三个独立草稿 PR

所有测试分支以 `main` 基线为 Base。将已创建的草稿 PR 在 GraphContext 中同步；若 Webhook 不回填历史 PR，用仓库/PR 同步入口获取现有 PR。草稿状态可能按接入策略跳过执行，此时先核对收录和差异；确需 ready 才执行时由使用者明确切换目标测试 PR。

| 分支                               | 改动                                                                 | 期望核对                                                                                     |
| ---------------------------------- | -------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| `codex/compatible-confidence`      | TranscriptRead 新增可选 confidence，更新 OpenAPI 和响应测试          | 命中接口及相关能力；可选字段通常为兼容增加，检查仍实际执行                                   |
| `codex/breaking-language-contract` | 转写必需字段 language 改名 source_language，并同步本分支消费者与测试 | 本分支测试可以全绿，但旧接口契约及已发布 C-LANGUAGE-CONTRACT 受影响；基线差异/项目规则应报告 |
| `codex/requirements-export-review` | 仅新增导出需求提案，代码没有实现                                     | 作为文档来源新版本进入 curation 候选审核；不应凭文字自动出现已实现制品、正式能力或已通过检查 |

变更队列显示 PR 与固定 Base/Head、修改范围、影响上下文和验证结果。它消费 PR Gate 结果；产品验证保持独立的执行/报告职责。需求候选审核进入来源治理流程，不能被混作 PR 门禁的一次执行结果。

对破坏分支，先发布主分支产品规则再同步 PR，核对差异读取的是具体 SHA，而非当前工作目录或可移动分支名。不要把有意破坏契约的草稿 PR 合并到主分支。

## 6. 完成条件与记录

记录 workspace ID、source ID、配置修订、抓取 SHA、分类/抽取运行、候选批准、发布修订、PR Base/Head、检查运行和缺口。对照 expected-context 检查稳定编号与证据；平台内部 ID 可以不同。执行 `pnpm fixtures:check` 只证明验收资料内部引用可解析，不证明平台已完成上述步骤。

必要的缺口场景包括：没有执行器、源码 selector 失效、日志格式不支持、无真实修复提交和候选未批准。它们应有可见状态，不能显示为零风险或已验证。
