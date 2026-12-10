// The knowledge map's engine (Knowledge.tsx), like Obsidian's graph view, without a library: a small force layout
// (dots push each other apart, links pull linked dots together, every topic has a home on a ring so topics form
// coloured clusters) and a canvas renderer. Drag a dot to move it, drag the background to pan, wheel or pinch to
// zoom; hovering or picking a dot lights it, its links and its neighbours and dims the rest.

export type MapNode = {
  id: string;
  label: string;
  topic: string;
  kind: "note" | "source";
  degree: number;
  origin?: string;
  tags?: string[];
};
export type MapLink = { source: string; target: string; kind: "link" | "source" };
export type MapColors = {
  bg: string;
  ink: string;
  faint: string;
  line: string;
  accent: string;
  source: string;
  topics: Record<string, string>;
  font: string;
};
export type MapState = {
  selected: string; // a node id ("" = none)
  hidden: Set<string>; // topics not shown
  showSources: boolean;
  matches: Set<string> | null; // node ids the search matches (null = no search)
};

type N = MapNode & {
  x: number;
  y: number;
  vx: number;
  vy: number;
  r: number;
  hub: boolean;
  fx: number | null;
  fy: number | null;
  nb: Set<N>;
};
type L = { s: N; t: N; kind: "link" | "source"; strength: number };
type View = { x: number; y: number; k: number };

const REPULSE = 170; // how hard dots push each other apart
const REACH2 = 420 * 420; // farther apart than this they don't push
const LINK_DIST = { link: 52, source: 95 };
const HOME = 0.035; // pull towards the topic's home
const DECAY = 0.4; // velocity lost per tick
const ALPHA_DECAY = 1 - Math.pow(0.001, 1 / 300);
const MIN_K = 0.12;
const MAX_K = 5;

export class KnowledgeMap {
  onSelect: (id: string) => void = () => {};
  private canvas: HTMLCanvasElement;
  private ctx: CanvasRenderingContext2D;
  private nodes: N[] = [];
  private links: L[] = [];
  private byId = new Map<string, N>();
  private homes = new Map<string, { x: number; y: number }>();
  private view: View = { x: 0, y: 0, k: 1 };
  private tween: { from: View; to: View; t0: number } | null = null;
  private w = 0;
  private h = 0;
  private dpr = 1;
  private alpha = 0;
  private raf = 0;
  private dirty = true;
  private hover: N | null = null;
  private state: MapState = { selected: "", hidden: new Set(), showSources: true, matches: null };
  private colors: MapColors;
  private pointers = new Map<number, { x: number; y: number }>();
  private gesture: {
    node: N | null;
    x: number;
    y: number;
    moved: boolean;
    pinch?: { d: number; k: number; mx: number; my: number; vx: number; vy: number };
  } | null = null;
  private fitted = false;
  private hubDeg = 0; // notes with at least this many links get a label at normal zoom (the top 12%)
  private ro: ResizeObserver;

