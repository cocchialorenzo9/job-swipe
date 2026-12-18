const SLUG = "e4ed8455-1337-431c-b561-d4cb573940da", PATH = "jobs/test1";   // the only artifact and document this widget touches
const PAL = { ground: { light: "#6B2AA0", dark: "#451B69" }, well: { light: "#571F84", dark: "#331150" }, ink: { light: "#FFFFFF", dark: "#FFFFFF" }, gray: { light: "#FFFFFFC7", dark: "#FFFFFFB8" }, accent: { light: "#FFC9E1", dark: "#FFC9E1" }, muted: { light: "#FFFFFFBF", dark: "#FFFFFF9E" } };
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const system = ({ ground = { light: "#FFFFFF", dark: "#1F1F1F" }, well = { light: "#F4F4F4", dark: "#2C2C2C" }, ink = { light: "#1A1A1A", dark: "#EFEFEF" }, gray = { light: "#1A1A1AB3", dark: "#EFEFEFB3" }, accent = ink, muted = { light: "#1A1A1A9E", dark: "#EFEFEF8C" } } = {}) => {
  const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o });
  return { ground, well, ink, gray, accent, muted, t, second: (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o }),
    round: (icon, label, action, args, o = {}) => Button({ action, args }, Icon(icon, { label, font: 17, color: gray, width: 32, height: 32, ...o })),
    root: { containerBackground: { linear: [ground, ground] }, tint: accent, color: ink, lineGap: 3, padding: 4, ...FULL } }; };

{ const call = connector.call, json = t => { try { const x = typeof t === "string" ? JSON.parse(t) : t; return typeof x === "object" ? x : null; } catch {} }, inner = d => (d && Object.keys(d).join() === "result" ? json(d.result) : null); connector.call = async (tool, input) => { const r = await call(tool, input), d = inner(r.data) ?? json(r.text) ?? (r.text[0] === "{" ? json("[" + r.text.replace(/\}\s*\n\{/g, "},{") + "]") : null) ?? r.data; return { text: r.text, data: d?.result === null && Object.keys(d).length === 1 ? null : inner(d) ?? d }; }; }

const read = async (ctx, tool, input) => { const s = ctx.state; if (s.byTap && !ctx.isTap) return null; if (s.tapUntil > ctx.now) input = s.tapInput; try { const r = await connector.call(tool, input); if (s.tapInput && !s.tapUntil) s.byTap = s.tapInput = null; s.tapUntil = 0; return s.byTap && !r.text && !r.data ? null : r; } catch (e) { if (e.confirm) { s.tapUntil = ctx.now + 20000; s.tapInput = input; } else if (!e.message.endsWith("only in an action, after a tap")) throw e; s.byTap = true; return null; } };

// db_get answers a summary line, then the document in a tag: take the version and the status out of that text.
const parse = text => {
  const v = /"version":\s*(\d+)/.exec(text), d = /<untrusted-document-\w+>\s*(\{[^\n]*\})\s*<\/untrusted-document-/.exec(text);
  if (!/"exists":\s*true/.test(text) || !v || !d) throw new Error("The test document could not be read");
  const o = JSON.parse(d[1]);
  return { version: +v[1], status: typeof o.status === "string" && o.status ? o.status : "pending" };
};

