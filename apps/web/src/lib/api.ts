export const languages = ["zh-CN", "en-US"] as const;
export const purposes = ["meeting", "interview"] as const;
export const styles = ["verbatim", "summary"] as const;
export type Language = (typeof languages)[number];
export type Purpose = (typeof purposes)[number];
export type Style = (typeof styles)[number];
export type Recording = {
  id: string;
  title: string;
  language: Language;
  purpose: Purpose;
  sample_text: string;
  created_at: string;
};
export type Transcript = {
  id: string;
  recording_id: string;
  version: number;
  source_language: Language;
  purpose: Purpose;
  style: Style;
  text: string;
  created_at: string;
};
export const languageLabel = (language: Language) =>
  ({ "zh-CN": "中文", "en-US": "English" })[language];
export const purposeLabel = (purpose: Purpose) =>
  ({ meeting: "会议", interview: "访谈" })[purpose];

function object(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== "object" || Array.isArray(value))
    throw new Error("接口响应格式不正确。");
  return value as Record<string, unknown>;
}
function string(value: unknown, field: string): string {
  if (typeof value !== "string" || !value)
    throw new Error(`接口响应缺少 ${field}。`);
  return value;
}
function choice<T extends string>(
  value: unknown,
  choices: readonly T[],
  field: string,
): T {
  if (typeof value !== "string" || !choices.includes(value as T))
    throw new Error(`接口响应中的 ${field} 无效。`);
  return value as T;
}
export function parseRecording(value: unknown): Recording {
  const row = object(value);
  return {
    id: string(row.id, "id"),
    title: string(row.title, "title"),
    language: choice(row.language, languages, "language"),
    purpose: choice(row.purpose, purposes, "purpose"),
    sample_text: string(row.sample_text, "sample_text"),
    created_at: string(row.created_at, "created_at"),
  };
}
export function parseTranscript(value: unknown): Transcript {
  const row = object(value);
  if (!Number.isInteger(row.version) || Number(row.version) < 1)
    throw new Error("转写版本无效。");
  return {
    id: string(row.id, "id"),
    recording_id: string(row.recording_id, "recording_id"),
    version: Number(row.version),
    source_language: choice(row.source_language, languages, "source_language"),
    purpose: choice(row.purpose, purposes, "purpose"),
    style: choice(row.style, styles, "style"),
    text: string(row.text, "text"),
    created_at: string(row.created_at, "created_at"),
  };
}
async function request(
  path: string,
  options: RequestInit = {},
): Promise<unknown> {
  const response = await fetch(path, { ...options, cache: "no-store" });
  const payload: unknown = await response.json();
  if (!response.ok) {
    const error = object(payload).error;
    throw new Error(
      error &&
        typeof error === "object" &&
        "message" in error &&
        typeof error.message === "string"
        ? error.message
        : "请求未完成，请检查参数后重试。",
    );
  }
  return payload;
}
export async function listRecordings(
  signal?: AbortSignal,
): Promise<Recording[]> {
  const data = object(await request("/api/recordings", { signal }));
  if (!Array.isArray(data.recordings)) throw new Error("录音列表格式不正确。");
  return data.recordings.map(parseRecording);
}
export async function listTranscripts(
  recordingId: string,
  signal?: AbortSignal,
) {
  const data = object(
    await request(
      `/api/recordings/${encodeURIComponent(recordingId)}/transcripts`,
      { signal },
    ),
  );
  if (!Array.isArray(data.transcripts)) throw new Error("转写历史格式不正确。");
  return {
    recording: parseRecording(data.recording),
    transcripts: data.transcripts.map(parseTranscript),
  };
}
export async function createRecording(
  input: Omit<Recording, "id" | "created_at">,
) {
  return parseRecording(
    await request("/api/recordings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(input),
    }),
  );
}
export async function regenerateTranscript(
  recordingId: string,
  key: string,
  style: Style,
) {
  return parseTranscript(
    await request(
      `/api/recordings/${encodeURIComponent(recordingId)}/regenerate`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json", "Idempotency-Key": key },
        body: JSON.stringify({ style }),
      },
    ),
  );
}
