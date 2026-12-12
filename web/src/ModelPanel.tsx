// Models & providers (workspace): pick which service and model the agent uses, add keys, add your own
// OpenAI-compatible provider, fetch a provider's model list, test a model. Backed by /api/providers
// (lev/core/providers.py); keys are sent in but only ever come back masked. "Use this model" goes through
// the websocket ({type:"model"}) so the running session switches too.
import { useEffect, useRef, useState } from "react";
import type { T } from "./common";
import type { Lang } from "./i18n";

type Model = { id: string; vision?: boolean };
type Provider = {
  id: string;
  type: "claude" | "openai";
  name: { zh: string; en: string };
  base_url: string;
  key: string;
  shared_key?: boolean; // hosted 开拍: the server gives this provider a key (used until you add your own)
  ready: boolean;
  builtin: boolean;
  models: Model[];
};

async function api(path: string, method = "GET", body?: object) {
  const r = await fetch(path, {
    method,
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.detail || r.statusText);
  return j;
}

export default function ModelPanel({
  t,
  lang,
  using,
  start,
  error,
  onUse,
  onClose,
}: {
  t: T;
  lang: Lang;
  using: { provider?: string; model?: string };
  start?: string; // open at this provider (e.g. one that still needs a key) instead of the one in use
  error: string;
  onUse: (provider: string, model: string, label: string) => void;
  onClose: () => void;
}) {
  const [list, setList] = useState<Provider[]>([]);
  const [sel, setSel] = useState(start || using.provider || "claude");
  const [model, setModel] = useState(using.model || "");
  const [adding, setAdding] = useState(false);
  const [newId, setNewId] = useState("");
  const [newName, setNewName] = useState("");
  const [url, setUrl] = useState("");
  const [key, setKey] = useState("");
  const [newModel, setNewModel] = useState("");
  const [remote, setRemote] = useState<string[] | null>(null);
  const [note, setNote] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState("");
  const [switching, setSwitching] = useState(false);
  const box = useRef<HTMLDivElement>(null);

  const p = list.find((x) => x.id === sel);
  const name = (x?: Provider) => (x ? x.name[lang] || x.id : "");

  const load = async () => {
    const r = await api("/api/providers");
    setList(r.providers);
    return r.providers as Provider[];
  };
  useEffect(() => {
    load().catch((e) => setNote({ ok: false, text: String(e.message || e) }));
  }, []);
  // switching provider in the list: fill in its address, pick its current / first model
  useEffect(() => {
    if (!p) return;
    setUrl(p.base_url);
    setKey("");
    setRemote(null);
    setNote(null);
    setModel(p.id === using.provider ? using.model || "" : p.type === "claude" ? "" : p.models[0]?.id || "");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sel, list.length]);
  useEffect(() => {
    if (error) {
      setSwitching(false);
      setNote({ ok: false, text: error });
    }
  }, [error]);

  // dialog: focus inside, Tab stays inside, Escape closes, focus goes back afterwards
  useEffect(() => {
    const before = document.activeElement as HTMLElement | null;
    box.current?.querySelector<HTMLElement>(".mp-provs button")?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") return onClose();
      if (e.key !== "Tab" || !box.current) return;
      const els = [...box.current.querySelectorAll<HTMLElement>("button:not(:disabled), input, a[href]")];
      if (!els.length) return;
      const first = els[0], last = els[els.length - 1];
      if (e.shiftKey && document.activeElement === first) (e.preventDefault(), last.focus());
      else if (!e.shiftKey && document.activeElement === last) (e.preventDefault(), first.focus());
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      before?.focus?.();
    };
  }, [onClose]);

  const act = async (what: string, fn: () => Promise<void>) => {
    setBusy(what);
    setNote(null);
    try {
      await fn();
    } catch (e) {
      setNote({ ok: false, text: String((e as Error).message || e) });
    } finally {
      setBusy("");
    }
  };

  const save = () =>
    act("save", async () => {
      await api(`/api/providers/${sel}`, "PUT", { base_url: url, ...(key ? { api_key: key } : {}) });
      setKey("");
      await load();
      setNote({ ok: true, text: t("modelSaved") });
    });
  const saveModels = (models: Model[]) =>
    act("models", async () => {
      await api(`/api/providers/${sel}`, "PUT", { models });
      await load();
    });
  const addModel = (id: string) => {
    id = id.trim();
    if (!id || !p) return;
    setModel(id);
    if (!p.models.some((m) => m.id === id)) saveModels([...p.models, { id }]);
    setNewModel("");
  };
  const fetchRemote = () =>
    act("fetch", async () => {
      setRemote((await api(`/api/providers/${sel}/models`)).models);
    });
  const test = () =>
    act("test", async () => {
      const r = await api(`/api/providers/${sel}/test`, "POST", { model });
      setNote(r.ok ? { ok: true, text: t("modelWorks") } : { ok: false, text: r.error });
    });
  const remove = () => {
    if (!p || !confirm(t("modelRemoveConfirm", { name: name(p) }))) return;
    act("remove", async () => {
      await api(`/api/providers/${sel}`, "DELETE");
      const l = await load();
      if (!l.some((x) => x.id === sel)) setSel("claude");
    });
  };
  const create = () =>
    act("create", async () => {
      const id = newId.trim().toLowerCase();
      await api(`/api/providers/${id}`, "PUT", { name: newName.trim() || id, base_url: "" });
      await load();
      setAdding(false);
      setNewId("");
      setNewName("");
      setSel(id);
    });
  const use = () => {
    if (!p) return;
    setSwitching(true);
    setNote(null);
    onUse(p.id, model, `${name(p)} · ${model || t("modelDefault")}`);
  };

  const models: Model[] = p ? (p.type === "claude" ? [{ id: "" }, ...p.models] : p.models) : [];

  return (
    <div className="modal-bg" onClick={onClose}>
      <div
        className="modal mp"
        ref={box}
        role="dialog"
        aria-modal="true"
        aria-labelledby="mp-title"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mp-head">
          <h2 className="display" id="mp-title">
            {t("modelTitle")}
          </h2>
          <button className="x" onClick={onClose} aria-label={t("close")} title={t("close")}>
            ×
          </button>
        </div>
        <div className="mp-cols">
          <nav className="mp-provs" aria-label={t("modelProviders")}>
            {list.map((x) => (
              <button key={x.id} className={x.id === sel ? "on" : ""} aria-current={x.id === sel} onClick={() => setSel(x.id)}>
                <span className={"mp-dot" + (x.id === using.provider ? " use" : x.ready ? "" : " warn")} aria-hidden="true" />
                <span className="mp-pname">{name(x)}</span>
                {!x.ready ? (
                  <small className="warn">{t("modelNeedsKey")}</small>
                ) : (
                  x.id === using.provider && <small>{t("modelInUse")}</small>
                )}
              </button>
            ))}
            {adding ? (
              <div className="mp-new">
                <input value={newId} onChange={(e) => setNewId(e.target.value)} placeholder={t("modelNewId")} aria-label={t("modelNewId")} />
                <input value={newName} onChange={(e) => setNewName(e.target.value)} placeholder={t("modelNewName")} aria-label={t("modelNewName")} />
                <button className="btn btn-solid btn-small" disabled={!newId.trim() || busy !== ""} onClick={create}>
                  {t("modelAdd")}
                </button>
              </div>
            ) : (
              <button className="mp-add" onClick={() => setAdding(true)}>
                + {t("modelAddProvider")}
              </button>
            )}
          </nav>

          {p && (
            <section className="mp-detail">
              {p.type === "claude" && <p className="dim small">{t("modelClaudeNote")}</p>}
              {
                <div className="mp-form">
                  <label>
                    <span>{p.type === "claude" ? t("modelBaseUrlOptional") : t("modelBaseUrl")}</span>
                    <input
                      value={url}
                      onChange={(e) => setUrl(e.target.value)}
                      placeholder={p.type === "claude" ? "https://api.anthropic.com" : "https://…/v1"}
                      spellCheck={false}
                    />
                  </label>
                  <label>
                    <span>{t("modelKey")}</span>
                    <input
                      type="password"
                      value={key}
                      onChange={(e) => setKey(e.target.value)}
                      placeholder={p.key ? t("modelKeySaved", { key: p.key }) : p.shared_key ? t("modelKeyShared") : t("modelKeyNone")}
                      autoComplete="off"
                      spellCheck={false}
                    />
                  </label>
                  <button
                    className="btn btn-line btn-small"
                    disabled={busy !== "" || (url === p.base_url && !key)}
                    onClick={save}
                  >
                    {t("modelSave")}
                  </button>
                </div>
              }

              <div className="mp-models" role="radiogroup" aria-label={t("modelList")}>
                <div className="mp-label">{t("modelList")}</div>
                {models.map((m) => (
                  <label key={m.id || "default"} className={"mp-model" + (m.id === model ? " on" : "")}>
                    <input type="radio" name="mp-model" checked={m.id === model} onChange={() => setModel(m.id)} />
                    <span>{m.id || t("modelDefault")}</span>
                    {m.vision === false && <small className="dim">{t("modelNoVision")}</small>}
                  </label>
                ))}
              </div>
              {p.type !== "claude" && (
                <div className="mp-addm">
                  <input
                    value={newModel}
                    onChange={(e) => setNewModel(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && addModel(newModel)}
                    placeholder={t("modelAddModel")}
                    aria-label={t("modelAddModel")}
                    spellCheck={false}
                  />
                  <button className="btn btn-line btn-small" disabled={!newModel.trim()} onClick={() => addModel(newModel)}>
                    {t("modelAdd")}
                  </button>
                  <button className="btn btn-line btn-small" disabled={!p.ready || busy !== ""} onClick={fetchRemote}>
                    {busy === "fetch" ? t("modelFetching") : t("modelFetch")}
                  </button>
                </div>
              )}
              {remote && (
                <div className="mp-remote">
                  <p className="dim small">{t("modelRemoteHint")}</p>
                  <div>
                    {remote.map((id) => (
                      <button key={id} className="chip-btn" disabled={p.models.some((m) => m.id === id)} onClick={() => addModel(id)}>
                        {id}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              <p className="dim small">{t("modelSwitchNote")}</p>
              {note && (
                <p className={"small " + (note.ok ? "mp-ok" : "err-text")} role="status">
                  {note.text}
                </p>
              )}
              <div className="mp-actions">
                {(!p.builtin || p.key) && (
                  <button className="btn btn-line btn-small mp-remove" disabled={busy !== ""} onClick={remove}>
                    {p.builtin ? t("modelReset") : t("modelRemove")}
                  </button>
                )}
                <button className="btn btn-line btn-small" disabled={!p.ready || busy !== "" || (p.type !== "claude" && !model)} onClick={test}>
                  {busy === "test" ? t("modelTesting") : t("modelTest")}
                </button>
                <button
                  className="btn btn-solid btn-small"
                  disabled={!p.ready || switching || (p.type !== "claude" && !model)}
                  onClick={use}
                >
                  {switching ? t("modelUsing") : t("modelUse")}
                </button>
              </div>
            </section>
          )}
        </div>
      </div>
    </div>
  );
}
