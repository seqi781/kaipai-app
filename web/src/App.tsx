// A project (/?p=<project id>): the conversation with 开拍, alone in the middle of the page. Everything it makes
// shows in the conversation where it was made (Talk.tsx): each version of the cut as a player with Export, the
// finished videos, the files added, the background agents. Opening a project shows its saved conversation.
// "Videos · n" at the top right lays everything the project has made over the conversation (Shelf.tsx).
import { useCallback, useEffect, useMemo, useRef, useState, type DragEvent } from "react";
import Shell from "./Shell";
import Markdown from "./Markdown";
import ModelPanel from "./ModelPanel";
import Shelf, { type ShelfOpen } from "./Shelf";
import { useWorks } from "./Works";
import ModelMenu from "./ModelMenu";
import { CrewCards, CutCard, MadeMedia, MediaStrip, useVersions, type SavedItem, type SavedTurn, type Session, type Version } from "./Talk";
import { PublishCopy, shortTool as toolName, useCrew } from "./Crew";
import "./crew.css";
import { initialLang, translator, type Lang } from "./i18n";
import {
  PENDING_KEY,
  catLabel,
  fileKind,
  fileUrl,
  uploadFile,
  type Project,
  type T,
} from "./common";

// ---- types ----

type Item =
  | { kind: "user"; text: string; steer?: "queued" | "passed" } // steer: said while 开拍 was working
  | { kind: "assistant"; text: string; streaming: boolean }
  | { kind: "tool"; id: string; call: string; result?: string[]; isError?: boolean; pending: boolean }
  | {
      kind: "approval";
      id: string;
      tool: string;
      summary: string;
      detail: string;
      reason: string;
      state: "pending" | "approved" | "denied" | "cancelled";
      question?: string; // ask_user: 开拍's question, its choices, and what was answered
      options?: string[];
      answer?: string;
    }
  | { kind: "error"; text: string }
  | { kind: "notice"; text: string }
  | { kind: "video"; name: string; url: string }
  | { kind: "cut"; v: string } // a version of the cut, right after the call that made it
  | { kind: "media"; names: string[] } // files added to the project
  | { kind: "made"; names: string[]; agent?: boolean }; // material a tool made, right after its call (agent: a background agent's)

type Status = {
  provider?: string;
  model?: string;
  core?: string;
  mode?: string;
  context_pct?: number | null;
  cost_usd?: number;
};

// media/ files also carry what the media index knows (once analysed)
type FileInfo = {
  name: string;
  size: number;
  mtime?: number;
  kind?: string | null;
  duration?: number | null;
  width?: number | null;
  height?: number | null;
  summary?: string;
};
type Upload = { id: number; name: string; loaded: number; total: number; error?: string };
type Conn = "connecting" | "open" | "closed";

// ---- the saved conversation, as the chat shows it when the project opens: your turns in time order, each version
// of the cut right after the call that made it, each finished video at the end of its turn ----

