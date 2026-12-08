---
document_id: ADR-001
profile: decision_thread
status: accepted-demo-baseline
---

# DEC-ATOMIC：版本与幂等回执同事务提交

## 背景与选择

CAP-REGENERATE 的用户可能在等待超时后重复点击；网关和浏览器也可能重试。合成事故 INC-DEMO-001 展示「结果已写入但响应丢失」后再次写入的风险。INV-IDEMPOTENCY 要求第一次与重放共享结果身份。

采用 SQLite `BEGIN IMMEDIATE`：读取原录音 → 查询录音范围内的幂等键 → 核对样式指纹 → 分配版本 → 写入转写 → 写入完整响应回执 → 提交。冲突返回 409；重放返回已保存响应。决定位置为 `apps/api/src/context_demo_api/repository.py` 的 `TranscriptStore.regenerate`，入口为 `services.regenerate_transcript`。

## 原因与权衡

备选方案一为内存去重，重启后回执丢失；备选二为转写和回执分两次提交，存在中间故障窗口。单事务满足 C-RETRY-ATOMIC 和 C-RETRY-RESTART，唯一约束提供额外保护。SQLite 写锁限制并行吞吐，适合小型验收项目；未来替换数据库仍需保留相同产品条件。

DEC-ATOMIC `explains` INV-IDEMPOTENCY 和 VAL-RETRY。SCAR-RETRY 的根因推导来自合成故障夹具，不能声明是真实生产事故，也没有伪造修复 PR 或部署提交。

## 验证

见 `test_concurrent_retries_create_only_one_version`、`test_same_request_replays_identical_result`、`test_conflicting_payload_does_not_create_another_version` 和 `test_create_recording_and_restart_preserve_data`，均在 `apps/api/tests/test_transcripts.py`。
