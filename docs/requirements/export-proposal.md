---
document_id: PROPOSAL-EXPORT-001
profile: product_document
status: proposed
owner: recording-product
---

# 转写导出需求提案

本文件是 **待审核需求提案**，尚未成为当前产品承诺。本分支仅新增文档，没有导出代码、接口或测试实现。接入 GraphContext 后应进入 context-curation 候选流程，明确缺少实现锚点与可执行验证绑定，不得自动增加已发布能力或宣称已交付。

## CAP-EXPORT：导出转写

建议层级为 subcapability，父级 CAP-TRANSCRIPTION。用户希望下载选定历史版本的纯文本，不改变其业务上下文。提议边界为单条录音的一个既有版本；不包含批量导出、翻译、音频和跨用户共享。

## INV-EXPORT-LANGUAGE：导出保留版本上下文

建议归属 CAP-EXPORT。

- C-EXPORT-CONTEXT：导出正文或元数据包含选定版本的原语言、用途、录音 ID 与版本；不能读取最新版本替代用户选定版本。
- C-EXPORT-IMMUTABLE：重复导出同一版本得到相同业务内容，不创建新转写版本。
- C-EXPORT-UNICODE：中文以 UTF-8 导出并可无损读取。

现行 INV-LANGUAGE、INV-PURPOSE、INV-HISTORY 可作为关联线索。它们的正式版本与本提案之间的关系需单独审核；名称相似并不自动形成已确认的关联。

## VAL-EXPORT：拟议验证约束

建议将三个 C-EXPORT 条件映射到导出集成测试，触发范围为未来导出接口、编码逻辑和下载消费者。当前没有执行方法、已登记模板或测试锚点，覆盖状态应为待补齐。不要把现有转写测试绑定为已完成导出验证。

## 审核关注点

确认用户选定版本的行为、纯文本是否需要独立元数据、能力层级与现有能力的边界。批准产品需求与发布 curation 候选是不同操作；即使项目规则发布，也需另行开发实现并提供执行证据。
