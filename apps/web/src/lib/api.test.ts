import assert from "node:assert/strict";
import test from "node:test";
import { parseTranscript, regenerateTranscript } from "./api.ts";

const transcript = {
  id: "tr-1",
  recording_id: "rec-demo-zh",
  version: 1,
  source_language: "zh-CN",
  purpose: "meeting",
  style: "verbatim",
  text: "示例原文",
  created_at: "2026-12-01T01:00:00Z",
};

test("公开转写响应保留原语言、用途与版本", () => {
  assert.deepEqual(parseTranscript(transcript), transcript);
  assert.throws(
    () => parseTranscript({ ...transcript, source_language: undefined }),
    /language/,
  );
  assert.throws(
    () => parseTranscript({ ...transcript, purpose: undefined }),
    /purpose/,
  );
  assert.throws(() => parseTranscript({ ...transcript, version: 0 }), /版本/);
});
test("重放请求转发原幂等键和样式", async (context) => {
  const calls: RequestInit[] = [];
  context.mock.method(
    globalThis,
    "fetch",
    async (_url: unknown, options: RequestInit) => {
      calls.push(options);
      return Response.json(transcript);
    },
  );
  const first = await regenerateTranscript(
    "rec-demo-zh",
    "same-key",
    "verbatim",
  );
  const second = await regenerateTranscript(
    "rec-demo-zh",
    "same-key",
    "verbatim",
  );
  assert.deepEqual(first, second);
  for (const request of calls) {
    assert.equal(
      new Headers(request.headers).get("Idempotency-Key"),
      "same-key",
    );
    assert.deepEqual(JSON.parse(String(request.body)), { style: "verbatim" });
  }
});
test("后端冲突如实显示为失败", async (context) => {
  context.mock.method(globalThis, "fetch", async () =>
    Response.json(
      { error: { message: "同一幂等键不能对应不同请求。" } },
      { status: 409 },
    ),
  );
  await assert.rejects(
    regenerateTranscript("rec-demo-zh", "same-key", "summary"),
    /幂等键/,
  );
});
