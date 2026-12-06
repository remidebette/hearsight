// Drive Safari on an iPhone plugged into the Mac: list its pages, load a URL, run JavaScript in a page or in one of
// its frames (a claude.ai artifact runs in a frame of another origin), and print the result.
//
// It speaks WebKit's inspector protocol through ios_webkit_debug_proxy (Homebrew), which serves the phone's pages
// on localhost:9222. Since iOS 12.2 a page's commands go through its "target" (Target.sendMessageToTarget). The
// phone needs Settings > Apps > Safari > Advanced > Web Inspector on, and one tab open.
// `emulateUserGesture` makes a call count as a tap, so a page can ask for the microphone or start audio.
// Not yet run against a page: the proxy reached the iPhone 12's Safari (iOS 27.2) with no tab open.
//
// Usage (start the proxy first: ios_webkit_debug_proxy -u <udid>:9222):
//   node phone/ios/inspect.mjs pages
//   node phone/ios/inspect.mjs open <page#> <url>
//   node phone/ios/inspect.mjs eval <page#> "<expression>" [--frame <part of the frame's URL>]

const [cmd, ...rest] = process.argv.slice(2);
const PROXY = "http://localhost:9222";

async function pages() {
  const list = await (await fetch(`${PROXY}/json`)).json();
  return list.filter((p) => p.webSocketDebuggerUrl);
}

// One connection to a page: send(method, params) -> result, through the page's target when it has one.
async function connect(page) {
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((ok, fail) => { ws.onopen = ok; ws.onerror = () => fail(new Error("cannot connect to the page")); });
  let target = null, next = 1;
  const waiting = new Map(), events = [];
  const handle = (msg) => {
    if (msg.id && waiting.has(msg.id)) { waiting.get(msg.id)(msg); waiting.delete(msg.id); }
    else if (msg.method) events.push(msg);
  };
  ws.onmessage = (e) => {
    const msg = JSON.parse(e.data);
    if (msg.method === "Target.targetCreated" && !target) target = msg.params.targetInfo.targetId;
    else if (msg.method === "Target.dispatchMessageFromTarget") handle(JSON.parse(msg.params.message));
    else handle(msg);
  };
  await new Promise((r) => setTimeout(r, 500));  // the target, when there is one, is announced on connecting
  const send = (method, params = {}) => new Promise((ok, fail) => {
    const id = next++;
    waiting.set(id, (msg) => (msg.error ? fail(new Error(`${method}: ${msg.error.message}`)) : ok(msg.result)));
    const inner = JSON.stringify({ id, method, params });
    ws.send(target ? JSON.stringify({ id: next++, method: "Target.sendMessageToTarget", params: { targetId: target, message: inner } }) : inner);
  });
  return { send, events, close: () => ws.close() };
}

async function frameContext(c, part) {
  await c.send("Runtime.enable");
  await new Promise((r) => setTimeout(r, 300));
  const { frameTree } = await c.send("Page.getResourceTree");
  const frames = [];
  const walk = (t) => { frames.push(t.frame); for (const ch of t.childFrames ?? []) walk(ch); };
  walk(frameTree);
  const frame = frames.find((f) => f.url.includes(part));
  if (!frame) throw new Error(`no frame with "${part}": ${frames.map((f) => f.url).join(", ")}`);
  const ctx = c.events.filter((e) => e.method === "Runtime.executionContextCreated")
    .map((e) => e.params.context).find((x) => x.frameId === frame.id && x.type === "normal");
  if (!ctx) throw new Error(`no script context for ${frame.url}`);
  return ctx.id;
}

const list = await pages();
if (cmd === "pages") {
  list.forEach((p, i) => console.log(`${i}: ${p.title} — ${p.url}`));
} else if (cmd === "open" || cmd === "eval") {
  const page = list[Number(rest[0])];
  if (!page) throw new Error(`no page ${rest[0]}; run "pages"`);
  const c = await connect(page);
  if (cmd === "open") {
    await c.send("Page.navigate", { url: rest[1] });
    console.log(`opened ${rest[1]}`);
  } else {
    const at = rest.indexOf("--frame");
    const params = { expression: rest[1], returnByValue: true, awaitPromise: true, emulateUserGesture: true };
    if (at > 0) params.contextId = await frameContext(c, rest[at + 1]);
    const r = await c.send("Runtime.evaluate", params);
    if (r.wasThrown) console.log(`thrown: ${r.result.description ?? JSON.stringify(r.result)}`);
    else console.log(typeof r.result.value === "string" ? r.result.value : JSON.stringify(r.result.value ?? r.result.description, null, 1));
  }
  c.close();
} else {
  console.log("usage: inspect.mjs pages | open <page#> <url> | eval <page#> <expression> [--frame <url part>]");
}
