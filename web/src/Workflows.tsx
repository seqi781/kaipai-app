// Workflows page (/?page=workflows): the saved workflows (what each takes and delivers, its steps), starting runs
// (upload files; one run per file) and following them. Workflows are made and changed by talking to 开拍 in a
// project (the workflow plugin asks the user first); the kernel is lev/workflows.py, this page only calls
// /api/workflows.
import { navigate } from "./nav";
import { useCallback, useEffect, useMemo, useState } from "react";
import Shell from "./Shell";
import "./plugins.css";
import "./workflows.css";
import { initialLang, translator, type Key, type Lang } from "./i18n";
import { PENDING_KEY, fileKind, fileUrl, fmtDur, fmtWhen, thumbUrl, type T } from "./common";

type Kind = "video" | "audio" | "image" | "media" | "file" | "text";
type Item = { name: string; kind: Kind; about: string; required?: boolean; many?: boolean };
type Workflow = {
  name: string;
  description: string;
  inputs: Item[];
  outputs: Item[];
  steps: string;
  assets?: string[];
  plugins?: string[];
  max_cost_usd: number;
  updated?: string;
  from_project?: string;
};
type Status = "queued" | "running" | "done" | "failed";
type Run = {
  id: string;
  workflow: string;
  status: Status;
  queued?: string;
  started?: string;
  seconds?: number;
  cost_usd?: number;
  error?: string;
  notes?: string;
  project?: { id: string; name: string } | null;
  inputs: Record<string, string | string[]>;
  outputs: { name: string; path?: string; text?: string }[];
  log_tail?: string[];
};
type Data = { workflows: Workflow[]; runs: Run[] };

const ACCEPT: Record<Kind, string> = {
  video: "video/*,.mkv,.flv",
  audio: "audio/*",
  image: "image/*",
  media: "video/*,audio/*,image/*",
  file: "",
  text: "",
};
const money = (n: number) => (n < 1 ? n.toFixed(2) : n.toFixed(n % 1 ? 2 : 0));

