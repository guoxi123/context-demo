"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import {
  createRecording,
  languageLabel,
  listRecordings,
  listTranscripts,
  purposeLabel,
  regenerateTranscript,
} from "@/lib/api";
import type {
  Language,
  Purpose,
  Recording,
  Style,
  Transcript,
} from "@/lib/api";

export default function TranscriptWorkbench() {
  const [recordings, setRecordings] = useState<Recording[]>([]);
  const [selected, setSelected] = useState<Recording | null>(null);
  const [transcripts, setTranscripts] = useState<Transcript[]>([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [style, setStyle] = useState<Style>("verbatim");
  const [lastRequest, setLastRequest] = useState<{
    key: string;
    style: Style;
    recordingId: string;
  } | null>(null);
  const pending = useRef<{
    key: string;
    style: Style;
    recordingId: string;
  } | null>(null);
  const [draft, setDraft] = useState({
    title: "",
    language: "zh-CN" as Language,
    purpose: "meeting" as Purpose,
    sample_text: "",
  });
  const selectionController = useRef<AbortController | null>(null);

  const selectRecording = useCallback(async (recordingId: string) => {
    selectionController.current?.abort();
    const controller = new AbortController();
    selectionController.current = controller;
    setLoading(true);
    setError("");
    setNotice("");
    try {
      const result = await listTranscripts(recordingId, controller.signal);
      if (controller.signal.aborted) return;
      setSelected(result.recording);
      setTranscripts(result.transcripts);
      setLastRequest(null);
      pending.current = null;
    } catch (failure) {
      if (!controller.signal.aborted)
        setError(failure instanceof Error ? failure.message : "无法读取录音。");
    } finally {
      if (!controller.signal.aborted) setLoading(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    listRecordings(controller.signal)
      .then(async (rows) => {
        if (controller.signal.aborted) return;
        setRecordings(rows);
        if (rows[0]) await selectRecording(rows[0].id);
        else setLoading(false);
      })
      .catch((failure: unknown) => {
        if (!controller.signal.aborted) {
          setError(
            failure instanceof Error ? failure.message : "无法连接后端。",
          );
          setLoading(false);
        }
      });
    return () => {
      controller.abort();
      selectionController.current?.abort();
    };
  }, [selectRecording]);

  async function regenerate(replay: boolean) {
    if (!selected || busy || loading) return;
    const request = replay
      ? lastRequest
      : pending.current?.recordingId === selected.id &&
          pending.current.style === style
        ? pending.current
        : { key: crypto.randomUUID(), style, recordingId: selected.id };
    if (!request) return;
    pending.current = request;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const result = await regenerateTranscript(
        request.recordingId,
        request.key,
        request.style,
      );
      const history = await listTranscripts(request.recordingId);
      setTranscripts(history.transcripts);
      setLastRequest(request);
      pending.current = null;
      setNotice(
        `${replay ? "重放返回" : "已生成"}版本 v${result.version}，语言与用途保持原值。`,
      );
    } catch (failure) {
      setError(
        failure instanceof Error ? failure.message : "转写未完成，请重试。",
      );
    } finally {
      setBusy(false);
    }
  }

  async function submitRecording(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy || loading) return;
    setBusy(true);
    setError("");
    try {
      const recording = await createRecording(draft);
      setRecordings(await listRecordings());
      await selectRecording(recording.id);
      setDraft((value) => ({ ...value, title: "", sample_text: "" }));
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : "无法创建录音。");
    } finally {
      setBusy(false);
    }
  }

  const current = transcripts[0];
  return (
    <main className="workbench">
      <header className="hero">
        <div>
          <span className="eyebrow">CONTEXT DEMO / AUDIO</span>
          <h1>录音工作台</h1>
          <p>保留原语言和用途，让每次重新生成都有可查版本。</p>
        </div>
        <span className="environment">Next.js + Python</span>
      </header>
      {error && (
        <p className="message error" role="alert">
          {error}
        </p>
      )}
      {notice && (
        <p className="message success" role="status">
          {notice}
        </p>
      )}
      <div className="workspace">
        <aside className="panel library">
          <div className="section-head">
            <h2>我的录音</h2>
            <span>{recordings.length}</span>
          </div>
          {recordings.map((recording) => (
            <button
              className={`recording ${selected?.id === recording.id ? "selected" : ""}`}
              key={recording.id}
              onClick={() => void selectRecording(recording.id)}
              disabled={loading || busy}
            >
              <strong>{recording.title}</strong>
              <span>
                {languageLabel(recording.language)} ·{" "}
                {purposeLabel(recording.purpose)}
              </span>
            </button>
          ))}
          <details className="new-recording">
            <summary>新增示例录音</summary>
            <form onSubmit={submitRecording}>
              <label>
                标题
                <input
                  required
                  maxLength={120}
                  value={draft.title}
                  onChange={(event) =>
                    setDraft({ ...draft, title: event.target.value })
                  }
                />
              </label>
              <div className="form-row">
                <label>
                  原语言
                  <select
                    value={draft.language}
                    onChange={(event) =>
                      setDraft({
                        ...draft,
                        language: event.target.value as Language,
                      })
                    }
                  >
                    <option value="zh-CN">中文</option>
                    <option value="en-US">English</option>
                  </select>
                </label>
                <label>
                  用途
                  <select
                    value={draft.purpose}
                    onChange={(event) =>
                      setDraft({
                        ...draft,
                        purpose: event.target.value as Purpose,
                      })
                    }
                  >
                    <option value="meeting">会议</option>
                    <option value="interview">访谈</option>
                  </select>
                </label>
              </div>
              <label>
                示例原文
                <textarea
                  required
                  rows={4}
                  maxLength={8000}
                  value={draft.sample_text}
                  onChange={(event) =>
                    setDraft({ ...draft, sample_text: event.target.value })
                  }
                />
              </label>
              <small>使用示例文本生成结果，不调用外部语音服务。</small>
              <button className="primary" disabled={busy || loading}>
                保存录音
              </button>
            </form>
          </details>
        </aside>
        <section className="panel transcript" aria-busy={busy || loading}>
          {selected ? (
            <>
              <div className="section-head">
                <div>
                  <span className="eyebrow">TRANSCRIPTION</span>
                  <h2>{selected.title}</h2>
                </div>
                <span className="version">
                  {current ? `v${current.version}` : "待生成"}
                </span>
              </div>
              <div className="tags">
                <span>原语言 · {languageLabel(selected.language)}</span>
                <span>用途 · {purposeLabel(selected.purpose)}</span>
                <span>{selected.id}</span>
              </div>
              <div className="toolbar">
                <label>
                  生成方式
                  <select
                    value={style}
                    onChange={(event) => setStyle(event.target.value as Style)}
                    disabled={busy || loading}
                  >
                    <option value="verbatim">保留原文</option>
                    <option value="summary">首段摘要</option>
                  </select>
                </label>
                <button
                  className="primary"
                  disabled={busy || loading}
                  onClick={() => void regenerate(false)}
                >
                  {busy ? "处理中…" : "重新生成"}
                </button>
                <button
                  disabled={busy || loading || !lastRequest}
                  onClick={() => void regenerate(true)}
                >
                  重放上次请求
                </button>
              </div>
              <article className="transcript-text">
                {loading
                  ? "正在读取…"
                  : current?.text || "暂无转写。点击重新生成，创建第一个版本。"}
              </article>
              {current && (
                <p className="result-meta">
                  结果语言 {languageLabel(current.source_language)} ·{" "}
                  {purposeLabel(current.purpose)} · {current.id}
                </p>
              )}
              <div className="history">
                <h3>版本历史</h3>
                {transcripts.length ? (
                  <ol>
                    {transcripts.map((item) => (
                      <li key={item.id}>
                        <strong>v{item.version}</strong>
                        <span>
                          {languageLabel(item.source_language)} ·{" "}
                          {purposeLabel(item.purpose)}
                        </span>
                        <time dateTime={item.created_at}>
                          {new Date(item.created_at).toLocaleString("zh-CN")}
                        </time>
                      </li>
                    ))}
                  </ol>
                ) : (
                  <p>生成后在此查看历史版本。</p>
                )}
              </div>
              {lastRequest && (
                <details className="request-receipt">
                  <summary>本次请求标识</summary>
                  <code>{lastRequest.key}</code>
                  <p>重放同一请求会返回相同结果，不新增版本。</p>
                </details>
              )}
            </>
          ) : (
            <div className="empty">
              {loading ? "正在连接录音服务…" : "请选择或新建一条录音。"}
            </div>
          )}
        </section>
      </div>
      <footer className="footnote">语言 · 用途 · 幂等 · 版本历史</footer>
    </main>
  );
}
