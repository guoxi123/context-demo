---
document_id: INC-DEMO-001
profile: incident_evidence
synthetic: true
status: reconstructed-test-scenario
---

# SCAR-RETRY：响应丢失后重试产生重复版本

**合成事故样例：不是生产事件，也不是本仓库历史上真实发生的故障。** 本文与告警/日志用于测试事故来源分流与证据关联。观察环境为 `synthetic-lab`，`service=context-demo-api`，没有真实部署 SHA；`fixture-before` / `fixture-after` 只是场景标识。

## 证据与根因

1. `fixtures/observability/retry-before.jsonl` 中 trace `trace-demo-001`：同录音 `rec-demo-zh` 与同 request key `incident-demo-key`，第一次保存 `tr-fixture-1` 后响应超时，第二次又保存 `tr-fixture-2`。两次写入同一业务请求，构成重复生成证据。
2. `fixtures/observability/duplicate-alert.json` 记录同一 service/environment/window，关联两个 trace，重复结果数为 2。只有告警本身不能证明根因；需要读日志和本文的明确重建说明。
3. 场景中的故障实现没有持久的原子幂等回执，重试被视为新请求。该故障实现在当前应用中不存在，不应把模拟日志自动归因到当前 Git 提交。

SCAR-RETRY `violates` INV-IDEMPOTENCY 的 C-RETRY-REPLAY / C-RETRY-ATOMIC，`affects` CAP-REGENERATE。采用 DEC-ATOMIC 的实现后，`retry-after.jsonl` 展示同一请求回放同一结果；运行本仓库 VAL-RETRY 的并发与重启测试核验当前实现。预置 after 日志也只是示例，不充当本次测试的执行回执。

## 关联边界

可审核 `records_incident` → INC-DEMO-001、`sourced_from` → 本文与日志、`violates` → INV-IDEMPOTENCY，并绑定当前 `TranscriptStore.regenerate` 作为风险调查锚点。没有真实部署/修复证据，因此 `fixed_by` → GitHub PR/提交应保持缺口。不得把 `main` 或虚构 SHA 当作已验证修复提交。

仓库内的本文属于 `incident_evidence`；JSONL 为观测夹具。若接入器尚不支持日志格式，保留明确的格式缺口，仍可人工审核复盘候选；未来从监控/日志通道接入相同事件时，按外部事件 ID 对齐，不能重复制造两条已确认事故。