async function call(url: string, method: string, body?: unknown) {
  const r = await fetch(url, {
    method,
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!r.ok) {
    const d = await r.json().catch(() => ({}));
    throw new Error(d?.detail?.detail || `HTTP ${r.status}`);
  }
  return r.json();
}

/** PUT one file as a run input; resolves to its path on the server. */
function uploadRunFile(file: File, onProgress: (share: number) => void) {
  return new Promise<string>((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("PUT", `/api/workflows/upload?name=${encodeURIComponent(file.name)}`);
    xhr.upload.onprogress = (e) => e.total && onProgress(e.loaded / e.total);
    xhr.onerror = () => reject(new Error("upload failed"));
    xhr.onload = () => {
      if (xhr.status >= 300) return reject(new Error(`HTTP ${xhr.status}`));
      try {
        resolve(JSON.parse(xhr.responseText).path);
      } catch {
        reject(new Error("upload failed"));
      }
    };
    xhr.send(file);
  });
}

const kindLabel = (k: Kind, t: T) => t(`wf_k_${k}` as Key);

/** "Video: the talking-head clip · optional" */
function itemLine(x: Item, t: T, input: boolean) {
  const flags = input ? [x.required === false ? t("wf_optional") : "", x.many ? t("wf_several") : ""].filter(Boolean) : [];
  return `${kindLabel(x.kind, t)}${x.about ? `: ${x.about}` : ` (${x.name})`}${flags.length ? ` · ${flags.join(" · ")}` : ""}`;
}

/** Change a workflow by talking to 开拍: in the project it was made in (or a new one), with a first message. */
async function editInChat(w: Workflow, t: T) {
  let pid = w.from_project;
  const list = await fetch("/api/projects")
    .then((r) => r.json())
    .catch(() => ({ projects: [] }));
  if (!pid || !(list.projects ?? []).some((p: { id: string }) => p.id === pid)) {
    pid = (await call("/api/projects", "POST")).id as string;
  }
  sessionStorage.setItem(PENDING_KEY, JSON.stringify({ project: pid, text: t("wf_editAsk", { name: w.name }) }));
  navigate(`/?p=${encodeURIComponent(pid)}`);
}

export default function Workflows() {
  const [lang, setLang] = useState<Lang>(initialLang);
  const t = useMemo(() => translator(lang), [lang]);
  const [data, setData] = useState<Data | null>(null);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      const r = await fetch("/api/workflows");
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      setData(await r.json());
    } catch (e) {
      setError(String((e as Error).message || e));
    }
  }, []);
  useEffect(() => {
    load();
    const onShow = () => document.visibilityState === "visible" && load();
    document.addEventListener("visibilitychange", onShow);
    return () => document.removeEventListener("visibilitychange", onShow);
  }, [load]);

  // while runs are queued or running, follow them
  const active = !!data && data.runs.some((r) => r.status === "queued" || r.status === "running");
  useEffect(() => {
    if (!active) return;
    const id = window.setInterval(load, 3000);
    return () => clearInterval(id);
  }, [active, load]);

  const act = async (fn: () => Promise<unknown>) => {
    setError("");
    try {
      await fn();
    } catch (e) {
      setError(String((e as Error).message || e));
    }
    await load();
  };

  const switchLang = (l: Lang) => {
    setLang(l);
    localStorage.setItem("lev.lang", l);
  };

  return (
    <Shell t={t} lang={lang} onLang={switchLang} page="home">
      <main className="home pl-page wf-page">
        <header className="pl-head">
          <h1 className="display">{t("workflows")}</h1>
          <p className="pl-lead">{t("wf_lead")}</p>
          <p className="dim small">{t("wf_how")}</p>
          {error && (
            <p className="err-text" role="alert">
              {t("wf_error", { msg: error })}
            </p>
          )}
        </header>

        <section aria-labelledby="wf-mine-h">
          <div className="sec-h">
            <h2 id="wf-mine-h" className="display">
              {t("wf_mine")}
              {data && <b className="num">{data.workflows.length}</b>}
            </h2>
          </div>
          {!data ? (
            <p className="dim">{t("loading")}</p>
          ) : data.workflows.length === 0 ? (
            <p className="dim">{t("wf_none")}</p>
          ) : (
            <ul className="pl-list">
              {data.workflows.map((w) => (
                <WorkflowCard key={w.name} w={w} t={t} act={act} onStarted={load} />
              ))}
            </ul>
          )}
        </section>

        <section aria-labelledby="wf-runs-h">
          <div className="sec-h">
            <h2 id="wf-runs-h" className="display">
              {t("wf_runs")}
              {data && data.runs.length > 0 && <b className="num">{data.runs.length}</b>}
            </h2>
          </div>
          {data && data.runs.length === 0 && <p className="dim">{t("wf_noRuns")}</p>}
          {data && data.runs.length > 0 && (
            <ul className="wf-runs">
              {data.runs.map((r) => (
                <RunRow key={r.id} r={r} t={t} spec={data.workflows.find((w) => w.name === r.workflow)} />
              ))}
            </ul>
          )}
        </section>
      </main>
    </Shell>
  );
}