function historyItems(sessions: Session[], project: string, outputs: Set<string>, media: Set<string>, t: T): Item[] {
  const out: Item[] = [];
  const time = (x?: string | null) => Date.parse(x ?? "") || 0;
  const startsAgents = (tu: SavedTurn) => tu.items.some((it) => it.kind === "tool" && /task_start$/.test(it.name ?? ""));
  // a background agent's turn shows inside the turn that started it, right after its last task_start; one started
  // from elsewhere (the CLI …) in time order with the rest
  type Turn = { turn: SavedTurn; agent?: Session };
  const mine: Turn[] = sessions.filter((x) => !x.task).flatMap((x) => x.turns.map((turn) => ({ turn })));
  const inside = new Map<SavedTurn, Turn[]>();
  const loose: Turn[] = [];
  for (const x of sessions.filter((y) => y.task))
    for (const turn of x.turns) {
      const at = time(turn.started);
      const host = mine.find((m) => startsAgents(m.turn) && at >= time(m.turn.started) - 2000 && at <= time(m.turn.ended) + 2000);
      if (host) inside.set(host.turn, [...(inside.get(host.turn) ?? []), { turn, agent: x }]);
      else loose.push({ turn, agent: x });
    }
  const byTime = (a: Turn, b: Turn) => time(a.turn.started) - time(b.turn.started);
  const shown = new Set<string>(); // a version or video shows once
  const play = ({ turn, agent }: Turn) => {
    const cut = (v: string) => {
      if (shown.has(v)) return;
      shown.add(v);
      out.push({ kind: "cut", v });
    };
    const made = (paths?: string[]) => {
      const names = (paths ?? []).map(mediaName).filter((n) => media.has(n) && fileKind(n) !== "other" && !shown.has(`media/${n}`));
      names.forEach((n) => shown.add(`media/${n}`));
      if (names.length) out.push({ kind: "made", names });
    };
    out.push(agent ? { kind: "notice", text: t("rp_agent", { title: agent.title || agent.task || "" }) } : { kind: "user", text: turn.request });
    const cuts = new Set(turn.made?.cuts ?? []);
    const agents = (inside.get(turn) ?? []).sort(byTime);
    const last = agents.length ? turn.items.map((it) => it.kind === "tool" && /task_start$/.test(it.name ?? "")).lastIndexOf(true) : -1;
    turn.items.forEach((it, k) => {
      out.push(
        it.kind === "text"
          ? { kind: "assistant", text: it.text, streaming: false }
          : it.kind === "user"
            ? { kind: "user", text: it.text, steer: "passed" }
            : { kind: "tool", id: `h${out.length}`, call: it.call, result: it.result, isError: it.error, pending: false },
      );
      const v = madeVersion(it);
      if (v && cuts.has(v)) cut(v);
      if (it.kind === "tool") made(it.media);
      if (k === last) agents.forEach(play);
    });
    made(turn.made?.media); // no call known for it (also every conversation saved before calls kept theirs)
    for (const c of cuts) cut(c); // made some other way: at the end of its turn
    for (const o of turn.made?.outputs ?? []) {
      const name = o.replace(/^output\//, "");
      if (!outputs.has(name) || shown.has(o)) continue;
      shown.add(o);
      out.push({ kind: "video", name, url: fileUrl(project, `output/${name}`) });
    }
    if (turn.status === "error" && turn.error) out.push({ kind: "error", text: turn.error });
  };
  [...mine, ...loose].sort(byTime).forEach(play);
  return out;
}

const mediaName = (path: string) => path.replace(/^media\//, "");

/** The version a cut_propose / cut_edit call made ("v3 · 12 segs · …", the first line of its result). */
const versionIn = (result?: string[]) => /^(v\d+) · /.exec(result?.[0] ?? "")?.[1];
function madeVersion(it: SavedItem): string | undefined {
  if (it.kind !== "tool" || it.error || !/cut_(propose|edit)$/.test(it.name ?? "")) return undefined;
  return versionIn(it.result);
}

function shortTool(name: string) {
  return name.startsWith("mcp__") ? name.split("__").slice(1).join(".") : name;
}

/** Is this the cut plugin's tool? ("mcp__cut__cut_propose", whatever prefix the plugin's server gets) */
const isCutTool = (name: string | undefined, tool: "cut_propose" | "cut_edit" | "cut_export") => !!name?.endsWith(`__${tool}`);
/** A tool that saves a new version of the cut: a whole one (cut_propose) or a few changes (cut_edit). */
const makesCut = (name: string | undefined) => isCutTool(name, "cut_propose") || isCutTool(name, "cut_edit");

function MediaView({ kind, src }: { kind: string; src: string }) {
  if (kind === "video") return <video className="player" src={src} controls preload="metadata" />;
  if (kind === "audio") return <audio className="player-audio" src={src} controls preload="metadata" />;
  if (kind === "image") return <img className="player" src={src} alt="" />;
  return null;
}

// ---- app ----

export default function App() {
  const [lang, setLang] = useState<Lang>(initialLang);
  const t = useMemo(() => translator(lang), [lang]);
  const [items, setItems] = useState<Item[]>([]);
  const [conn, setConn] = useState<Conn>("connecting");
  const [status, setStatus] = useState<Status>({});
  const [working, setWorking] = useState(false);
  const [stopping, setStopping] = useState(false); // the stop button was pressed, the turn hasn't ended yet
  // new media being looked at before the agent starts (server "indexing" messages)
  const [indexing, setIndexing] = useState<{ done: number; total: number } | null>(null);
  const [startedAt, setStartedAt] = useState(0);
  const [now, setNow] = useState(Date.now());
  const [input, setInput] = useState("");
  const [media, setMedia] = useState<FileInfo[]>([]);
  const [output, setOutput] = useState<FileInfo[]>([]);
  const [project, setProject] = useState<Project | null>(null);
  const [version, setVersion] = useState<{ commit: string; changelog_id: string } | null>(null);
  // Uploads (button or drag & drop anywhere on the page).
  const [uploads, setUploads] = useState<Upload[]>([]);
  const [dragging, setDragging] = useState(false);
  // an export running (the Export buttons wait), and a counter that makes the versions load again
  const [exporting, setExporting] = useState(false);
  const [cutsTick, setCutsTick] = useState(0);
  const uploadIds = useRef(0);
  const dragDepth = useRef(0);
  const fileInputRef = useRef<HTMLInputElement>(null);
  // output/ as last seen (name -> mtime): after a turn, new or changed videos are shown in the chat
  const outputSeen = useRef<Map<string, number> | null>(null);
  const projectRef = useRef<string>(new URLSearchParams(location.search).get("p") ?? "");
  const pid = project?.id ?? projectRef.current; // from the URL until the server confirms
  const versions = useVersions(pid, cutsTick);
  // the background agents of this project, live (Crew.tsx): when one cuts, the versions load again; when one ends,
  // the files too (its videos)
  const crewRefresh = useRef(0);
  const loadFilesRef = useRef<(() => Promise<void>) | null>(null);
  const loadSessionsRef = useRef<(() => Promise<void>) | null>(null);
  const crew = useCrew(pid, {
    step: (_task, s) => {
      if (s.k === "result" && /^cut_/.test(toolName(s.name))) {
        clearTimeout(crewRefresh.current);
        crewRefresh.current = window.setTimeout(() => setCutsTick((n) => n + 1), 300);
      }
      if (s.media?.length) showMade(s.media, "agent");
    },
    task: (x, before) => {
      if (before && before !== x.status && x.status !== "running") {
        setCutsTick((n) => n + 1);
        void loadFilesRef.current?.();
        void loadSessionsRef.current?.();
      }
    },
  });
  // everything the project has made, laid over the conversation (Shelf.tsx); "&work=w3" opens on that video
  const [shelfOpen, setShelfOpen] = useState<ShelfOpen>(() => {
    const w = new URLSearchParams(location.search).get("work");
    return w ? { kind: "work", id: w } : null;
  });
  const [shelf, setShelf] = useState(() => !!new URLSearchParams(location.search).get("work"));
  // the saved conversation as it was when the project opened (shown above what's said on this visit)
  const [saved, setSaved] = useState<Session[] | null>(null);
  // the files the project already had when it opened (a row at the top of the conversation)
  const [had, setHad] = useState<string[] | null>(null);
  // a tutorial project: lines to try (.lev/tutorial.json)
  const [tryLines, setTryLines] = useState<string[]>([]);

  const [modelOpen, setModelOpen] = useState(false);
  const [modelError, setModelError] = useState("");
  const [modelStart, setModelStart] = useState(""); // the provider the full panel opens at ("" = the one in use)
  const modelLabel = useRef("");
  const wsRef = useRef<WebSocket | null>(null);
  const langRef = useRef(lang);
  const tRef = useRef(t);
  const everConnected = useRef(false);
  const listRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  langRef.current = lang;
  tRef.current = t;

  const push = (item: Item) => setItems((xs) => [...xs, item]);

  /** Material just made, at the end of the conversation. from: a tool call, a background agent's, or what a turn left
   * that no call was found for (shown only if it isn't there yet). Files the user added are never shown again. */
  const showMade = (paths: string[], from: "call" | "agent" | "rest") => {
    setItems((xs) => {
      const there = new Set(
        xs.flatMap((x) => (x.kind === "media" || (x.kind === "made" && (from === "rest" || x.agent)) ? x.names : [])),
      );
      const names = paths.map(mediaName).filter((n) => fileKind(n) !== "other" && (from === "agent" || !there.has(n)));
      return names.length ? [...xs, { kind: "made", names, agent: from === "agent" }] : xs;
    });
    // their dates (a file made again under the same name); media/ only: loadFiles would take a video just exported
    // as already shown
    const pid = projectRef.current;
    fetch(`/api/media?project=${encodeURIComponent(pid)}`)
      .then((r) => r.json())
      .then((m) => pid === projectRef.current && setMedia(m.files ?? []))
      .catch(() => {});
  };

  const loadFiles = useCallback(async (announce = false) => {
    const pid = projectRef.current;
    if (!pid) return;
    try {
      const q = `?project=${encodeURIComponent(pid)}`;
      const [m, o] = await Promise.all([
        fetch(`/api/media${q}`).then((r) => r.json()),
        fetch(`/api/output${q}`).then((r) => r.json()),
      ]);
      const outFiles: FileInfo[] = o.files ?? [];
      const seen = outputSeen.current;
      if (announce && seen) {
        const fresh = outFiles.filter((f) => seen.get(f.name) !== f.mtime && fileKind(f.name) !== "other");
        for (const f of fresh)
          push({ kind: "video", name: f.name, url: `${fileUrl(pid, `output/${f.name}`)}&v=${f.mtime ?? 0}` });
      }
      outputSeen.current = new Map(outFiles.map((f) => [f.name, f.mtime ?? 0]));
      setHad((x) => x ?? ((m.files ?? []) as FileInfo[]).map((f) => f.name));
      setMedia(m.files ?? []);
      setOutput(outFiles);
    } catch {
      /* server down; the connection indicator already says so */
    }
  }, []);

  const loadSessions = useCallback(async () => {
    const pid = projectRef.current;
    if (!pid) return;
    try {
      const r = await fetch(`/api/sessions?project=${encodeURIComponent(pid)}`).then((r) => r.json());
      if (pid !== projectRef.current) return;
      setSaved((x) => x ?? r.sessions ?? []);
    } catch {
      /* server down */
    }
  }, []);
  loadFilesRef.current = () => loadFiles();
  const outputNames = output.map((f) => f.name).join("|");
  const mediaNames = media.map((f) => f.name).join("|");
  const past = useMemo(
    () => (saved ? historyItems(saved, pid, new Set(outputNames.split("|")), new Set(mediaNames.split("|")), t) : []),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [saved, pid, outputNames, mediaNames, lang],
  );
  // the row at the top: what the project had when it opened, without what shows below where it was made
  const before = useMemo(() => {
    if (!saved || !had) return [];
    const below = new Set(past.flatMap((x) => (x.kind === "made" ? x.names : [])));
    return had.filter((n) => !below.has(n));
  }, [saved, had, past]);

  // ---- WebSocket with auto-reconnect ----

  const onMessage = useCallback(
    (msg: any) => {
      const t = tRef.current;
      switch (msg.type) {
        case "event":
          handleEvent(msg);
          break;
        case "approval_request":
          push({
            kind: "approval",
            id: msg.id,
            tool: msg.tool,
            summary: msg.summary,
            detail: msg.detail ?? "",
            reason: msg.reason ?? "",
            question: msg.question,
            options: msg.options,
            state: "pending",
          });
          break;
        case "approval_closed":
          setItems((xs) =>
            xs.map((x) =>
              x.kind === "approval" && x.id === msg.id && x.state === "pending" ? { ...x, state: "cancelled" } : x,
            ),
          );
          break;
        case "turn_start":
          setWorking(true);
          setStopping(false);
          setStartedAt(Date.now());
          break;
        case "indexing":
          setIndexing(msg.done < msg.total ? { done: msg.done, total: msg.total } : null);
          break;
        case "turn_end":
          setWorking(false);
          setStopping(false);
          setIndexing(null);
          setExporting(false);
          setCutsTick((n) => n + 1);
          setItems((xs) =>
            xs.map((x) =>
              x.kind === "assistant" && x.streaming
                ? { ...x, streaming: false }
                : x.kind === "tool" && x.pending
                  ? { ...x, pending: false }
                  : x,
            ),
          );
          if (msg.media?.length) showMade(msg.media, "rest");
          loadFiles(true);
          break;
        case "status":
          setStatus(msg);
          break;
        case "model_done":
          setModelOpen(false);
          setItems((xs) => [
            ...xs,
            {
              kind: "notice",
              text: tRef.current(msg.restarted ? "modelSwitchedNew" : "modelSwitchedKeep", {
                name: modelLabel.current || `${msg.provider} · ${msg.model}`,
              }),
            },
          ]);
          break;
        case "model_error":
          setModelError(msg.text); // shown in the full panel when it's open, and in the chat either way
          setItems((xs) => [...xs, { kind: "notice", text: msg.text }]);
          break;
        case "project": {
          const switched = projectRef.current !== "" && projectRef.current !== msg.id;
          projectRef.current = msg.id;
          setProject(msg);
          history.replaceState(null, "", `?p=${encodeURIComponent(msg.id)}`);
          document.title = `${msg.name} · 开拍`;
          window.dispatchEvent(new CustomEvent("lev:project", { detail: { id: msg.id, name: msg.name } })); // the sidebar follows
          if (switched) {
            setItems([{ kind: "notice", text: t("projectOpened", { name: msg.name }) }]);
            outputSeen.current = null;
            setSaved(null);
            setHad(null);
          }
          loadFiles();
          loadSessions();
          break;
        }
        case "reset_done":
          push({ kind: "notice", text: t("newSessionDone") });
          break;
        case "lang_done":
          push({ kind: "notice", text: translator(msg.lang)("langSwitched") });
          break;
        case "error":
          push({ kind: "error", text: msg.text === "busy" ? t("busy") : msg.text });
          break;
      }
    },
    [loadFiles, loadSessions],
  );

  function handleEvent(ev: any) {
    switch (ev.kind) {
      case "text_start":
        push({ kind: "assistant", text: "", streaming: true });
        break;
      case "text_delta":
        setItems((xs) => {
          const i = xs.findLastIndex((x) => x.kind === "assistant" && x.streaming);
          if (i < 0) return [...xs, { kind: "assistant", text: ev.text, streaming: true }];
          const copy = xs.slice();
          const it = copy[i] as Extract<Item, { kind: "assistant" }>;
          copy[i] = { ...it, text: it.text + ev.text };
          return copy;
        });
        break;
      case "text_end":
        setItems((xs) => xs.map((x) => (x.kind === "assistant" && x.streaming ? { ...x, streaming: false } : x)));
        break;
      case "text":
        push({ kind: "assistant", text: ev.text, streaming: false });
        break;
      case "tool_call":
        push({ kind: "tool", id: ev.data?.id ?? "", call: ev.call ?? ev.text, pending: true });
        if (isCutTool(ev.text, "cut_export")) setExporting(true);
        break;
      case "tool_result":
        if (makesCut(ev.data?.name)) setCutsTick((n) => n + 1);
        else if (isCutTool(ev.data?.name, "cut_export")) {
          setExporting(false);
          loadFiles(true); // the finished video shows up in the chat right away
        }
        setItems((xs) => {
          const id = ev.data?.id ?? "";
          const i = xs.findIndex((x) => x.kind === "tool" && x.id === id);
          const done = {
            kind: "tool" as const,
            id,
            call: ev.call ?? ev.data?.name ?? "",
            result: ev.result ?? [],
            isError: !!ev.data?.is_error,
            pending: false,
          };
          // a new version of the cut shows right under the call that made it
          const v = makesCut(ev.data?.name) && !done.isError ? versionIn(done.result) : undefined;
          const card: Item[] = v && !xs.some((x) => x.kind === "cut" && x.v === v) ? [{ kind: "cut", v }] : [];
          if (i < 0) return [...xs, done, ...card];
          const copy = xs.slice();
          copy[i] = { ...done, call: (copy[i] as any).call };
          return [...copy, ...card];
        });
        if (ev.media?.length) showMade(ev.media, "call");
        break;
      case "steer": // what the user said mid-turn reached 开拍
        setItems((xs) => xs.map((x) => (x.kind === "user" && x.steer === "queued" ? { ...x, steer: "passed" } : x)));
        break;
      case "done":
        if (ev.data?.stopped) push({ kind: "notice", text: t("stopped") });
        break;
      case "error":
        push({ kind: "error", text: ev.text || "error" });
        break;
    }
  }

  useEffect(() => {
    let stopped = false;
    let retry = 0;
    let timer: number | undefined;

    function connect() {
      setConn("connecting");
      const proto = location.protocol === "https:" ? "wss" : "ws";
      const q = `lang=${langRef.current}&project=${encodeURIComponent(projectRef.current)}`;
      const ws = new WebSocket(`${proto}://${location.host}/ws?${q}`);
      wsRef.current = ws;
      ws.onopen = () => {
        retry = 0;
        setConn("open");
        if (everConnected.current) push({ kind: "notice", text: tRef.current("reconnected") });
        everConnected.current = true;
        // The request typed on the home page goes out as the first message.
        try {
          const pending = JSON.parse(sessionStorage.getItem(PENDING_KEY) ?? "null");
          if (pending && pending.project === projectRef.current && pending.text) {
            sessionStorage.removeItem(PENDING_KEY);
            ws.send(JSON.stringify({ type: "user", text: pending.text }));
            push({ kind: "user", text: pending.text });
          }
        } catch {
          sessionStorage.removeItem(PENDING_KEY);
        }
      };
      ws.onmessage = (e) => {
        try {
          onMessage(JSON.parse(e.data));
        } catch {
          /* ignore malformed */
        }
      };
      ws.onclose = () => {
        if (wsRef.current === ws) wsRef.current = null;
        setConn("closed");
        setWorking(false);
        setExporting(false);
        setItems((xs) =>
          xs.map((x) => (x.kind === "approval" && x.state === "pending" ? { ...x, state: "cancelled" } : x)),
        );
        if (!stopped) timer = window.setTimeout(connect, Math.min(1000 * 2 ** retry++, 10000));
      };
    }

    connect();
    loadFiles();
    loadSessions();
    return () => {
      stopped = true;
      clearTimeout(timer);
      wsRef.current?.close();
    };
  }, [onMessage, loadFiles, loadSessions]);

  useEffect(() => {
    fetch("/api/version").then((r) => r.json()).then(setVersion).catch(() => {});
  }, []);

  const send = (msg: object) => {
    const ws = wsRef.current;
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(msg));
      return true;
    }
    return false;
  };

  // ---- working timer, autoscroll ----

  useEffect(() => {
    if (!working) return;
    const id = window.setInterval(() => setNow(Date.now()), 500);
    return () => clearInterval(id);
  }, [working]);

  useEffect(() => {
    const el = listRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [items, working, past.length, versions?.length]);

  // a picture that loads late makes the conversation taller: stay at the end, unless the user scrolled up to read
  const atEnd = useRef(true);
  const watchEnd = () => {
    const el = listRef.current;
    if (el) atEnd.current = el.scrollHeight - el.scrollTop - el.clientHeight < 80;
  };
  const stayAtEnd = () => {
    const el = listRef.current;
    if (el && atEnd.current) el.scrollTop = el.scrollHeight;
  };

  // a tutorial project: what to try once the replay is over (.lev/tutorial.json)
  useEffect(() => {
    if (!project?.tutorial) return;
    fetch(`/api/tutorial?project=${encodeURIComponent(project.id)}`)
      .then((r) => r.json())
      .then((tu) => setTryLines(tu?.try?.[lang] ?? tu?.try?.en ?? []))
      .catch(() => {});
  }, [project?.id, project?.tutorial, lang]);

  // ---- actions ----

  const say = (text: string) => {
    if (!text || working || conn !== "open" || !send({ type: "user", text })) return false;
    push({ kind: "user", text });
    return true;
  };

  // while 开拍 works: what's typed goes to it mid-turn (passed on after the current step)
  const steer = (text: string) => {
    if (!text || !working || stopping || conn !== "open" || !send({ type: "user", text })) return false;
    push({ kind: "user", text, steer: "queued" });
    return true;
  };

  const stop = () => {
    if (!working || stopping || conn !== "open" || !send({ type: "stop" })) return;
    setStopping(true);
    setItems((xs) => xs.filter((x) => !(x.kind === "user" && x.steer === "queued"))); // not passed on: dropped
  };

  const submit = () => {
    const text = input.trim();
    // 开拍 is waiting on a question: what's typed is the answer
    if (asked && text ? answer(asked.id, true, text) : working ? steer(text) : say(text)) setInput("");
  };

  // "Export" on a version's card asks 开拍 in the chat, which exports with the cut plugin
  const exportVersion = (v: string) => say(t("deskExportAsk", { v }));

  // ---- uploads ----

  const uploadOne = async (file: File) => {
    const id = ++uploadIds.current;
    setUploads((us) => [...us, { id, name: file.name, loaded: 0, total: file.size }]);
    try {
      await uploadFile(projectRef.current, file, (loaded) =>
        setUploads((us) => us.map((u) => (u.id === id ? { ...u, loaded } : u))),
      );
      setUploads((us) => us.filter((u) => u.id !== id));
      // the file shows in the conversation (next to the ones added just before)
      setItems((xs) => {
        const last = xs[xs.length - 1];
        if (last?.kind === "media") return [...xs.slice(0, -1), { kind: "media", names: [...last.names.filter((n) => n !== file.name), file.name] }];
        return [...xs, { kind: "media", names: [file.name] }];
      });
      loadFiles();
    } catch {
      setUploads((us) => us.map((u) => (u.id === id ? { ...u, error: tRef.current("uploadFailed") } : u)));
    }
  };

  const uploadFiles = async (files: FileList | File[] | null) => {
    if (!files || !projectRef.current) return;
    for (const f of Array.from(files)) await uploadOne(f); // one at a time: steadier on slow links
  };

  const dropHandlers = {
    onDragEnter: (e: DragEvent) => {
      if (!e.dataTransfer.types.includes("Files")) return;
      dragDepth.current++;
      setDragging(true);
    },
    onDragOver: (e: DragEvent) => {
      if (e.dataTransfer.types.includes("Files")) e.preventDefault();
    },
    onDragLeave: () => {
      dragDepth.current = Math.max(0, dragDepth.current - 1);
      if (!dragDepth.current) setDragging(false);
    },
    onDrop: (e: DragEvent) => {
      e.preventDefault();
      dragDepth.current = 0;
      setDragging(false);
      uploadFiles(e.dataTransfer.files);
    },
  };

  // allow: yes / no to an approval; text: the reply to one of 开拍's questions (a choice clicked, or typed instead)
  const answer = (id: string, allow: boolean, text?: string) => {
    if (!send({ type: "approve", id, allow, answer: text })) return false;
    setItems((xs) =>
      xs.map((x) => (x.kind === "approval" && x.id === id ? { ...x, state: allow ? "approved" : "denied", answer: text } : x)),
    );
    return true;
  };
  const asked = items.find((x) => x.kind === "approval" && x.tool === "ask_user" && x.state === "pending") as
    | Extract<Item, { kind: "approval" }>
    | undefined;

  // switch model or provider (the menu in the chat box, the full panel); the server answers model_done / model_error
  const switchModel = (provider: string, model: string, label: string) => {
    modelLabel.current = label;
    setModelError("");
    send({ type: "model", provider, model });
  };

  const newSession = () => {
    send({ type: "reset" });
    inputRef.current?.focus();
  };

  const switchLang = (next: Lang) => {
    if (next === lang) return;
    setLang(next);
    localStorage.setItem("lev.lang", next);
    send({ type: "lang", lang: next });
  };

  useEffect(() => inputRef.current?.focus({ preventScroll: true }), []);

  // auto-grow the textarea
  useEffect(() => {
    const el = inputRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 240) + "px";
  }, [input]);

  const runningTool = [...items].reverse().find((x) => x.kind === "tool" && x.pending) as
    | Extract<Item, { kind: "tool" }>
    | undefined;
  const workingLabel = indexing
    ? t("lookingAtMedia", { done: indexing.done, total: indexing.total })
    : asked
      ? t("tk_waiting")
      : runningTool
        ? t("running", { tool: shortTool(runningTool.call.split("(")[0]) })
      : t("working");
  const secs = Math.max(0, Math.floor((now - startedAt) / 1000));
  const workingRow = working && (
    <div className="working">
      <span className="rec" aria-hidden="true" /> {workingLabel}… <span className="num">{secs}s</span>
    </div>
  );

  // the chat's input box and status line
  const composerBox = (
    <div className="composer-wrap">
      <div className="composer">
        <textarea
          ref={inputRef}
          data-guide="composer"
          rows={1}
          value={input}
          placeholder={t("placeholder")}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
              e.preventDefault();
              submit();
            } else if (e.key === "Escape" && working && !e.nativeEvent.isComposing) {
              e.preventDefault();
              stop();
            }
          }}
        />
        <div className="composer-tools">
          <button type="button" className="composer-add" onClick={() => fileInputRef.current?.click()} disabled={!pid} aria-label={t("upload")} title={t("tk_add")}>
            ＋
          </button>
          <ModelMenu
            t={t}
            lang={lang}
            status={status}
            disabled={conn !== "open"}
            onUse={switchModel}
            onManage={(pid) => {
              setModelError("");
              setModelStart(pid ?? "");
              setModelOpen(true);
            }}
          />
          {working && (
            <button
              className="send stop"
              onClick={stop}
              disabled={stopping || conn !== "open"}
              aria-label={t("stop")}
              title={t("stopHint")}
            >
              ■
            </button>
          )}
          {(!working || input.trim()) && (
            <button
              className="send"
              onClick={submit}
              disabled={!input.trim() || stopping || conn !== "open"}
              aria-label={working ? t("steer") : t("send")}
              title={working ? t("steerHint") : t("send")}
            >
              ↑
            </button>
          )}
        </div>
      </div>
      <footer className="status">
        <span className={`dot ${conn}`} />
        <span>{conn === "open" ? t("connected") : conn === "connecting" ? t("connecting") : t("disconnected")}</span>
        {status.context_pct != null && <span>ctx {Math.round(status.context_pct)}%</span>}
        <span>
          {t("cost")} ${(status.cost_usd ?? 0).toFixed(4)}
        </span>
        {version?.commit && (
          <span>
            {t("version")} {version.changelog_id} ({version.commit})
          </span>
        )}
        <span className="hint">{t("inputHint")}</span>
      </footer>
    </div>
  );

  const outputKey = output.map((f) => `${f.name}@${f.mtime ?? 0}`).join("|");
  const finished = useWorks(pid, outputKey);
  const mtimes = useMemo(() => new Map(media.map((f) => [f.name, f.mtime ?? 0])), [media]);
  const ctx: Ctx = {
    t,
    project: pid,
    versions,
    busy: working || exporting || conn !== "open",
    mtimes,
    onAnswer: answer,
    onExport: exportVersion,
    onDetails: (name) => {
      const w = finished.works.find((x) => x.file === `output/${name}`);
      if (w) setShelfOpen({ kind: "work", id: w.id });
      setShelf(true);
    },
  };
  const nothing = past.length === 0 && items.length === 0;

  return (
    <Shell
      t={t}
      lang={lang}
      onLang={switchLang}
      page="work"
      crumb={
        <>
          <span title={project?.path}>{project?.name ?? pid}</span>
          {catLabel(t, project?.category) && <span className="cat-tag">{catLabel(t, project?.category)}</span>}
        </>
      }
      actions={
        <>
          <button
            className="btn btn-line btn-small"
            data-guide="view-shelf"
            aria-pressed={shelf}
            onClick={() => (setShelfOpen(null), setShelf(!shelf))}
            title={t("tk_shelfTip")}
          >
            {t("tk_shelf", { n: finished.works.length })}
          </button>
          <button
            className="btn btn-line btn-small bar-wf-save"
            data-guide="wf-save"
            onClick={() => say(t("wf_saveAsk"))}
            disabled={conn !== "open" || working}
            title={t("wf_saveTip")}
          >
            {t("wf_save")}
          </button>
          <button className="btn btn-line btn-small" onClick={newSession} disabled={conn !== "open"}>
            {t("newSession")}
          </button>
        </>
      }
    >
      <div className="work is-talk" {...dropHandlers}>
        {dragging && (
          <div className="drop-overlay">
            <div>{t("dropHere")}</div>
          </div>
        )}
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept="video/*,audio/*,image/*"
          hidden
          onChange={(e) => {
            uploadFiles(e.target.files);
            e.target.value = "";
          }}
        />
        <main className="chat" data-guide="chat">
          <div className="messages" ref={listRef} onScroll={watchEnd} onLoadCapture={stayAtEnd}>
            <div className="thread">
              {nothing && saved !== null && <p className="chat-empty">{t("chatEmpty")}</p>}
              {before.length > 0 && (
                <>
                  <MediaStrip names={before.slice(0, 12)} mtimes={mtimes} project={pid} t={t} />
                  {before.length > 12 && (
                    <div className="up-rows">
                      <button className="link" onClick={() => (setShelfOpen(null), setShelf(true))}>
                        {t("tk_allMedia", { n: media.length })}
                      </button>
                    </div>
                  )}
                </>
              )}
              {past.map((it, i) => (
                <ItemView key={`h${i}`} item={it} ctx={ctx} />
              ))}
              {items.map((it, i) => (
                <ItemView key={i} item={it} ctx={ctx} />
              ))}
              {uploads.length > 0 && (
                <div className="up-rows">
                  {uploads.map((u) =>
                    u.error ? (
                      <button key={u.id} className="link err-text" onClick={() => setUploads((us) => us.filter((x) => x.id !== u.id))}>
                        {u.name}: {u.error} ×
                      </button>
                    ) : (
                      <span key={u.id} className="num">
                        {u.name} · {u.total ? Math.floor((u.loaded / u.total) * 100) : 0}%
                      </span>
                    ),
                  )}
                </div>
              )}
              <CrewCards crew={crew} t={t} />
              {workingRow}
              {!working && tryLines.length > 0 && (
                <div className="talk-try">
                  {tryLines.map((line) => (
                    <button key={line} className="chip-btn" onClick={() => (setInput(line), inputRef.current?.focus())}>
                      {line}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
          {composerBox}
        </main>
        {shelf && (
          <div className="talk-drawer">
            <button className="btn btn-line btn-small talk-drawer-x" onClick={() => setShelf(false)} aria-label={t("close")}>
              ×
            </button>
            <Shelf
              t={t}
              project={pid}
              works={finished.works}
              loaded={finished.loaded}
              media={media}
              open={shelfOpen}
              onOpen={setShelfOpen}
              onContinue={(w) => {
                setShelf(false);
                setInput(t("sh_continueText", { title: w.title, file: w.file }));
                requestAnimationFrame(() => inputRef.current?.focus({ preventScroll: true }));
              }}
              onNotFinal={(w) => {
                void fetch(`/api/works?project=${encodeURIComponent(pid)}`, {
                  method: "PUT",
                  headers: { "Content-Type": "application/json" },
                  body: JSON.stringify({ video: w.id, final: false }),
                })
                  .catch(() => null)
                  .then(() => (setShelfOpen(null), finished.reload()));
              }}
              upload={
                <button className="btn btn-line btn-small" onClick={() => fileInputRef.current?.click()} disabled={!pid}>
                  ＋ {t("upload")}
                </button>
              }
            />
          </div>
        )}
      </div>
      {modelOpen && (
        <ModelPanel
          t={t}
          lang={lang}
          using={{ provider: status.provider, model: status.model }}
          start={modelStart}
          error={modelError}
          onUse={switchModel}
          onClose={() => setModelOpen(false)}
        />
      )}
    </Shell>
  );
}

type Ctx = {
  t: T;
  project: string;
  versions: Version[] | null;
  busy: boolean;
  mtimes: Map<string, number>;
  onAnswer: (id: string, allow: boolean, text?: string) => void;
  onExport: (v: string) => void;
  onDetails: (name: string) => void; // a finished video (its file name in output/)
};

function ItemView({ item, ctx }: { item: Item; ctx: Ctx }) {
  const { t, project, onAnswer } = ctx;
  switch (item.kind) {
    case "video":
      return (
        <div className="result-card">
          <div className="result-head">
            <span>
              <span className="rec" aria-hidden="true" /> {t("newOutput")} · <b>output/{item.name}</b>
            </span>
            <span className="result-acts">
              <button className="btn btn-line btn-small" onClick={() => ctx.onDetails(item.name)}>
                {t("tk_details")}
              </button>
              <a className="btn btn-line btn-small" data-guide="output" href={fileUrl(project, `output/${item.name}`, true)}>
                {t("download")}
              </a>
            </span>
          </div>
          <MediaView kind={fileKind(item.name)} src={item.url} />
          {/* looked for again when the turn ends: the copy is usually written after the export */}
          <PublishCopy key={String(ctx.busy)} project={project} video={`output/${item.name}`} t={t} compact />
        </div>
      );
    case "cut":
      return <CutCard v={item.v} versions={ctx.versions} project={project} t={t} busy={ctx.busy} onExport={ctx.onExport} />;
    case "media":
      return <MediaStrip names={item.names} mtimes={ctx.mtimes} project={project} t={t} />;
    case "made":
      return <MadeMedia names={item.names} mtimes={ctx.mtimes} project={project} t={t} />;
    case "user":
      return (
        <>
          <div className="msg user">
            <div className="pre">{item.text}</div>
          </div>
          {item.steer && <div className="steer-note">{t(item.steer === "queued" ? "steerQueued" : "steerPassed")}</div>}
        </>
      );
    case "assistant":
      return (
        <div className="msg assistant">
          <Markdown text={item.text} project={project} />
        </div>
      );
    case "tool":
      // 开拍's question (ask_user): live, its card is right below; from a saved conversation, the answer is shown
      if (/(^|[._])ask_user\(/.test(item.call)) {
        const said = /^The user answered: ([\s\S]*)$/.exec((item.result ?? []).join("\n"))?.[1];
        if (!item.id.startsWith("h") || !said) return null;
        return <div className="notice">{t("tk_answered", { x: said })}</div>;
      }
      return <ToolRow item={item} t={t} />;
    case "approval":
      // 开拍 asks something (ask_user): the question, its choices as buttons; typing in the box answers too
      if (item.tool === "ask_user")
        return (
          <div className={`approval ask-card ${item.state}`}>
            <div className="approval-ask">{item.question}</div>
            {item.state === "pending" ? (
              <>
                <div className="ask-opts">
                  {(item.options ?? []).map((o) => (
                    <button key={o} className="btn btn-line btn-small" onClick={() => onAnswer(item.id, true, o)}>
                      {o}
                    </button>
                  ))}
                </div>
                <div className="dim small">{t("tk_askHint")}</div>
              </>
            ) : (
              <div className="dim small">{item.answer ? t("tk_answered", { x: item.answer }) : t(item.state)}</div>
            )}
          </div>
        );
      // the first time a plugin is loaded (lev/core plugin_request): a plain question, no tool name or JSON
      if (item.tool === "plugin_load")
        return (
          <div className={`approval ${item.state}`}>
            <div className="approval-ask">{item.reason}</div>
            {item.state === "pending" ? (
              <div className="approval-actions">
                <button className="btn btn-solid btn-small" data-guide="plugin-yes" onClick={() => onAnswer(item.id, true)}>
                  {t("pl_askYes")}
                </button>
                <button className="btn btn-line btn-small" onClick={() => onAnswer(item.id, false)}>
                  {t("pl_askNo")}
                </button>
              </div>
            ) : (
              <div className="dim small">{t(item.state)}</div>
            )}
          </div>
        );
      return (
        <div className={`approval ${item.state}`}>
          <div className="approval-title">
            {t("approvalNeeded")}: {item.summary}
          </div>
          {item.detail && <pre className="detail">{item.detail}</pre>}
          {item.reason && (
            <div className="dim small">
              {t("reason")}: {item.reason}
            </div>
          )}
          {item.state === "pending" ? (
            <div className="approval-actions">
              <button className="btn btn-solid btn-small" onClick={() => onAnswer(item.id, true)}>
                {t("approve")}
              </button>
              <button className="btn btn-line btn-small" onClick={() => onAnswer(item.id, false)}>
                {t("deny")}
              </button>
            </div>
          ) : (
            <div className="dim small">{t(item.state)}</div>
          )}
        </div>
      );
    case "error":
      return (
        <div className="msg error">
          {t("error")}: {item.text}
        </div>
      );
    case "notice":
      return <div className="notice">{item.text}</div>;
  }
}

function ToolRow({ item, t }: { item: Extract<Item, { kind: "tool" }>; t: T }) {
  const [open, setOpen] = useState(false);
  const lines = item.result ?? [];
  return (
    <div className={`tool ${item.isError ? "err" : ""}`}>
      <button className="tool-call" onClick={() => setOpen(!open)} disabled={item.pending}>
        <span className={`tool-dot ${item.pending ? "blink" : ""}`} aria-hidden="true" />
        <code>{item.call}</code>
        {!item.pending && <span className="caret">{open ? "▾" : "▸"}</span>}
      </button>
      {(open || item.isError) && !item.pending && (
        <div className="tool-result">
          {(lines.length ? lines : [t("noOutput")]).map((l, i) => (
            <div key={i}>
              <span className="dim">{i === 0 ? "⎿ " : "   "}</span>
              {l}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
