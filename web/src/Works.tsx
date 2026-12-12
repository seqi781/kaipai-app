// A project's finished videos (lev/works.py via /api/works?project=…), apart from the cut versions (the drafts).
// The shelf (Shelf.tsx) shows them.
import { useEffect, useState } from "react";
import type { Work } from "./Stage";

export type ProjectWork = Omit<Work, "project" | "project_name"> & { sample_of?: string | null };

/** The project's finished videos; asks again when `key` changes (the output folder changed). */
export function useWorks(project: string, key: string) {
  const [works, setWorks] = useState<ProjectWork[]>([]);
  const [loaded, setLoaded] = useState(false);
  const [n, setN] = useState(0);
  useEffect(() => {
    if (!project) return;
    let off = false;
    fetch(`/api/works?project=${encodeURIComponent(project)}`)
      .then((r) => (r.ok ? r.json() : { works: [] }))
      .then((r) => !off && (setWorks(r.works ?? []), setLoaded(true)))
      .catch(() => !off && setLoaded(true));
    return () => {
      off = true;
    };
  }, [project, key, n]);
  return { works, loaded, reload: () => setN((x) => x + 1) };
}