function WorkflowCard({
  w,
  t,
  act,
  onStarted,
}: {
  w: Workflow;
  t: T;
  act: (fn: () => Promise<unknown>) => Promise<void>;
  onStarted: () => void;
}) {
  const [running, setRunning] = useState(false);
  return (
    <li className="pl-card wf-card">
      <div className="pl-top">
        <div className="pl-title">
          <h3>{w.name}</h3>
          <span className="pl-tag num">{t("wf_limit", { n: money(w.max_cost_usd) })}</span>
        </div>
      </div>
      <p className="pl-desc">{w.description}</p>
      <div className="wf-io">
        <div>
          <div className="wf-io-h">{t("wf_inputs")}</div>
          <ul>
            {w.inputs.length ? w.inputs.map((x) => <li key={x.name}>{itemLine(x, t, true)}</li>) : <li>{t("wf_nothing")}</li>}
          </ul>
        </div>
        <div>
          <div className="wf-io-h">{t("wf_outputs")}</div>
          <ul>
            {w.outputs.map((x) => (
              <li key={x.name}>{itemLine(x, t, false)}</li>
            ))}
          </ul>
        </div>
      </div>
      <details className="wf-more">
        <summary>{t("wf_steps")}</summary>
        <p className="wf-text">{w.steps}</p>
      </details>
      <div className="pl-meta dim small">
        {w.updated && <span className="num">{t("wf_updated", { when: fmtWhen(w.updated) })}</span>}
        {!!w.assets?.length && <span>{t("wf_assets", { list: w.assets.join(", ") })}</span>}
      </div>
      {running ? (
        <RunPanel w={w} t={t} onClose={() => setRunning(false)} onStarted={onStarted} />
      ) : (
        <div className="pl-actions wf-actions">
          <button
            className="btn btn-line btn-small"
            onClick={() => window.confirm(t("wf_deleteConfirm", { name: w.name })) && act(() => call(`/api/workflows/${encodeURIComponent(w.name)}`, "DELETE"))}
          >
            {t("wf_delete")}
          </button>
          <button className="btn btn-line btn-small" onClick={() => act(() => editInChat(w, t))}>
            {t("wf_edit")}
          </button>
          <button className="btn btn-solid btn-small" onClick={() => setRunning(true)}>
            {t("wf_run")}
          </button>
        </div>
      )}
    </li>
  );
}

function RunPanel({ w, t, onClose, onStarted }: { w: Workflow; t: T; onClose: () => void; onStarted: () => void }) {
  // the first required single-file input takes several files: one run per file, the other inputs shared
  const batch = w.inputs.find((x) => x.kind !== "text" && x.required !== false && !x.many) ?? null;
  const [files, setFiles] = useState<Record<string, File[]>>({});
  const [texts, setTexts] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState("");
  const [err, setErr] = useState("");
  const n = batch ? (files[batch.name]?.length ?? 0) : 1;

  const start = async () => {
    const missing = w.inputs.filter(
      (x) => x.required !== false && (x.kind === "text" ? !texts[x.name]?.trim() : !files[x.name]?.length),
    );
    if (missing.length) return setErr(t("wf_missing", { list: missing.map((x) => kindLabel(x.kind, t)).join(", ") }));
    setErr("");
    try {
      const all = Object.values(files).flat();
      const paths = new Map<File, string>();
      for (const [i, f] of all.entries()) {
        const label = (share: number) =>
          setBusy(t("wf_uploading", { done: i + 1, total: all.length, pct: Math.round(share * 100) }));
        label(0);
        paths.set(f, await uploadRunFile(f, label));
      }
      const shared: Record<string, string | string[]> = {};
      for (const x of w.inputs) {
        if (x.kind === "text") {
          if (texts[x.name]?.trim()) shared[x.name] = texts[x.name].trim();
        } else if (x !== batch && files[x.name]?.length) {
          const got = files[x.name].map((f) => paths.get(f)!);
          shared[x.name] = x.many ? got : got[0];
        }
      }
      const runs = batch ? files[batch.name].map((f) => ({ ...shared, [batch.name]: paths.get(f)! })) : [shared];
      setBusy(t("wf_starting"));
      await call(`/api/workflows/${encodeURIComponent(w.name)}/run`, "POST", { runs });
      onStarted();
      onClose();
    } catch (e) {
      setErr(String((e as Error).message || e));
      setBusy("");
    }
  };

  return (
    <div className="wf-run">
      {w.inputs.map((x) => (
        <label key={x.name} className="wf-field">
          <span className="wf-field-h">
            {kindLabel(x.kind, t)}
            {x.required === false && <span className="dim"> · {t("wf_optional")}</span>}
            {x === batch && <span className="dim"> · {t("wf_batchHint")}</span>}
          </span>
          {x.about && <span className="dim small">{x.about}</span>}
          {x.kind === "text" ? (
            <textarea
              rows={2}
              value={texts[x.name] ?? ""}
              onChange={(e) => setTexts({ ...texts, [x.name]: e.target.value })}
              disabled={!!busy}
            />
          ) : (
            <input
              type="file"
              accept={ACCEPT[x.kind] || undefined}
              multiple={x.many || x === batch}
              disabled={!!busy}
              onChange={(e) => setFiles({ ...files, [x.name]: [...(e.target.files ?? [])] })}
            />
          )}
        </label>
      ))}
      <p className="dim small num">
        {n > 1 ? t("wf_batch", { n, cost: money(w.max_cost_usd), total: money(n * w.max_cost_usd) }) : t("wf_once", { cost: money(w.max_cost_usd) })}
      </p>
      {err && (
        <p className="err-text" role="alert">
          {err}
        </p>
      )}
      <div className="pl-actions wf-actions">
        <button className="btn btn-line btn-small" onClick={onClose} disabled={!!busy}>
          {t("wf_cancel")}
        </button>
        <button className="btn btn-solid btn-small" onClick={start} disabled={!!busy}>
          {busy || t("wf_start")}
        </button>
      </div>
    </div>
  );
}

