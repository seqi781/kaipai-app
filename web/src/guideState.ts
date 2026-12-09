// The first-run guide's state (Guide.tsx), shared with the pages that take part (Home.tsx adds the sample media).
// Kept in localStorage so it carries from the home page into the project; the "lev-guide" event tells this tab.
import { useEffect, useState } from "react";

export type GuideState = {
  step: string;
  samples?: "loading" | "ok" | "failed"; // the sample media: downloading, in the project, couldn't download
  project?: string; // the project the guide went into
};

const KEY = "lev.guide";

export function readGuide(): GuideState | null {
  try {
    const g = JSON.parse(localStorage.getItem(KEY) ?? "null");
    return g && typeof g.step === "string" ? g : null;
  } catch {
    return null;
  }
}

export function writeGuide(g: GuideState | null) {
  if (g) localStorage.setItem(KEY, JSON.stringify(g));
  else localStorage.removeItem(KEY);
  window.dispatchEvent(new Event("lev-guide"));
}

export function updateGuide(patch: Partial<GuideState>) {
  const g = readGuide();
  if (g) writeGuide({ ...g, ...patch });
}

export const startGuide = () => writeGuide({ step: "intro" });

export function useGuide(): GuideState | null {
  const [g, setG] = useState(readGuide);
  useEffect(() => {
    const on = () => setG(readGuide());
    window.addEventListener("lev-guide", on);
    window.addEventListener("storage", on);
    return () => {
      window.removeEventListener("lev-guide", on);
      window.removeEventListener("storage", on);
    };
  }, []);
  return g;
}