  constructor(canvas: HTMLCanvasElement, colors: MapColors) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d")!;
    this.colors = colors;
    canvas.addEventListener("pointerdown", this.down);
    canvas.addEventListener("pointermove", this.move);
    canvas.addEventListener("pointerup", this.up);
    canvas.addEventListener("pointercancel", this.up);
    canvas.addEventListener("pointerleave", this.leave);
    canvas.addEventListener("wheel", this.wheel, { passive: false });
    this.ro = new ResizeObserver(() => this.resize());
    this.ro.observe(canvas.parentElement ?? canvas);
    this.resize();
  }

  destroy() {
    cancelAnimationFrame(this.raf);
    this.ro.disconnect();
    const c = this.canvas;
    c.removeEventListener("pointerdown", this.down);
    c.removeEventListener("pointermove", this.move);
    c.removeEventListener("pointerup", this.up);
    c.removeEventListener("pointercancel", this.up);
    c.removeEventListener("pointerleave", this.leave);
    c.removeEventListener("wheel", this.wheel);
  }

  /** New data (a reload or the other language): dots already on the map keep their place. */
  setData(nodes: MapNode[], links: MapLink[], topics: string[]) {
    const old = this.byId;
    const R = 40 * Math.sqrt(Math.max(1, nodes.filter((n) => n.kind === "note").length)) + 90;
    this.homes = new Map(
      topics.map((tp, i) => {
        const a = (i / Math.max(1, topics.length)) * Math.PI * 2 - Math.PI / 2;
        return [tp, { x: Math.cos(a) * R, y: Math.sin(a) * R }];
      }),
    );
    let fresh = 0;
    this.nodes = nodes.map((n) => {
      const was = old.get(n.id);
      const home = this.homes.get(n.topic) ?? { x: 0, y: 0 };
      if (!was) fresh++;
      return {
        ...n,
        x: was ? was.x : home.x + (Math.random() - 0.5) * 160,
        y: was ? was.y : home.y + (Math.random() - 0.5) * 160,
        vx: 0,
        vy: 0,
        r: n.kind === "source" ? 2.6 + Math.sqrt(n.degree) * 0.9 : 3.6 + Math.sqrt(n.degree) * 1.45,
        hub: n.id.endsWith("-overview"),
        fx: null,
        fy: null,
        nb: new Set<N>(),
      };
    });
    this.byId = new Map(this.nodes.map((n) => [n.id, n]));
    const count = new Map<N, number>();
    const ls: L[] = [];
    for (const l of links) {
      const s = this.byId.get(l.source);
      const t = this.byId.get(l.target);
      if (!s || !t) continue;
      s.nb.add(t);
      t.nb.add(s);
      count.set(s, (count.get(s) ?? 0) + 1);
      count.set(t, (count.get(t) ?? 0) + 1);
      ls.push({ s, t, kind: l.kind, strength: 1 });
    }
    for (const l of ls) l.strength = 0.9 / Math.min(count.get(l.s) ?? 1, count.get(l.t) ?? 1);
    this.links = ls;
    this.hover = null;
    const ds = this.nodes.filter((n) => n.kind === "note").map((n) => n.degree).sort((a, b) => b - a);
    this.hubDeg = ds.length ? Math.max(2, ds[Math.min(ds.length - 1, Math.floor(ds.length * 0.12))]) : 0;
    if (fresh > nodes.length / 2) {
      // a new map: settle most of the way before the first frame, then let it breathe
      this.alpha = 1;
      for (let i = 0; i < 170; i++) this.tick();
      this.fit(false);
    } else {
      this.alpha = Math.max(this.alpha, fresh ? 0.3 : 0.05);
    }
    this.redraw();
  }

  setState(s: Partial<MapState>) {
    const before = this.state;
    this.state = { ...this.state, ...s };
    if (s.hidden !== undefined || (s.showSources !== undefined && s.showSources !== before.showSources)) {
      this.alpha = Math.max(this.alpha, 0.35); // what's left closes up
    }
    this.redraw();
  }

  setColors(c: MapColors) {
    this.colors = c;
    this.redraw();
  }

  /** Show every visible dot. */
  fit(animate = true) {
    const vis = this.nodes.filter((n) => this.visible(n));
    if (!vis.length || !this.w) return;
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const n of vis) {
      x0 = Math.min(x0, n.x - n.r);
      y0 = Math.min(y0, n.y - n.r);
      x1 = Math.max(x1, n.x + n.r);
      y1 = Math.max(y1, n.y + n.r);
    }
    const pad = 48;
    const k = Math.max(MIN_K, Math.min(1.6, (this.w - pad * 2) / (x1 - x0 || 1), (this.h - pad * 2) / (y1 - y0 || 1)));
    const to = { k, x: this.w / 2 - ((x0 + x1) / 2) * k, y: this.h / 2 - ((y0 + y1) / 2) * k };
    this.go(to, animate);
    this.fitted = true;
  }

  /** Bring a dot into view (centre it when it's off screen or near the edge). */
  reveal(id: string) {
    const n = this.byId.get(id);
    if (!n || !this.w) return;
    const v = this.view;
    const sx = v.x + n.x * v.k;
    const sy = v.y + n.y * v.k;
    const m = Math.min(this.w, this.h) * 0.18;
    const k = Math.max(v.k, 0.9);
    if (sx > m && sx < this.w - m && sy > m && sy < this.h - m && k === v.k) return;
    this.go({ k, x: this.w / 2 - n.x * k, y: this.h / 2 - n.y * k }, true);
  }

  zoomBy(f: number) {
    this.zoomAt(this.w / 2, this.h / 2, this.view.k * f, true);
  }

  // ---- simulation ----

  private visible(n: N) {
    if (n.kind === "source") return this.state.showSources && [...n.nb].some((m) => !this.state.hidden.has(m.topic));
    return !this.state.hidden.has(n.topic);
  }

  private tick() {
    const a = this.alpha;
    const ns = this.nodes.filter((n) => this.visible(n));
    const len = ns.length;
    for (let i = 0; i < len; i++) {
      const p = ns[i];
      for (let j = i + 1; j < len; j++) {
        const q = ns[j];
        let dx = q.x - p.x;
        let dy = q.y - p.y;
        let l = dx * dx + dy * dy;
        if (l > REACH2) continue;
        if (l < 1) {
          dx = Math.random() - 0.5;
          dy = Math.random() - 0.5;
          l = 1;
        }
        const w = (REPULSE * a) / Math.max(l, 30);
        p.vx -= dx * w;
        p.vy -= dy * w;
        q.vx += dx * w;
        q.vy += dy * w;
      }
    }
    for (const l of this.links) {
      const { s, t } = l;
      if (!this.visible(s) || !this.visible(t)) continue;
      let dx = t.x + t.vx - s.x - s.vx;
      let dy = t.y + t.vy - s.y - s.vy;
      const d = Math.sqrt(dx * dx + dy * dy) || 1e-6;
      const f = ((d - LINK_DIST[l.kind]) / d) * a * l.strength;
      dx *= f;
      dy *= f;
      const bias = s.nb.size / (s.nb.size + t.nb.size || 1);
      t.vx -= dx * bias;
      t.vy -= dy * bias;
      s.vx += dx * (1 - bias);
      s.vy += dy * (1 - bias);
    }
    for (const n of ns) {
      const home = n.kind === "note" ? this.homes.get(n.topic) : undefined;
      const hx = home ? home.x : 0;
      const hy = home ? home.y : 0;
      const k = home ? HOME : 0.012;
      n.vx += (hx - n.x) * k * a;
      n.vy += (hy - n.y) * k * a;
    }
    for (const n of ns) {
      if (n.fx !== null && n.fy !== null) {
        n.x = n.fx;
        n.y = n.fy;
        n.vx = n.vy = 0;
        continue;
      }
      n.vx *= 1 - DECAY;
      n.vy *= 1 - DECAY;
      n.x += n.vx;
      n.y += n.vy;
    }
    this.alpha += (0 - this.alpha) * ALPHA_DECAY;
  }

  // ---- drawing ----

  private redraw() {
    this.dirty = true;
    if (!this.raf) this.raf = requestAnimationFrame(this.loop);
  }

  private loop = (now: number) => {
    this.raf = 0;
    if (this.alpha > 0.004) {
      this.tick();
      this.dirty = true;
    }
    if (this.tween) {
      const p = Math.min(1, (now - this.tween.t0) / 380);
      const e = 1 - Math.pow(1 - p, 3);
      const { from: f, to } = this.tween;
      this.view = { x: f.x + (to.x - f.x) * e, y: f.y + (to.y - f.y) * e, k: f.k + (to.k - f.k) * e };
      if (p >= 1) this.tween = null;
      this.dirty = true;
    }
    if (this.dirty) {
      this.draw();
      this.dirty = false;
    }
    if (this.alpha > 0.004 || this.tween) this.raf = requestAnimationFrame(this.loop);
  };

  private resize() {
    const box = (this.canvas.parentElement ?? this.canvas).getBoundingClientRect();
    const w = Math.max(1, Math.round(box.width));
    const h = Math.max(1, Math.round(box.height));
    this.dpr = Math.min(2, window.devicePixelRatio || 1);
    if (w === this.w && h === this.h && this.canvas.width === Math.round(w * this.dpr)) return;
    const was = { w: this.w, h: this.h };
    this.w = w;
    this.h = h;
    this.canvas.width = Math.round(w * this.dpr);
    this.canvas.height = Math.round(h * this.dpr);
    this.canvas.style.width = `${w}px`;
    this.canvas.style.height = `${h}px`;
    if (!this.fitted) this.fit(false);
    else if (was.w) {
      this.view.x += (w - was.w) / 2;
      this.view.y += (h - was.h) / 2;
    }
    this.redraw();
  }

  private draw() {
    const { ctx, view: v, dpr, colors: c } = this;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, this.w, this.h);
    const sel = this.byId.get(this.state.selected) ?? null;
    const focus = this.hover ?? sel;
    const near = focus?.nb ?? null;
    const matches = this.state.matches;
    const dimming = !!focus || !!matches;
    const lit = (n: N) => !dimming || n === focus || !!near?.has(n) || !!matches?.has(n.id) || n === sel;
    const vis = this.nodes.filter((n) => this.visible(n));

    ctx.setTransform(dpr * v.k, 0, 0, dpr * v.k, dpr * v.x, dpr * v.y);
    // links: the quiet ones, then the focused dot's on top
    ctx.lineWidth = 1 / v.k;
    ctx.strokeStyle = c.line;
    ctx.globalAlpha = dimming ? 0.1 : 0.42;
    ctx.beginPath();
    const hot: L[] = [];
    for (const l of this.links) {
      if (!this.visible(l.s) || !this.visible(l.t)) continue;
      if (focus && (l.s === focus || l.t === focus)) {
        hot.push(l);
        continue;
      }
      ctx.moveTo(l.s.x, l.s.y);
      ctx.lineTo(l.t.x, l.t.y);
    }
    ctx.stroke();
    if (hot.length) {
      ctx.globalAlpha = 0.95;
      ctx.strokeStyle = c.accent;
      ctx.lineWidth = 1.6 / v.k;
      ctx.beginPath();
      for (const l of hot) {
        ctx.moveTo(l.s.x, l.s.y);
        ctx.lineTo(l.t.x, l.t.y);
      }
      ctx.stroke();
    }
    // dots
    for (const n of vis) {
      ctx.globalAlpha = lit(n) ? 1 : 0.16;
      const col = n.kind === "source" ? c.source : c.topics[n.topic] ?? c.faint;
      ctx.beginPath();
      ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
      if (n.kind === "source") {
        ctx.fillStyle = c.bg;
        ctx.fill();
        ctx.lineWidth = 1.4 / v.k;
        ctx.strokeStyle = col;
        ctx.stroke();
      } else {
        ctx.fillStyle = col;
        ctx.fill();
      }
      if (n.origin === "user" && n.kind === "note") {
        ctx.lineWidth = 1.4 / v.k;
        ctx.strokeStyle = c.ink;
        ctx.stroke();
      }
      if (n === sel || matches?.has(n.id) || n === this.hover) {
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.r + 3.2 / v.k, 0, Math.PI * 2);
        ctx.lineWidth = (n === sel ? 2.2 : 1.4) / v.k;
        ctx.strokeStyle = c.accent;
        ctx.stroke();
      }
    }
    // labels, in screen space so they stay readable at any zoom
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.font = `12px ${c.font}`;
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    ctx.lineJoin = "round";
    const hubDeg = this.hubDeg;
    for (const n of vis) {
      let a = 0;
      if (n === focus || n === sel || near?.has(n) || matches?.has(n.id)) a = 1;
      else if (dimming) a = 0;
      else if (v.k >= 1.45) a = 0.85;
      else if (n.hub && v.k >= 0.3) a = 0.95;
      else if (v.k >= 0.8 && n.kind === "note" && n.degree >= hubDeg) a = 0.75;
      if (!a) continue;
      const sx = v.x + n.x * v.k;
      const sy = v.y + (n.y + n.r) * v.k + 4;
      if (sx < -80 || sx > this.w + 80 || sy < -20 || sy > this.h + 20) continue;
      const text = n.label.length > 26 ? `${n.label.slice(0, 25)}…` : n.label;
      ctx.globalAlpha = a;
      ctx.font = n.hub || n === focus ? `600 12.5px ${c.font}` : `12px ${c.font}`;
      ctx.lineWidth = 3.5;
      ctx.strokeStyle = c.bg;
      ctx.strokeText(text, sx, sy);
      ctx.fillStyle = n.kind === "source" ? c.faint : c.ink;
      ctx.fillText(text, sx, sy);
    }
    ctx.globalAlpha = 1;
  }

  // ---- input ----

  private at(e: PointerEvent | WheelEvent) {
    const b = this.canvas.getBoundingClientRect();
    return { x: e.clientX - b.left, y: e.clientY - b.top };
  }

  private nodeAt(x: number, y: number): N | null {
    const v = this.view;
    const wx = (x - v.x) / v.k;
    const wy = (y - v.y) / v.k;
    let best: N | null = null;
    let bd = Infinity;
    for (const n of this.nodes) {
      if (!this.visible(n)) continue;
      const d = Math.hypot(n.x - wx, n.y - wy);
      const reach = n.r + 6 / v.k;
      if (d <= reach && d < bd) {
        best = n;
        bd = d;
      }
    }
    return best;
  }

  private go(to: View, animate: boolean) {
    if (animate) {
      this.tween = { from: { ...this.view }, to, t0: performance.now() };
    } else {
      this.view = to;
      this.tween = null;
    }
    this.redraw();
  }

  private zoomAt(x: number, y: number, k: number, animate = false) {
    const v = this.view;
    const nk = Math.max(MIN_K, Math.min(MAX_K, k));
    const to = { k: nk, x: x - ((x - v.x) / v.k) * nk, y: y - ((y - v.y) / v.k) * nk };
    this.go(to, animate);
  }

  private down = (e: PointerEvent) => {
    const p = this.at(e);
    this.canvas.setPointerCapture(e.pointerId);
    this.pointers.set(e.pointerId, p);
    this.tween = null;
    if (this.pointers.size === 2) {
      const [a, b] = [...this.pointers.values()];
      if (this.gesture?.node) {
        this.gesture.node.fx = this.gesture.node.fy = null;
      }
      this.gesture = {
        node: null,
        x: p.x,
        y: p.y,
        moved: true,
        pinch: { d: Math.hypot(a.x - b.x, a.y - b.y) || 1, k: this.view.k, mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2, vx: this.view.x, vy: this.view.y },
      };
      return;
    }
    const node = this.nodeAt(p.x, p.y);
    this.gesture = { node, x: p.x, y: p.y, moved: false };
    if (node) {
      node.fx = node.x;
      node.fy = node.y;
    }
  };

  private move = (e: PointerEvent) => {
    const p = this.at(e);
    const g = this.gesture;
    if (!g) {
      const n = this.nodeAt(p.x, p.y);
      if (n !== this.hover) {
        this.hover = n;
        this.canvas.style.cursor = n ? "pointer" : "grab";
        this.redraw();
      }
      return;
    }
    const prev = this.pointers.get(e.pointerId);
    this.pointers.set(e.pointerId, p);
    if (g.pinch && this.pointers.size >= 2) {
      const [a, b] = [...this.pointers.values()];
      const d = Math.hypot(a.x - b.x, a.y - b.y) || 1;
      const k = Math.max(MIN_K, Math.min(MAX_K, (g.pinch.k * d) / g.pinch.d));
      const mx = (a.x + b.x) / 2;
      const my = (a.y + b.y) / 2;
      // keep the world point that was under the first midpoint under the current one
      const wx = (g.pinch.mx - g.pinch.vx) / g.pinch.k;
      const wy = (g.pinch.my - g.pinch.vy) / g.pinch.k;
      this.view = { k, x: mx - wx * k, y: my - wy * k };
      this.redraw();
      return;
    }
    if (!g.moved && Math.hypot(p.x - g.x, p.y - g.y) < 4) return;
    g.moved = true;
    if (g.node) {
      const v = this.view;
      g.node.fx = (p.x - v.x) / v.k;
      g.node.fy = (p.y - v.y) / v.k;
      this.alpha = Math.max(this.alpha, 0.25);
      this.canvas.style.cursor = "grabbing";
    } else if (prev) {
      this.view = { ...this.view, x: this.view.x + p.x - prev.x, y: this.view.y + p.y - prev.y };
      this.canvas.style.cursor = "grabbing";
    }
    this.redraw();
  };

  private up = (e: PointerEvent) => {
    this.pointers.delete(e.pointerId);
    const g = this.gesture;
    if (!g) return;
    if (this.pointers.size > 0) return; // one finger of a pinch lifted
    this.gesture = null;
    if (g.node) {
      g.node.fx = g.node.fy = null;
    }
    this.canvas.style.cursor = this.hover ? "pointer" : "grab";
    if (!g.moved && e.type === "pointerup") this.onSelect(g.node ? g.node.id : "");
  };

  private leave = () => {
    if (this.hover && !this.gesture) {
      this.hover = null;
      this.redraw();
    }
  };

  private wheel = (e: WheelEvent) => {
    e.preventDefault();
    const p = this.at(e);
    const dy = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaY;
    this.zoomAt(p.x, p.y, this.view.k * Math.exp(-dy * 0.0016));
  };
}
