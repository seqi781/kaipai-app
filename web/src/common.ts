// Small helpers shared by the home page and the workspace.
import { initialLang, type Key, type translator } from "./i18n";

export type T = ReturnType<typeof translator>;

export type Project = {
  id: string;
  name: string;
  path: string;
  created?: string;
  opened?: string;
  media?: number;
  output?: number;
  cover?: string | null;
  category?: string | null;
  draft?: boolean; // files added on the home page, not started yet (removed after a day)
  tutorial?: string | number | null; // installed from a tutorial pack (lev/tutorial): its id
};

export const CATEGORIES = ["vlog", "talk", "ad", "montage", "event", "tutorial", "other"] as const;

/** Translated category label ("" when unknown / not named yet). */
export function catLabel(t: T, category?: string | null) {
  return category && (CATEGORIES as readonly string[]).includes(category) ? t(`cat_${category}` as Key) : "";
}

export const fileUrl = (project: string, path: string, download = false) =>
  `/api/file?project=${encodeURIComponent(project)}&path=${encodeURIComponent(path)}${download ? "&download=1" : ""}`;

/** A frame of a video (at t seconds; the timeline shows each segment's in point) or an image, 480px wide. */
export const thumbUrl = (project: string, path: string, version: number | string = "", t?: number) =>
  `/api/thumb?project=${encodeURIComponent(project)}&path=${encodeURIComponent(path)}${version ? `&v=${version}` : ""}` +
  (t != null ? `&t=${Math.max(0, t).toFixed(2)}` : "");

export function fileKind(name: string): "video" | "audio" | "image" | "other" {
  const ext = name.split(".").pop()?.toLowerCase() ?? "";
  if (["mp4", "mov", "m4v", "webm", "mkv", "avi", "flv"].includes(ext)) return "video";
  if (["mp3", "wav", "m4a", "aac", "flac", "ogg", "opus"].includes(ext)) return "audio";
  if (["jpg", "jpeg", "png", "gif", "webp", "bmp"].includes(ext)) return "image";
  return "other";
}

export function fmtSize(bytes: number) {
  if (bytes >= 1e9) return `${(bytes / 1e9).toFixed(1)} GB`;
  if (bytes >= 1e6) return `${(bytes / 1e6).toFixed(1)} MB`;
  return `${Math.max(1, Math.round(bytes / 1e3))} KB`;
}

/** 75.4 -> "1:15" */
export function fmtDur(secs: number) {
  const n = Math.round(secs);
  return `${Math.floor(n / 60)}:${String(n % 60).padStart(2, "0")}`;
}

/** "2026-12-07T15:30:12+08:00" -> "12/7 15:30" (local time) */
export function fmtWhen(iso?: string) {
  if (!iso) return "";
  const d = new Date(iso);
  if (isNaN(d.getTime())) return "";
  return `${d.getMonth() + 1}/${d.getDate()} ${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
}

/** PUT one file into <project>/media with progress; resolves to the saved name. */
export function uploadFile(project: string, file: File, onProgress: (loaded: number) => void, signal?: AbortSignal) {
  return new Promise<string>((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    signal?.addEventListener("abort", () => xhr.abort());
    xhr.onabort = () => reject(new Error("upload cancelled"));
    // lang: the language the server writes the media descriptions in
    xhr.open(
      "PUT",
      `/api/upload?project=${encodeURIComponent(project)}&name=${encodeURIComponent(file.name)}&lang=${initialLang()}`,
    );
    xhr.upload.onprogress = (e) => onProgress(e.loaded);
    xhr.onerror = () => reject(new Error("upload failed"));
    xhr.onload = () => {
      if (xhr.status >= 300) return reject(new Error(`HTTP ${xhr.status}`));
      try {
        resolve(JSON.parse(xhr.responseText).name);
      } catch {
        resolve(file.name);
      }
    };
    xhr.send(file);
  });
}

/** First message typed on the home page, sent by the workspace once it connects. */
export const PENDING_KEY = "lev.pending";

// the open-source repository: where people who can use a command line run 开拍 on their own computer
export const GITHUB = "https://github.com/seqi781/kaipai-app";
