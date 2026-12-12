// Memory, in the settings menu (Side.tsx → Shell.tsx): what the user asked 开拍 to remember (lev/memory.py via
// /api/memory), one small text each. 开拍 saves one only when asked ("remember …"); here the user reads them,
// changes the name or the text, deletes one, or writes one by hand. They are plain files in ~/lev/memory.
import { useEffect, useRef, useState } from "react";
import type { T } from "./common";

type Mem = { name: string; text: string; updated?: string };
type Row = Mem & { was: string; dirty: boolean; busy?: boolean; error?: string };

const put = (body: object) =>
  fetch("/api/memory", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

export default function Memory({ t, onClose }: { t: T; onClose: () => void }) {
  const [rows, setRows] = useState<Row[] | null>(null);
  const [dir, setDir] = useState("");
  const [draft, setDraft] = useState({ name: "", text: "" });
  const [adding, setAdding] = useState(false);
  const [error, setError] = useState("");
  const dialog = useRef<HTMLDivElement>(null);

  const load = () =>
    fetch("/api/memory")
      .then((r) => r.json())
      .then((r) => {
        setRows((r.memories ?? []).map((m: Mem) => ({ ...m, was: m.name, dirty: false })).reverse());
        setDir(r.dir ?? "");
      })
      .catch(() => setRows([]));
  useEffect(() => {
    void load();
    const esc = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", esc);
    dialog.current?.querySelector<HTMLElement>("textarea, button")?.focus();
    return () => document.removeEventListener("keydown", esc);
  }, []);

  const edit = (was: string, patch: Partial<Row>) => setRows((xs) => (xs ?? []).map((x) => (x.was === was ? { ...x, ...patch } : x)));
  const fail = async (r: Response) => (await r.json().catch(() => ({})))?.detail || `HTTP ${r.status}`;

  const save = async (row: Row) => {
    edit(row.was, { busy: true, error: "" });
    const r = await put({ name: row.name, text: row.text, was: row.was }).catch(() => null);
    if (!r?.ok) return edit(row.was, { busy: false, error: r ? await fail(r) : t("mem_failed") });
    await load();
  };
  const remove = async (row: Row) => {
    if (!window.confirm(t("mem_confirmDelete", { x: row.was }))) return;
    await fetch(`/api/memory?name=${encodeURIComponent(row.was)}`, { method: "DELETE" }).catch(() => {});
    await load();
  };
  const add = async () => {
    if (!draft.text.trim()) return;
    setAdding(true);
    setError("");
    const r = await put(draft).catch(() => null);
    setAdding(false);
    if (!r?.ok) return setError(r ? await fail(r) : t("mem_failed"));
    setDraft({ name: "", text: "" });
    await load();
  };

  return (
    <div className="modal-bg" onClick={onClose}>
      <div className="modal mem" ref={dialog} role="dialog" aria-modal="true" aria-labelledby="mem-title" onClick={(e) => e.stopPropagation()}>
        <h2 className="display" id="mem-title">
          {t("side_memory")}
        </h2>
        <p className="dim small">{t("mem_lead")}</p>
        <div className="modal-body mem-body">
          <div className="mem-row mem-new">
            <input value={draft.name} placeholder={t("mem_namePh")} aria-label={t("mem_namePh")} onChange={(e) => setDraft({ ...draft, name: e.target.value })} />
            <textarea rows={2} value={draft.text} placeholder={t("mem_textPh")} aria-label={t("mem_textPh")} onChange={(e) => setDraft({ ...draft, text: e.target.value })} />
            <div className="mem-acts">
              {error && <span className="err-text small">{error}</span>}
              <button type="button" className="btn btn-solid btn-small" disabled={adding || !draft.text.trim()} onClick={add}>
                {t("mem_add")}
              </button>
            </div>
          </div>
          {rows === null ? (
            <p className="dim">{t("loading")}</p>
          ) : rows.length === 0 ? (
            <p className="dim">{t("mem_none")}</p>
          ) : (
            rows.map((row) => (
              <div className="mem-row" key={row.was}>
                <input value={row.name} aria-label={t("mem_namePh")} onChange={(e) => edit(row.was, { name: e.target.value, dirty: true })} />
                <textarea
                  rows={Math.min(8, Math.max(2, row.text.split("\n").length))}
                  value={row.text}
                  aria-label={row.was}
                  onChange={(e) => edit(row.was, { text: e.target.value, dirty: true })}
                />
                <div className="mem-acts">
                  {row.error && <span className="err-text small">{row.error}</span>}
                  <span className="dim small num">{(row.updated ?? "").slice(0, 10)}</span>
                  <button type="button" className="btn btn-line btn-small" onClick={() => remove(row)}>
                    {t("mem_delete")}
                  </button>
                  <button type="button" className="btn btn-solid btn-small" disabled={!row.dirty || row.busy || !row.text.trim()} onClick={() => save(row)}>
                    {t("mem_save")}
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
        <div className="mem-foot">
          <span className="dim small">{dir && t("mem_dir", { x: dir })}</span>
          <button type="button" className="btn btn-line btn-small" onClick={onClose}>
            {t("close")}
          </button>
        </div>
      </div>
    </div>
  );
}
