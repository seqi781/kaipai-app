// Hosted 开拍 (lev/hosted) is for everyday use: plugins and workflows are left to people who run 开拍 on their own
// computer. Signed-in users who aren't admins get this note when they reach for them, with the open-source project.
import { useEffect, useMemo, useState } from "react";
import { GITHUB } from "./common";
import { initialLang, translator } from "./i18n";

export type HostedMe = { name: string; admin: boolean } | null; // null: not hosted 开拍 (or not signed in)

let asked: Promise<HostedMe> | null = null;
export function hostedMe(): Promise<HostedMe> {
  asked ??= fetch("/api/hosted/me")
    .then((r) => (r.ok ? r.json() : null))
    .then((r) => (r?.name ? { name: String(r.name), admin: !!r.admin } : null))
    .catch(() => null);
  return asked;
}

// undefined while asking; true: hosted and not an admin (plugins and workflows aren't offered)
export function useLimited(): boolean | undefined {
  const [limited, setLimited] = useState<boolean | undefined>(undefined);
  useEffect(() => {
    hostedMe().then((me) => setLimited(!!me && !me.admin));
  }, []);
  return limited;
}

export default function SelfHost({ onClose }: { onClose: () => void }) {
  const t = useMemo(() => translator(initialLang()), []);
  useEffect(() => {
    const esc = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", esc);
    return () => document.removeEventListener("keydown", esc);
  }, [onClose]);
  return (
    <div className="modal-bg" onClick={onClose}>
      <div className="modal" role="dialog" aria-modal="true" aria-labelledby="sh-title" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 440 }}>
        <h2 className="display" id="sh-title">
          {t("sh_title")}
        </h2>
        <p className="dim">{t("sh_body")}</p>
        <div style={{ display: "flex", gap: 10, marginTop: 18 }}>
          <a className="btn btn-solid btn-small" href={GITHUB} target="_blank" rel="noreferrer">
            {t("sh_github")} ↗
          </a>
          <button type="button" className="btn btn-line btn-small" autoFocus onClick={onClose}>
            {t("sh_ok")}
          </button>
        </div>
      </div>
    </div>
  );
}
