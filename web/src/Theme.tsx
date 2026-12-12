// Colour themes for every page: night blue (default), black, and four light ones.
// "system" follows the computer: light → day, dark → night. Saved in this browser (localStorage lev.theme);
// an unknown saved value falls back to night. The colours are in theme.css (html[data-theme]).
import { useEffect, useLayoutEffect, useRef, useState } from "react";
import type { T } from "./common";
import "./theme.css";

// bg and accent only draw the little swatches in the picker
export const THEMES = [
  { id: "night", key: "themeNight", dark: true, bg: "#070a16", accent: "#1534d1" },
  { id: "black", key: "themeBlack", dark: true, bg: "#0b0b0c", accent: "#d0172a" },
  { id: "day", key: "themeDay", dark: false, bg: "#f3f5fa", accent: "#1534d1" },
  { id: "paper", key: "themePaper", dark: false, bg: "#f5efe4", accent: "#a8431c" },
  { id: "mint", key: "themeMint", dark: false, bg: "#eef5f3", accent: "#0b7564" },
  { id: "fog", key: "themeFog", dark: false, bg: "#f2f2f3", accent: "#18181b" },
] as const;
export type ThemeId = (typeof THEMES)[number]["id"];
type Choice = ThemeId | "system";

const KEY = "lev.theme";
const saved = (): Choice => {
  const v = localStorage.getItem(KEY);
  return v === "system" || THEMES.some((x) => x.id === v) ? (v as Choice) : "night";
};
const osDark = () => matchMedia("(prefers-color-scheme: dark)");

/** The chosen theme, applied to the whole page (html[data-theme]). */
export function useTheme() {
  const [choice, setChoice] = useState<Choice>(saved);
  const [dark, setDark] = useState(() => osDark().matches);
  useEffect(() => {
    if (choice !== "system") return;
    const m = osDark();
    const change = () => setDark(m.matches);
    change();
    m.addEventListener("change", change);
    return () => m.removeEventListener("change", change);
  }, [choice]);
  const theme: ThemeId = choice === "system" ? (dark ? "night" : "day") : choice;
  useLayoutEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);
  const pick = (c: Choice) => {
    localStorage.setItem(KEY, c);
    setChoice(c);
  };
  return { choice, pick };
}

export function Swatch({ id }: { id: Choice }) {
  if (id === "system")
    return (
      <span className="sw" style={{ background: "linear-gradient(135deg, #f3f5fa 50%, #070a16 50%)" }} aria-hidden="true" />
    );
  const th = THEMES.find((x) => x.id === id)!;
  return (
    <span className="sw" style={{ background: th.bg }} aria-hidden="true">
      <i style={{ background: th.accent }} />
    </span>
  );
}

export function ThemePicker({ t, choice, onPick }: { t: T; choice: Choice; onPick: (c: Choice) => void }) {
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  const btn = useRef<HTMLButtonElement>(null);

  // stays open while trying themes; closes on a click outside or Escape
  useEffect(() => {
    if (!open) return;
    box.current?.querySelector<HTMLElement>('[aria-checked="true"]')?.focus();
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
  }, [open]);

  const item = (id: Choice, label: string) => (
    <button key={id} type="button" role="radio" aria-checked={choice === id} onClick={() => onPick(id)}>
      <Swatch id={id} />
      {label}
    </button>
  );

  return (
    <div className="theme" ref={box}>
      <button
        ref={btn}
        type="button"
        className="theme-btn"
        aria-haspopup="true"
        aria-expanded={open}
        aria-label={t("theme")}
        title={t("theme")}
        onClick={() => setOpen(!open)}
      >
        <Swatch id={choice} />
      </button>
      {open && (
        <div className="theme-menu" role="radiogroup" aria-label={t("theme")}>
          {item("system", t("themeSystem"))}
          <h3>{t("themeDark")}</h3>
          {THEMES.filter((x) => x.dark).map((x) => item(x.id, t(x.key)))}
          <h3>{t("themeLight")}</h3>
          {THEMES.filter((x) => !x.dark).map((x) => item(x.id, t(x.key)))}
        </div>
      )}
    </div>
  );
}
