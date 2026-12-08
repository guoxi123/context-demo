---
document_id: VALIDATION-TRANSCRIPTION
profile: product_document
status: proposed-curation-bindings
---

# 变更验证约束

本文登记项目验收意图。导入后生成 VAL 候选，需审核条件、模板、执行器和证据规范；仓库中的命令不是平台已登记模板，测试通过也不代表正式 VAL 已发布。系统内置 API、构建、Lint 基线独立计算；不可因为项目约束为空跳过系统义务。

| 编号         | 对应规则与条件                                                                            | 变更触发范围                                    | 方法与预期                                                    |
| ------------ | ----------------------------------------------------------------------------------------- | ----------------------------------------------- | ------------------------------------------------------------- |
| VAL-CONTEXT  | INV-LANGUAGE 的 C-LANGUAGE-PRESERVE / INPUT；INV-PURPOSE 的 C-PURPOSE-PRESERVE / CONTRACT | models、repository、provider、service、前端消费 | 中文/英文 × 逐字/摘要保留来源；覆盖输入 422                   |
| VAL-RETRY    | INV-IDEMPOTENCY 的四个 C-RETRY 条件                                                       | repository、schema、services、regenerate 路由   | 重放一致；6 并发只有一次 201；冲突 409；重启重放              |
| VAL-HISTORY  | INV-HISTORY 的 C-HISTORY-MONOTONIC / SOURCE                                               | repository、公开转写模型、历史列表              | 新键递增、历史倒序、保留录音与上下文                          |
| VAL-CONTRACT | INV-LANGUAGE 的 C-LANGUAGE-CONTRACT；INV-PURPOSE 的 C-PURPOSE-CONTRACT                    | Python 响应模型、OpenAPI、前端 parser           | 必需字段保留；比较固定 Base/Head 的公开契约；前端解析必须字段 |

## 可执行用例

后端文件为 `apps/api/tests/test_transcripts.py`，执行：

```bash
uv run --project apps/api --frozen python -m unittest discover -s apps/api/tests -v
```

| 约束         | 函数 / 用例                                                                                                                                                                                                    |
| ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| VAL-CONTEXT  | `test_preserves_original_language_and_purpose`、`test_rejects_language_and_purpose_override`                                                                                                                   |
| VAL-RETRY    | `test_same_request_replays_identical_result`、`test_concurrent_retries_create_only_one_version`、`test_conflicting_payload_does_not_create_another_version`、`test_create_recording_and_restart_preserve_data` |
| VAL-HISTORY  | `test_new_key_creates_a_monotonic_version`、`test_openapi_preserves_required_contract`                                                                                                                         |
| VAL-CONTRACT | `test_openapi_preserves_required_contract`；前端 `apps/web/src/lib/api.test.ts` 的「公开转写响应保留原语言、用途与版本」；`pnpm contracts:check`                                                               |

`pnpm test` 还核验 OpenAPI 与真实路由模型一致，并校验验收夹具的引用。与 Base 版本进行兼容性差异检查应由实际系统基线执行；本仓库的快照一致性检查只证明当前源码与快照相符。

## 执行证据要求

集成平台登记时固定测试命令、工具版本、目标路径、规则/模板精确版本与参数；执行结果记录 Base/Head SHA、退出码及产物摘要。真实失败、工具不可用、超时、未登记分别呈现，缺少执行器不得显示已验证。

测试分支可以同步修改实现、契约与测试，所以代码测试全绿仍可能违反已发布的产品承诺。例如改名 `language` → `source_language`，旧消费者与 C-LANGUAGE-CONTRACT 仍受到影响，应同时查看契约差异和项目上下文。