function RunRow({ r, t, spec }: { r: Run; t: T; spec?: Workflow }) {
  const inputs = Object.values(r.inputs).flat().map(String).join(", ");
  const label = (name: string) => spec?.outputs.find((x) => x.name === name)?.about || name;
  const pid = r.project?.id;
  const ended = r.status === "done" || r.status === "failed"; // while a run goes, its project is the agent's
  return (
    <li className={`wf-row is-${r.status}`}>
      <div className="wf-row-top">
        <span className={`pl-status wst-${r.status}`}>{t(`wf_st_${r.status}` as Key)}</span>
        <b className="wf-row-name">{r.workflow}</b>
        <span className="dim small wf-ins" title={inputs}>
          {inputs}
        </span>
      </div>
      <div className="pl-meta dim small">
        <span className="num">{fmtWhen(r.started || r.queued)}</span>
        {r.seconds != null && <span className="num">{t("wf_took", { time: fmtDur(r.seconds) })}</span>}
        {ended && <span className="num">{t("wf_cost", { n: (r.cost_usd ?? 0).toFixed(2) })}</span>}
        {pid && ended && <a href={`/?p=${encodeURIComponent(pid)}`}>{t("wf_openProject")}</a>}
      </div>
      {r.outputs.some((o) => o.path) && pid && (
        <div className="wf-outs">
          {r.outputs
            .filter((o) => o.path)
            .map((o) =>
              fileKind(o.path!) === "video" ? (
                <video key={o.path} controls preload="none" poster={thumbUrl(pid, o.path!)} src={fileUrl(pid, o.path!)} />
              ) : fileKind(o.path!) === "image" ? (
                <img key={o.path} src={fileUrl(pid, o.path!)} alt={label(o.name)} />
              ) : (
                <a key={o.path} href={fileUrl(pid, o.path!, true)}>
                  {o.path!.split("/").pop()}
                </a>
              ),
            )}
        </div>
      )}
      {r.outputs
        .filter((o) => o.text != null)
        .map((o) => (
          <details key={o.name} className="wf-more">
            <summary>{label(o.name)}</summary>
            <p className="wf-text">{o.text}</p>
          </details>
        ))}
      {r.notes && (
        <details className="wf-more">
          <summary>{t("wf_notes")}</summary>
          <p className="wf-text">{r.notes}</p>
        </details>
      )}
      {r.error && <p className="err-text">{r.error}</p>}
      {!!r.log_tail?.length && (
        <details className="wf-more">
          <summary>{t("wf_log")}</summary>
          <pre className="pl-log">{r.log_tail.join("\n")}</pre>
        </details>
      )}
    </li>
  );
}
