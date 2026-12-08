---
document_id: PRD-TRANSCRIPTION
profile: product_document
status: accepted-demo-baseline
owner: recording-product
---

# 录音转写产品需求

这是演示项目自己的产品承诺。下列「accepted-demo-baseline」描述本项目需求状态；导入 GraphContext 后仍需经过候选审核和发布，不意味着平台中已有正式规则。所有角色、录音、事件均为合成测试数据。

## 能力范围与层级

| 编号              | 层级          | 名称         | 父级              | 角色、行为与边界                                          |
| ----------------- | ------------- | ------------ | ----------------- | --------------------------------------------------------- |
| CAP-CONTENT       | domain        | 录音内容管理 | 无                | 内容负责人管理合成录音与转写结果                          |
| CAP-RECORDINGS    | capability    | 录音登记     | CAP-CONTENT       | 用户登记原语言、用途与示例原文；不包含真实音频上传        |
| CAP-TRANSCRIPTION | capability    | 转写生成     | CAP-CONTENT       | 用户根据原录音生成、重试和查看版本                        |
| CAP-CREATE        | subcapability | 新建录音     | CAP-RECORDINGS    | 登记中文/英文和会议/访谈，保存后不提供修改原语言/用途接口 |
| CAP-REGENERATE    | subcapability | 重新生成转写 | CAP-TRANSCRIPTION | 选择逐字或摘要；原语言和用途保持一致                      |
| CAP-HISTORY       | subcapability | 查看生成历史 | CAP-TRANSCRIPTION | 查看同一录音已有版本，按版本倒序                          |

业务能力数为 **2**，能力域为 **1**，子能力为 **3**，仓库为 **1**。系统基线和产品不变量不计入能力数。同一能力的前后端实现也不增加能力数量。

## INV-LANGUAGE：保留原语言

归属 CAP-REGENERATE。对任意已登记录音，逐字/摘要的转写语言等于原录音的 `language`。

- C-LANGUAGE-PRESERVE：中文 `zh-CN` 与英文 `en-US`，首次生成、重试及新版本都保留原语言。
- C-LANGUAGE-CONTRACT：公开 `TranscriptRead` 响应必须包含字段 `language`，取值为 `zh-CN` 或 `en-US`。调用方依赖这个字段名；改名需要产品与契约迁移审核。
- C-LANGUAGE-INPUT：重新生成请求不接受语言覆盖，传入 `language` 返回 422。

## INV-PURPOSE：保留原用途

归属 CAP-REGENERATE。

- C-PURPOSE-PRESERVE：转写 `purpose` 等于原录音的 `meeting` 或 `interview`，所有样式保持一致。
- C-PURPOSE-CONTRACT：公开响应必须包含 `purpose`；重新生成请求传入用途覆盖返回 422。

## INV-IDEMPOTENCY：相同请求只生成一次

归属 CAP-REGENERATE。幂等键在一条录音内生效，请求指纹覆盖 `style`。

- C-RETRY-REPLAY：同录音、同键、同样式第一次返回 201，随后返回 200；响应业务内容、ID、版本和创建时间一致。
- C-RETRY-ATOMIC：至少 6 个并发相同请求仅创建一个版本；版本和幂等回执原子提交。
- C-RETRY-CONFLICT：同录音、同键、不同样式返回 409 / `IDEMPOTENCY_CONFLICT`，不产生额外版本。
- C-RETRY-RESTART：服务重启后，同键仍重放已提交结果，不能重复生成。

## INV-HISTORY：版本可以追溯

归属 CAP-HISTORY。

- C-HISTORY-MONOTONIC：同录音不同新键产生版本 1、2……；列表按版本倒序返回。已有版本不被新请求覆盖。
- C-HISTORY-SOURCE：每条转写保留 `recording_id`、版本、语言、用途、样式和创建时间，可回到原录音。

## 接口与非目标

公开契约为 [OpenAPI](../../packages/contracts/openapi.json)。`POST /api/recordings` 创建录音；`POST /api/recordings/{recording_id}/regenerate` 生成转写；`GET /api/recordings/{recording_id}/transcripts` 读取历史。生成接口的 `Idempotency-Key` 必填。

本演示不包含账户、计费、真实 ASR、跨仓运行观测或保留期清理。SQLite 为本地单实例演示选择。这里不声明系统基线的内置模板 ID；模板与执行器需在接入工作区中实际核验。

## 依据与验证

原因见 [DEC-ATOMIC](../adr/001-idempotency.md) 和 [DEC-CONTEXT](../adr/002-preserve-context.md)；合成教训见 [SCAR-RETRY](../incidents/INC-2026-001-retry.md)；验收映射见 [验证计划](../validation/verification-plan.md)。
