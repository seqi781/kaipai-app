// Workspace (/?p=<project id>): the cutting desk. Media bin on the left, monitor with the versions of the cut
// over the timeline in the middle (Desk.tsx), the conversation with 开拍 on the right.
import { useCallback, useEffect, useMemo, useRef, useState, type DragEvent, type ReactNode } from "react";
import Shell from "./Shell";
import Markdown from "./Markdown";
import Canvas, { type LiveTurn, type SavedItem, type SavedTurn, type Session } from "./Canvas";
import "./canvas.css";
import ModelPanel from "./ModelPanel";
import Shelf, { type ShelfOpen } from "./Shelf";
import { useWorks } from "./Works";
import ModelMenu from "./ModelMenu";
import { Monitor, Timeline, useDesk } from "./Desk";
import { shortTool as toolName, useCrew } from "./Crew";
import "./crew.css";
import { initialLang, translator, type Lang } from "./i18n";
import {
  PENDING_KEY,
  catLabel,
  fileKind,
  fileUrl,
  fmtDur,
  fmtSize,
  thumbUrl,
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
    }
  | { kind: "error"; text: string }
  | { kind: "notice"; text: string }
  | { kind: "video"; name: string; url: string };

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

// ---- replay: a project's saved conversation played back turn by turn in the chat, each cut version shown on
// the desk as it was made (the tutorial projects start here; any project with saved turns can replay).
// The desk starts empty; each version lands right after the cut_propose / cut_edit call that made it, flying in
// from the one before (Desk.tsx), and its preview plays once everything has landed ----

// turn: which stretch of conversation (counts up as the replay goes; "next" jumps to the end of the next one);
// label: the turn number shown ("turn 2 of 9"): a turn that started background agents goes on after theirs
type ReplayStep = { turn: number; label: number; item: Item; cut?: string };
type Replay = { steps: ReplayStep[]; turns: number; i: number; playing: boolean; speed: number };
const SPEEDS = [1, 2, 4]; // replay speeds (the waits between steps; the flights on the desk keep their pace)
const savedSpeed = () => {
  const x = Number(localStorage.getItem("lev.replaySpeed"));
  return SPEEDS.includes(x) ? x : 2;
};