widget = {
  layout: 2,
  initialState: { status: null, version: null, loadedAt: 0, byTap: false, tapUntil: 0, tapInput: null, armed: null },
  refreshMinutes: 30,
  async load(ctx) {
    const s = ctx.state, r = await read(ctx, "db_get", { slug: SLUG, path: PATH });
    if (!r) return;
    Object.assign(s, parse(r.text || ""), { loadedAt: ctx.now, armed: null });
  },
  timeline(ctx) { const s = ctx.state, out = []; if (s.armed && s.armed.until > ctx.now) out.push({ at: s.armed.until, state: { armed: null } }); if (s.tapUntil > ctx.now) out.push({ at: s.tapUntil, state: {} }); return out.sort((x, y) => x.at - y.at); },
  actions: {
    async refresh(ctx) { ctx.isTap = true; return widget.load(ctx); },
    // The one write: status -> "liked" on jobs/test1 of the test artifact, with the version that load() read.
    async like(ctx) {
      const s = ctx.state;
      if (s.status === "liked" || s.version == null) return;
      let r;
      try {
        r = await connector.call("db_write", { slug: SLUG, ops: [{ op: "merge", path: PATH, ifVersion: s.version, data: { status: "liked" } }] });
      } catch (e) {
        if (e.confirm) { s.armed = { id: "like", until: ctx.now + 20000 }; return; }
        throw e;
      }
      const v = r && r.data && r.data.results && r.data.results[0] && r.data.results[0].version;
      s.status = "liked"; s.version = typeof v === "number" ? v : s.version + 1; s.loadedAt = ctx.now; s.armed = null;
    },
  },
  render(ctx) {
    const s = ctx.state, f = ctx.family, { t, second, ink, gray, accent, ground, root: base, round } = system(PAL), root = { ...base, design: "rounded", align: "leading", spacing: 0 };
    const liked = s.status === "liked", have = s.status != null, armed = s.armed && s.armed.until > ctx.now, tapping = s.tapUntil > ctx.now;
    const LEFT = { maxWidth: "infinity", frameAlign: "leading" }, small = f === "small", med = f === "medium", wide = f === "extraWide", xl = f === "extraLarge";
    const heroFont = small ? 20 : med ? 28 : 48, lh = small ? 20 : med ? 24 : xl ? 72 : 56, bh = small ? 36 : med ? 40 : 44;
    const hero = VStack({ align: "leading", spacing: 2, ...LEFT }, second("Status", 15, LEFT), t(have ? s.status : "Not read yet", heroFont, "bold", { contentTransition: "numericText", accentable: true, minScale: 0.6, ...LEFT }));
    const lane = ZStack({ align: liked ? "trailing" : "leading", height: lh, maxWidth: "infinity" },
      Capsule({ fill: { color: ink, opacity: 0.2 }, height: lh, maxWidth: "infinity" }),
      lh >= 48 ? HStack({ maxWidth: "infinity", padding: { horizontal: 20 } }, liked ? second("pending", 15) : null, Spacer(), liked ? null : second("liked", 15)) : null,
      ZStack({ padding: 4 }, ZStack(Circle({ fill: liked ? accent : ink, width: lh - 8, height: lh - 8 }), liked && lh >= 24 ? Icon("check", { font: lh / 2, weight: "bold", color: ground, label: "Liked" }) : null)));
    const refresh = tapping && have ? Button({ action: "refresh" }, t("Tap again", 13, "semibold", { color: ground, background: accent, clip: "capsule", height: 32, padding: { horizontal: 8 }, fixedSize: true }))
      : round("arrow-clockwise", "Refresh", "refresh", undefined, { frameAlign: "topTrailing" });
    const label = !have ? (tapping ? "Tap again" : "Load") : armed ? "Tap again" : liked ? "Liked" : "Mark as liked";
    const btn = (o = {}) => Button({ action: !have ? "refresh" : "like", hidden: have && liked, maxWidth: "infinity" },
      t(label, small ? 13 : 15, "semibold", { color: ground, background: ink, clip: "capsule", height: bh, maxWidth: "infinity", textAlign: "center", padding: { horizontal: 8 }, ...o }));
    const row = (k, v) => HStack({ spacing: 8, maxWidth: "infinity" }, second(k, 15, { fixedSize: true }), Spacer(), v);
    const when = s.loadedAt ? Text({ date: s.loadedAt, style: "relative", font: 15, weight: "semibold", color: ink, lineLimit: 1 }) : t("not yet", 15, "semibold");
    const rows = (n) => VStack({ align: "leading", spacing: 8, ...LEFT }, row("Document", t(PATH, 15, "semibold")), row("Field", t("status", 15, "semibold")), row("Version", t(s.version == null ? "-" : s.version, 15, "semibold")), n > 3 ? row("Read", when) : null,
      n > 3 ? VStack({ align: "leading", background: PAL.well, cornerRadius: 16, padding: 12, maxWidth: "infinity", frameAlign: "leading" }, second("Sets status to liked on this document.", 15, { lineLimit: 2, maxWidth: "infinity", frameAlign: "leading", height: 36 })) : null);
    if (small) return VStack(root, hero, Spacer({ minLength: 4 }), HStack({ spacing: 8, maxWidth: "infinity" }, lane, refresh), Spacer({ minLength: 4 }), btn());
    if (med) return HStack({ ...root, spacing: 16, align: "top" }, VStack({ align: "leading", spacing: 0, maxWidth: "infinity", maxHeight: "infinity" }, hero, Spacer({ minLength: 6 }), lane, Spacer({ minLength: 6 }), second(PATH + " - version " + (s.version == null ? "-" : s.version), 13, LEFT)),
      VStack({ align: "trailing", spacing: 0, width: 140, maxHeight: "infinity" }, refresh, Spacer({ minLength: 4 }), btn({ width: 140 })));
    if (wide) return HStack({ ...root, spacing: 32, align: "top" }, VStack({ align: "leading", spacing: 0, maxWidth: "infinity", maxHeight: "infinity" }, hero, Spacer({ minLength: 16 }), lane),
      VStack({ align: "trailing", spacing: 0, maxWidth: "infinity", maxHeight: "infinity" }, refresh, Spacer({ minLength: 8 }), rows(4), Spacer({ minLength: 16 }), btn()));
    return VStack(root, HStack({ align: "top", maxWidth: "infinity" }, hero, refresh), Spacer({ minLength: 12 }), lane, Spacer({ minLength: 16 }), rows(xl ? 4 : 3), Spacer({ minLength: 16 }), btn());
  },
  extraWide: ctx => widget.render(ctx),
};
