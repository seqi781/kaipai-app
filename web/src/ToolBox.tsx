// "Toolbox" in the top bar (Shell.tsx): the parts 开拍 makes videos with — workflows, the knowledge base, plugins —
// in one menu, so the bar itself is about what you make (projects, ideas). Click or Enter opens it; Escape or a
// click outside closes it; on one of those pages the button is marked current.
import { useEffect, useRef, useState } from "react";
import type { T } from "./common";

const Icon = ({ d, always = false }: { d: string; always?: boolean }) => (
  <svg className={always ? "tb-ic" : "nav-ic"} width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d={d} />
  </svg>
);

const ITEMS = [
  { key: "workflows", href: "/?page=workflows", label: "workflows", d: "M3.5 3.5h7v7h-7zM13.5 13.5h7v7h-7zM10.5 7h3a4 4 0 0 1 4 4v2.5" },
  {
    key: "knowledge",
    href: "/?page=knowledge",
    label: "kb_nav",
    d: "M8 6.6l8.1 1.3M7 8.3l4 7.8M17.2 10.1l-4.2 6.1M6 4.2a2.2 2.2 0 1 1 0 4.4a2.2 2.2 0 1 1 0-4.4zM18 6a2.2 2.2 0 1 1 0 4.4A2.2 2.2 0 1 1 18 6zM12 15.6a2.2 2.2 0 1 1 0 4.4a2.2 2.2 0 1 1 0-4.4z",
  },
  {
    key: "plugins",
    href: "/?page=plugins",
    label: "plugins",
    d: "M10 4.5a2 2 0 1 1 4 0V6h3.5a1 1 0 0 1 1 1v3.5H17a2 2 0 1 0 0 4h1.5V18a1 1 0 0 1-1 1H14v-1.5a2 2 0 1 0-4 0V19H6.5a1 1 0 0 1-1-1v-3.5H7a2 2 0 1 0 0-4H5.5V7a1 1 0 0 1 1-1H10z",
  },
] as const;

export default function ToolBox({ t, current }: { t: T; current: string | null }) {
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => !box.current?.contains(e.target as Node) && setOpen(false);
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setOpen(false);
        box.current?.querySelector<HTMLElement>(".tb-btn")?.focus();
      }
    };
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onKey);
    box.current?.querySelector<HTMLElement>(".tb-menu a")?.focus();
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("keydown", onKey);
    };
  }, [open]);
  return (
    <div className="tb" ref={box}>
      <button
        type="button"
        className={"nav-btn tb-btn" + (current ? " is-current" : "")}
        aria-expanded={open}
        aria-haspopup="true"
        title={t("nav_tools")}
        onClick={() => setOpen(!open)}
      >
        <Icon d="M4 8h16v11H4zM9 8V5.5h6V8M4 12.5h16" />
        <span className="nav-t">{t("nav_tools")}</span>
        <span className="tb-caret" aria-hidden="true">
          ▾
        </span>
      </button>
      {open && (
        <div className="tb-menu">
          {ITEMS.map((x) => (
            <a key={x.key} href={x.href} aria-current={current === x.key ? "page" : undefined}>
              <Icon d={x.d} always />
              {t(x.label)}
            </a>
          ))}
        </div>
      )}
    </div>
  );
}