function replaySteps(sessions: Session[], project: string, outputs: Set<string>, t: T): Replay {
  const steps: ReplayStep[] = [];
  const time = (x?: string | null) => Date.parse(x ?? "") || 0;
  const startsAgents = (tu: SavedTurn) => tu.items.some((it) => it.kind === "tool" && /task_start$/.test(it.name ?? ""));
  // your turns in time order; a background agent's turn plays inside the turn that started it, right after its
  // last task_start (as on the canvas); one started from elsewhere (the CLI …) plays in time order with the rest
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
  // a version or video shows once: a turn that waited for agents lists theirs among what appeared meanwhile
  const shown = new Set<string>();
  let stretch = 0;
  let label = 0;
  const play = ({ turn, agent }: Turn) => {
    const me = ++label;
    let at = ++stretch;
    const add = (item: Item, cut?: string) => steps.push({ turn: at, label: me, item, cut });
    const cut = (v: string) => {
      if (shown.has(v)) return;
      shown.add(v);
      add({ kind: "notice", text: t("rp_cut", { v }) }, v);
    };
    add(agent ? { kind: "notice", text: t("rp_agent", { title: agent.title || agent.task || "" }) } : { kind: "user", text: turn.request });
    const cuts = new Set(turn.made?.cuts ?? []);
    const agents = (inside.get(turn) ?? []).sort(byTime);
    const last = agents.length ? turn.items.map((it) => it.kind === "tool" && /task_start$/.test(it.name ?? "")).lastIndexOf(true) : -1;
    turn.items.forEach((it, k) => {
      add(
        it.kind === "text"
          ? { kind: "assistant", text: it.text, streaming: false }
          : it.kind === "user"
            ? { kind: "user", text: it.text, steer: "passed" }
          : { kind: "tool", id: `rp${steps.length}`, call: it.call, result: it.result, isError: it.error, pending: false },
      );
      const v = madeVersion(it);
      if (v && cuts.has(v)) cut(v);
      if (k === last) {
        agents.forEach(play);
        at = ++stretch; // back to this turn: a stretch of its own
      }
    });
    for (const c of cuts) cut(c); // made some other way: at the end of its turn
    for (const o of turn.made?.outputs ?? []) {
      const name = o.replace(/^output\//, "");
      if (!outputs.has(name) || shown.has(o)) continue;
      shown.add(o);
      add({ kind: "video", name, url: fileUrl(project, `output/${name}`) });
    }
  };
  [...mine, ...loose].sort(byTime).forEach(play);
  return { steps, turns: label, i: 0, playing: true, speed: savedSpeed() };
}

/** The version a saved cut_propose / cut_edit call made ("v3 · 12 segs · …", the first line of its result). */
function madeVersion(it: SavedItem): string | undefined {
  if (it.kind !== "tool" || it.error || !/cut_(propose|edit)$/.test(it.name ?? "")) return undefined;
  return /^(v\d+) · /.exec(it.result?.[0] ?? "")?.[1];
}

const WATCH_MS = 2400; // a new version in the replay: its preview plays this long (at 1×) before the replay goes on

// how long a step stays before the next one (ms): reading time for text (a new version waits for its flights)
function stepDelay(s: ReplayStep | undefined): number {
  if (!s) return 400;
  switch (s.item.kind) {
    case "user":
      return 1200;
    case "assistant":
      return Math.min(4000, 700 + s.item.text.length * 15);
    case "video":
      return 2200;
    default:
      return 350;
  }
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
  // the cut plugin at work: id of the running cut_propose / cut_edit call (the desk shows "Cutting v4…" and watches for
  // the new version), an export running, and a counter that makes the desk fetch the versions again
  const [cutting, setCutting] = useState<string | null>(null);
  const [exporting, setExporting] = useState(false);
  const [cutsTick, setCutsTick] = useState(0);
  const uploadIds = useRef(0);
  const dragDepth = useRef(0);
  const fileInputRef = useRef<HTMLInputElement>(null);
  // output/ as last seen (name -> mtime): after a turn, new or changed videos are shown in the chat
  const outputSeen = useRef<Map<string, number> | null>(null);
  const projectRef = useRef<string>(new URLSearchParams(location.search).get("p") ?? "");
  const pid = project?.id ?? projectRef.current; // from the URL until the server confirms
  const desk = useDesk(pid, cutting !== null, cutsTick);
  // the background agents of this project, live (Crew.tsx): when one cuts, the desk looks again; when one ends,
  // the files and conversations too (its videos, the director's next turn)
  const crewRefresh = useRef(0);
  const loadFilesRef = useRef<(() => Promise<void>) | null>(null);
  const loadSessionsRef = useRef<(() => Promise<void>) | null>(null);
  const crew = useCrew(pid, {
    step: (_task, s) => {
      if (s.k === "result" && /^cut_/.test(toolName(s.name))) {
        clearTimeout(crewRefresh.current);
        crewRefresh.current = window.setTimeout(() => setCutsTick((n) => n + 1), 300);
      }
    },
    task: (x, before) => {
      if (before && before !== x.status && x.status !== "running") {
        setCutsTick((n) => n + 1);
        void loadFilesRef.current?.();
        void loadSessionsRef.current?.();
      }
    },
  });
  // the canvas (Canvas.tsx): the other view of the workspace; saved turns + the one running now
  // Opening a project lands on the shelf (Shelf.tsx: its finished videos and footage) when it has finished videos
  // and no request is waiting to be sent; otherwise on the view used last (desk or canvas).
  const lastView = (): "desk" | "canvas" => (localStorage.getItem("lev.view") === "canvas" ? "canvas" : "desk");
  const [view, setView] = useState<"shelf" | "desk" | "canvas">(() => {
    try {
      if (JSON.parse(sessionStorage.getItem(PENDING_KEY) ?? "null")?.project === pid) return lastView();
    } catch {
      /* not JSON */
    }
    return "shelf";
  });
  const chose = useRef(false); // the user picked a view on this visit
  const [shelfOpen, setShelfOpen] = useState<ShelfOpen>(() => {
    const w = new URLSearchParams(location.search).get("work");
    return w ? { kind: "work", id: w } : null;
  });
  const [sessions, setSessions] = useState<Session[] | null>(null);
  const [liveOpen, setLiveOpen] = useState(false); // a request went out and its turn isn't in sessions yet
  const liveBase = useRef(0); // newest version number when the running turn began (newer ones are its)
  const versionsRef = useRef(desk.versions);
  versionsRef.current = desk.versions;
  const markLive = () => {
    liveBase.current = Math.max(0, ...(versionsRef.current ?? []).map((v) => Number(v.id.replace(/^v/, "")) || 0));
    setLiveOpen(true);
  };

  // replay of the saved conversation (see replaySteps) and, for a tutorial project, what to try afterwards
  const [replay, setReplay] = useState<Replay | null>(null);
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
      setMedia(m.files ?? []);
      setOutput(outFiles);
    } catch {
      /* server down; the connection indicator already says so */
    }
  }, []);

  const loadSessions = useCallback(async (turnOver = false) => {
    const pid = projectRef.current;
    if (!pid) return;
    try {
      const r = await fetch(`/api/sessions?project=${encodeURIComponent(pid)}`).then((r) => r.json());
      if (pid !== projectRef.current) return;
      setSessions(r.sessions ?? []);
      if (turnOver) setLiveOpen(false); // the finished turn is in the saved ones now
    } catch {
      /* server down */
    }
  }, []);
  loadFilesRef.current = () => loadFiles();
  loadSessionsRef.current = () => loadSessions();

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
          setLiveOpen(true);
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
          setCutting(null);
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
          loadFiles(true);
          loadSessions(true);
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
          if (switched) {
            setItems([{ kind: "notice", text: t("projectOpened", { name: msg.name }) }]);
            outputSeen.current = null;
            setLiveOpen(false);
            setSessions(null);
          }
          loadFiles();
          loadSessions();
          break;
        }
        case "reset_done":
          setItems([{ kind: "notice", text: t("newSessionDone") }]);
          setLiveOpen(false);
          loadSessions();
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
        if (makesCut(ev.text)) setCutting(ev.data?.id ?? "");
        else if (isCutTool(ev.text, "cut_export")) setExporting(true);
        break;
      case "tool_result":
        if (makesCut(ev.data?.name)) {
          setCutting(null);
          setCutsTick((n) => n + 1);
        } else if (isCutTool(ev.data?.name, "cut_export")) {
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
          if (i < 0) return [...xs, done];
          const copy = xs.slice();
          copy[i] = { ...done, call: (copy[i] as any).call };
          return copy;
        });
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
            markLive();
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
        setCutting(null);
        setExporting(false);
        setLiveOpen(false);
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
  }, [items, working, replay?.i]);

  // ---- replay ----

  const savedTurns = (sessions ?? []).reduce((n, s) => n + s.turns.length, 0);
  // the replay step whose version the desk shows (-1: the empty desk it starts from) and when its flights land
  const replayDesk = useRef<{ step: number; landed: Promise<unknown> }>({ step: -2, landed: Promise.resolve() });
  const startReplay = () => {
    if (!sessions || !savedTurns) return;
    if (view !== "desk") switchView("desk");
    replayDesk.current = { step: -2, landed: Promise.resolve() };
    setReplay(replaySteps(sessions, pid, new Set(output.map((f) => f.name)), t));
    localStorage.setItem(`lev.replayed.${pid}`, "1");
  };
  const endReplay = () => {
    setReplay(null);
    replayDesk.current = { step: -2, landed: Promise.resolve() };
    desk.showLatest();
  };
  // play: show the next step after the current one's delay
  useEffect(() => {
    if (!replay) return;
    // the desk shows the newest version made up to here (a jump to the next turn can pass several): it flies in
    // from the one shown before, and its preview plays once everything has landed
    let j = replay.i - 1;
    while (j >= 0 && !replay.steps[j].cut) j--;
    if (j !== replayDesk.current.step) {
      const id = j >= 0 ? replay.steps[j].cut! : null;
      const landed = desk.replayTo(id).then((ms) => new Promise((ok) => window.setTimeout(ok, ms)));
      replayDesk.current = { step: j, landed };
      void landed.then(() => id && replayDesk.current.step === j && desk.playFromStart());
    }
    if (!replay.playing || replay.i >= replay.steps.length) return;
    const cur = replay.steps[replay.i - 1];
    const next = () => setReplay((r) => (r ? { ...r, i: r.i + 1, playing: r.i + 1 < r.steps.length } : r));
    let off = false;
    let timer = 0;
    const sp = replay.speed || 1;
    if (cur?.cut) void replayDesk.current.landed.then(() => !off && (timer = window.setTimeout(next, Math.max(700, WATCH_MS / sp))));
    else timer = window.setTimeout(next, replay.i === 0 ? 300 : stepDelay(cur) / sp);
    return () => {
      off = true;
      clearTimeout(timer);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [replay?.i, replay?.playing, replay?.speed]);
  // straight on to the next version: the conversation up to it shows at once, and it flies onto the desk
  const replayNextCut = () =>
    setReplay((r) => {
      if (!r) return r;
      const k = r.steps.findIndex((x, j) => j >= r.i && !!x.cut);
      return k < 0 ? r : { ...r, i: k + 1, playing: true };
    });
  const replaySpeed = () =>
    setReplay((r) => {
      if (!r) return r;
      const speed = SPEEDS[(SPEEDS.indexOf(r.speed) + 1) % SPEEDS.length];
      localStorage.setItem("lev.replaySpeed", String(speed));
      return { ...r, speed };
    });
  // to the end of the next stretch of conversation (or of this one, while it's still playing)
  const replayNext = () =>
    setReplay((r) => {
      if (!r) return r;
      const turn = r.steps[Math.max(0, r.i - 1)]?.turn ?? 1;
      const want = r.i > 0 && r.steps[r.i] && r.steps[r.i].turn !== turn ? r.steps[r.i].turn : turn;
      let j = r.i;
      while (j < r.steps.length && r.steps[j].turn <= want) j++;
      return { ...r, i: j, playing: false };
    });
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
    if (replay) endReplay(); // talking ends the replay: the chat shows the live conversation again
    push({ kind: "user", text });
    markLive();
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
    if (working ? steer(text) : say(text)) setInput("");
  };

  // "Export final video" on the desk asks 开拍 in the chat, which exports with the cut plugin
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

  const answer = (id: string, allow: boolean) => {
    if (!send({ type: "approve", id, allow })) return;
    setItems((xs) =>
      xs.map((x) => (x.kind === "approval" && x.id === id ? { ...x, state: allow ? "approved" : "denied" } : x)),
    );
  };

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
    : runningTool
      ? t("running", { tool: shortTool(runningTool.call.split("(")[0]) })
      : t("working");
  const secs = Math.max(0, Math.floor((now - startedAt) / 1000));
  const workingRow = working && (
    <div className="working">
      <span className="rec" aria-hidden="true" /> {workingLabel}… <span className="num">{secs}s</span>
    </div>
  );

  // the chat's input box and status line; the canvas floats the same one over its plane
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

  // the running turn for the canvas: the last request and everything after it
  const lastUser = items.findLastIndex((x) => x.kind === "user" && !x.steer);
  const live: LiveTurn | null =
    liveOpen && lastUser >= 0
      ? {
          request: (items[lastUser] as Extract<Item, { kind: "user" }>).text,
          body: (
            <>
              {items.slice(lastUser + 1).map((it, i) => (
                <ItemView key={i} item={it} t={t} onAnswer={answer} project={pid} />
              ))}
              {workingRow}
            </>
          ),
          cuts: (desk.versions ?? [])
            .filter((v) => (Number(v.id.replace(/^v/, "")) || 0) > liveBase.current && !v.task)
            .map((v) => v.id),
        }
      : null;

  const outputKey = output.map((f) => `${f.name}@${f.mtime ?? 0}`).join("|");
  const finished = useWorks(pid, outputKey);
  useEffect(() => {
    // nothing finished yet: the shelf has nothing to show, so the view used last
    if (finished.loaded && !finished.works.length && view === "shelf" && !chose.current) setView(lastView());
  }, [finished.loaded, finished.works.length]);
  const switchView = (next: "shelf" | "desk" | "canvas") => {
    chose.current = true;
    setView(next);
    if (next !== "shelf") localStorage.setItem("lev.view", next);
    requestAnimationFrame(() => inputRef.current?.focus({ preventScroll: true }));
  };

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
          <div className="view-switch" role="group" aria-label={t("viewLabel")}>
            <button className={view === "shelf" ? "on" : ""} aria-pressed={view === "shelf"} data-guide="view-shelf" onClick={() => switchView("shelf")}>
              {t("viewShelf")}
            </button>
            <button className={view === "desk" ? "on" : ""} aria-pressed={view === "desk"} data-guide="view-desk" onClick={() => switchView("desk")}>
              {t("viewDesk")}
            </button>
            <button
              className={view === "canvas" ? "on" : ""}
              aria-pressed={view === "canvas"}
              onClick={() => switchView("canvas")}
            >
              {t("viewCanvas")}
            </button>
          </div>
          {savedTurns > 0 && !replay && (
            <button className="btn btn-line btn-small bar-replay" onClick={startReplay} title={t("rp_tip")}>
              ▶ {t("rp_start")}
            </button>
          )}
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
      <div className={view === "canvas" ? "work is-canvas" : view === "shelf" ? "work is-shelf" : "work"} {...dropHandlers}>
        {dragging && (
          <div className="drop-overlay">
            <div>{t("dropHere")}</div>
          </div>
        )}

        <aside className="files" aria-label={t("files")}>
          <FileList
            title={t("media")}
            files={media}
            project={pid}
            folder="media"
            empty={t("noMedia")}
            onOpen={(name) => desk.preview({ folder: "media", name })}
            action={
              <button className="btn btn-solid btn-small" onClick={() => fileInputRef.current?.click()} disabled={!pid}>
                ＋ {t("upload")}
              </button>
            }
          >
            {uploads.map((u) => (
              <li key={u.id} className={u.error ? "file upload err" : "file upload"}>
                <div className="file-thumb">
                  <span className="num">{u.error ? "!" : `${u.total ? Math.floor((u.loaded / u.total) * 100) : 0}%`}</span>
                </div>
                <div className="file-info">
                  <span className="fname" title={u.name}>
                    {u.name}
                  </span>
                  {u.error ? (
                    <button className="link err-text" onClick={() => setUploads((us) => us.filter((x) => x.id !== u.id))}>
                      {u.error} ×
                    </button>
                  ) : (
                    <div className="bar-progress">
                      <div style={{ width: `${u.total ? (u.loaded / u.total) * 100 : 0}%` }} />
                    </div>
                  )}
                </div>
              </li>
            ))}
          </FileList>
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
          <FileList
            title={t("output")}
            files={output}
            project={pid}
            folder="output"
            empty={t("noOutput2")}
            onOpen={(name) => desk.preview({ folder: "output", name })}
          />
        </aside>

        {view === "canvas" ? (
          <Canvas
            t={t}
            project={pid}
            sessions={sessions}
            versions={desk.versions}
            live={live}
            working={working}
            composer={composerBox}
            crew={crew}
            onOpenVersion={(id) => {
              switchView("desk");
              desk.pick(id);
            }}
          />
        ) : (
          <>
          {view === "shelf" ? (
            <Shelf
              t={t}
              project={pid}
              works={finished.works}
              loaded={finished.loaded}
              media={media}
              open={shelfOpen}
              onOpen={setShelfOpen}
              onContinue={(w) => {
                setInput(t("sh_continueText", { title: w.title, file: w.file }));
                requestAnimationFrame(() => inputRef.current?.focus({ preventScroll: true }));
              }}
              onDesk={(w) => {
                switchView("desk");
                if (w?.version) desk.pick(w.version);
              }}
              upload={
                <button className="btn btn-line btn-small" onClick={() => fileInputRef.current?.click()} disabled={!pid}>
                  ＋ {t("upload")}
                </button>
              }
            />
          ) : (
          <>
          <Monitor
            desk={desk}
            t={t}
            project={pid}
            busy={working || conn !== "open"}
            exporting={exporting}
            onExport={exportVersion}
            crew={crew}
            working={working}
            lang={lang}
            outputKey={outputKey}
          />
          <Timeline desk={desk} t={t} project={pid} media={media} crew={crew} />
          </>
          )}

          <main className="chat" data-guide="chat">
            {replay && (
              <div className="replay-bar" role="group" aria-label={t("rp_title")}>
                <span className="replay-t">
                  <b>{t("rp_title")}</b>{" "}
                  <span className="dim num">
                    {t("rp_turn", { n: replay.steps[Math.max(0, replay.i - 1)]?.label ?? 1, all: replay.turns })}
                  </span>
                </span>
                <button
                  className="btn btn-line btn-small"
                  onClick={() =>
                    setReplay((r) =>
                      r && (r.i >= r.steps.length ? { ...r, i: 0, playing: true } : { ...r, playing: !r.playing }),
                    )
                  }
                >
                  {replay.i >= replay.steps.length ? t("rp_again") : replay.playing ? t("rp_pause") : t("rp_play")}
                </button>
                <button
                  className="btn btn-line btn-small"
                  onClick={replayNextCut}
                  disabled={!replay.steps.some((x, j) => j >= replay.i && x.cut)}
                  title={t("rp_nextCutTip")}
                >
                  {t("rp_nextCut")}
                </button>
                <button className="btn btn-line btn-small" onClick={replayNext} disabled={replay.i >= replay.steps.length}>
                  {t("rp_next")}
                </button>
                <button className="btn btn-line btn-small num" onClick={replaySpeed} title={t("rp_speed")} aria-label={`${t("rp_speed")} ${replay.speed}×`}>
                  {replay.speed}×
                </button>
                <button className="btn btn-line btn-small" onClick={endReplay}>
                  {t("rp_exit")}
                </button>
                <div className="replay-progress" aria-hidden="true">
                  <div style={{ width: `${(replay.i / Math.max(1, replay.steps.length)) * 100}%` }} />
                </div>
              </div>
            )}
            <div className="messages" ref={listRef}>
              <div className="thread">
                {replay ? (
                  <>
                    {replay.steps.slice(0, replay.i).map((s, i) => (
                      <ItemView key={i} item={s.item} t={t} onAnswer={answer} project={pid} />
                    ))}
                    {replay.i >= replay.steps.length && (
                      <div className="replay-end">
                        <p>{t("rp_done")}</p>
                        {tryLines.length > 0 && (
                          <div className="replay-try">
                            {tryLines.map((line) => (
                              <button key={line} className="chip" onClick={() => (setInput(line), endReplay(), inputRef.current?.focus())}>
                                {line}
                              </button>
                            ))}
                          </div>
                        )}
                      </div>
                    )}
                  </>
                ) : (
                  <>
                    {items.length === 0 &&
                      (project?.tutorial && savedTurns > 0 ? (
                        <div className="replay-start">
                          <p>{t("rp_intro", { n: savedTurns })}</p>
                          <button className="btn btn-solid btn-small" onClick={startReplay}>
                            ▶ {t("rp_start")}
                          </button>
                        </div>
                      ) : (
                        <p className="chat-empty">{t("chatEmpty")}</p>
                      ))}
                    {items.map((it, i) => (
                      <ItemView key={i} item={it} t={t} onAnswer={answer} project={pid} />
                    ))}
                    {workingRow}
                  </>
                )}
              </div>
            </div>

            {composerBox}
          </main>
          </>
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

function FileList({
  title,
  files,
  project,
  folder,
  empty,
  onOpen,
  action,
  children,
}: {
  title: string;
  files: FileInfo[];
  project: string;
  folder: "media" | "output";
  empty: string;
  onOpen: (name: string) => void;
  action?: ReactNode;
  children?: ReactNode;
}) {
  const hasUploads = Array.isArray(children) ? children.length > 0 : !!children;
  return (
    <section className="file-sec">
      <div className="file-sec-h">
        <h2 className="display">
          {title}
          {files.length > 0 && <b className="num">{files.length}</b>}
        </h2>
        {action}
      </div>
      {files.length === 0 && !hasUploads ? (
        <div className="dim small file-empty">{empty}</div>
      ) : (
        <ul>
          {files.map((f) => {
            const kind = fileKind(f.name);
            return (
              <li
                key={f.name}
                className="file"
                data-src={`${folder}/${f.name}`}
                role="button"
                tabIndex={0}
                onClick={() => onOpen(f.name)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    onOpen(f.name);
                  }
                }}
                title={f.summary ? `${f.name}\n${f.summary}` : f.name}
              >
                <div className="file-thumb">
                  {(kind === "video" || kind === "image") && project ? (
                    <img
                      src={thumbUrl(project, `${folder}/${f.name}`, f.mtime ?? "")}
                      alt=""
                      loading="lazy"
                      onError={(e) => e.currentTarget.remove()}
                    />
                  ) : null}
                  <span aria-hidden="true">{kind === "audio" ? "♪" : kind === "other" ? "·" : "▶"}</span>
                </div>
                <div className="file-info">
                  <span className="fname">{f.name}</span>
                  <span className="dim small num file-meta">
                    {[
                      f.duration ? fmtDur(f.duration) : "",
                      f.width && f.height ? `${f.width}×${f.height}` : "",
                      fmtSize(f.size),
                    ]
                      .filter(Boolean)
                      .join(" · ")}
                  </span>
                  {f.summary && <span className="file-sum">{f.summary}</span>}
                </div>
              </li>
            );
          })}
          {children}
        </ul>
      )}
    </section>
  );
}

function ItemView({
  item,
  t,
  onAnswer,
  project,
}: {
  item: Item;
  t: T;
  onAnswer: (id: string, allow: boolean) => void;
  project: string;
}) {
  switch (item.kind) {
    case "video":
      return (
        <div className="result-card">
          <div className="result-head">
            <span>
              <span className="rec" aria-hidden="true" /> {t("newOutput")} · <b>output/{item.name}</b>
            </span>
            <a className="btn btn-line btn-small" data-guide="output" href={fileUrl(project, `output/${item.name}`, true)}>
              {t("download")}
            </a>
          </div>
          <MediaView kind={fileKind(item.name)} src={item.url} />
        </div>
      );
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
          <Markdown text={item.text} />
        </div>
      );
    case "tool":
      return <ToolRow item={item} t={t} />;
    case "approval":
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
