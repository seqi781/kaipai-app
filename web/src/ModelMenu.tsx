// Model switch in the chat box (Desk and Canvas, App.tsx): the model in use on a button next to Send. Its menu
// lists every provider's models to switch with one click (through the websocket, like the full panel). A provider
// that still needs a key, one with no model yet, and "Manage providers…" open the full panel (ModelPanel.tsx).
import { useEffect, useRef, useState, type KeyboardEvent as ReactKeyboardEvent } from "react";
import type { T } from "./common";
import type { Lang } from "./i18n";

type Provider = {
  id: string;
  type: "claude" | "openai";
  name: { zh: string; en: string };
  ready: boolean;
  models: { id: string }[];
};
type Current = { provider: string; model: string };

export default function ModelMenu({
  t,
  lang,
  status,
  disabled,
  onUse,
  onManage,
}: {
  t: T;
  lang: Lang;
  status: { provider?: string; model?: string }; // what the running agent reports
  disabled: boolean;
  onUse: (provider: string, model: string, label: string) => void;
  onManage: (provider?: string) => void;
}) {
  const [open, setOpen] = useState(false);
  const [list, setList] = useState<Provider[]>([]);
  const [cur, setCur] = useState<Current | null>(null); // the saved choice ("" = the provider's default)
  const box = useRef<HTMLDivElement>(null);
  const btn = useRef<HTMLButtonElement>(null);

  // names for the button; again on opening (keys and models may have changed in the full panel) and after a switch
  useEffect(() => {
    fetch("/api/providers")
      .then((r) => r.json())
      .then((r) => {
        setList(r.providers ?? []);
        setCur(r.current ?? null);
      })
      .catch(() => {});
  }, [open, status.provider, status.model]);

  // a click outside or Escape closes; the model in use gets the focus (like the theme menu)
  useEffect(() => {
    if (!open) return;
    const menu = box.current;
    (menu?.querySelector<HTMLElement>('.mm-menu [aria-current="true"]') ?? menu?.querySelector<HTMLElement>(".mm-menu button"))?.focus();
    const down = (e: PointerEvent) => {
      if (!box.current?.contains(e.target as Node)) setOpen(false);
    };
    const key = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      setOpen(false);
      btn.current?.focus();
    };
    document.addEventListener("pointerdown", down);
    document.addEventListener("keydown", key);
    return () => {
      document.removeEventListener("pointerdown", down);
      document.removeEventListener("keydown", key);
    };
  }, [open, list.length]);

  const name = (p: Provider) => p.name[lang] || p.id;
  // until the agent has started and reported, the saved choice
  const pid = status.provider || cur?.provider;
  const running = list.find((p) => p.id === pid);
  const shown = status.model || (cur && cur.provider === pid ? cur.model : "") || t("modelDefault");
  const label = running ? `${name(running)} · ${shown}` : status.model || "—";

  const pick = (p: Provider, m: string) => {
    setOpen(false);
    btn.current?.focus();
    if (cur && p.id === cur.provider && m === cur.model) return;
    onUse(p.id, m, `${name(p)} · ${m || t("modelDefault")}`);
  };
  const manage = (pid?: string) => {
    setOpen(false);
    onManage(pid);
  };
  // ↑/↓ walk the menu's buttons
  const arrows = (e: ReactKeyboardEvent) => {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    e.preventDefault();
    const els = [...(box.current?.querySelectorAll<HTMLElement>(".mm-menu button") ?? [])];
    const i = els.indexOf(document.activeElement as HTMLElement);
    els[(i + (e.key === "ArrowDown" ? 1 : -1) + els.length) % els.length]?.focus();
  };

  return (
    <div className="mm" ref={box}>
      <button
        ref={btn}
        type="button"
        className="mm-btn"
        aria-haspopup="dialog"
        aria-expanded={open}
        title={t("modelChange")}
        disabled={disabled}
        onClick={() => setOpen(!open)}
      >
        <span className="mm-label">{label}</span>
        <span aria-hidden="true">▾</span>
      </button>
      {open && (
        <div className="mm-menu" role="dialog" aria-label={t("modelChange")} onKeyDown={arrows}>
          {list.map((p) => {
            const ids = [...(p.type === "claude" ? [""] : []), ...p.models.map((m) => m.id)];
            if (cur && p.id === cur.provider && cur.model && !ids.includes(cur.model)) ids.push(cur.model);
            return (
              <div key={p.id} className="mm-group" role="group" aria-label={name(p)}>
                <div className="mm-head" aria-hidden="true">
                  {name(p)}
                  {!p.ready && <small>{t(p.type === "claude" ? "modelNeedsLogin" : "modelNeedsKey")}</small>}
                </div>
                {p.ready &&
                  ids.map((m) => {
                    const on = !!cur && p.id === cur.provider && m === cur.model;
                    return (
                      <button key={m || "default"} type="button" aria-current={on} onClick={() => pick(p, m)}>
                        {m || t("modelDefault")}
                      </button>
                    );
                  })}
                {(!p.ready || ids.length === 0) && (
                  <button type="button" className="mm-setup" onClick={() => manage(p.id)}>
                    {p.ready ? t("modelPickOne") : t(p.type === "claude" ? "modelSetLogin" : "modelSetKey")}
                  </button>
                )}
              </div>
            );
          })}
          <button type="button" className="mm-manage" onClick={() => manage()}>
            {t("modelManage")}
          </button>
        </div>
      )}
    </div>
  );
}
