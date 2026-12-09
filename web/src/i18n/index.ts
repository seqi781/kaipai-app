import en from "./en.json";
import zh from "./zh.json";

export type Lang = "zh" | "en";
export type Key = keyof typeof en;

const dicts: Record<Lang, Record<Key, string>> = { en, zh };

export function initialLang(): Lang {
  const saved = localStorage.getItem("lev.lang");
  if (saved === "zh" || saved === "en") return saved;
  return "zh"; // never picked: Chinese (switch in the top bar or the guide's subtitle bar)
}

export function translator(lang: Lang) {
  return (key: Key, vars: Record<string, string | number> = {}) =>
    dicts[lang][key].replace(/\{(\w+)\}/g, (_, k) => String(vars[k] ?? ""));
}
