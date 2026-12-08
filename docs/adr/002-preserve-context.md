---
document_id: ADR-002
profile: decision_thread
status: accepted-demo-baseline
---

# DEC-CONTEXT：从原录音读取语言和用途

用户选择「摘要」改变表达样式，并不请求翻译或改变业务用途。中文会议被默认改为英文访谈，会违反 CAP-REGENERATE 的边界，且让调用者无法解释历史结果。

决定：`RegenerateRequest` 仅接受 `style`，使用 `extra=forbid`。`TranscriptStore.regenerate` 在同一事务读取录音，再将原始 `language`、`purpose` 写入转写。`TranscriptRead` 与前端 `parseTranscript` 保留必需字段名。拒绝由浏览器重新提交语言/用途，避免默认值、陈旧状态和非法覆盖。

DEC-CONTEXT `explains` INV-LANGUAGE、INV-PURPOSE 和 VAL-CONTEXT。代码证据：`apps/api/src/context_demo_api/models.py` 的 `RegenerateRequest` / `TranscriptRead`，`repository.py` 的 `TranscriptStore.regenerate`，`apps/web/src/lib/api.ts` 的 `parseTranscript`。

验证位置：后端 `test_preserves_original_language_and_purpose` / `test_rejects_language_and_purpose_override`；前端测试「公开转写响应保留原语言、用途与版本」。不从代码默认值推断产品承诺，承诺来源仍为 PRD-TRANSCRIPTION。
