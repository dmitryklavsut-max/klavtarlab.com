import base64, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
html = open(os.path.join(H, "index.html"), encoding="utf-8").read()
# brand mark (same as klavtarlab.com)
L = [4, 6, 9, 5, 7, 3, 8, 5, 4, 6, 9, 4, 7, 5, 3, 6]
mark = ""
for i, l in enumerate(L):
    a = i / 16 * 2 * math.pi - math.pi / 2
    c = "#2f3beb" if l > 7.5 else "currentColor"
    mark += f'<line x1="{6.2*math.cos(a):.2f}" y1="{6.2*math.sin(a):.2f}" x2="{(6.2+l)*math.cos(a):.2f}" y2="{(6.2+l)*math.sin(a):.2f}" stroke="{c}" stroke-width="1.6" stroke-linecap="round"/>'
# shaggy fur outline around the face
pts = []
n = 64
for i in range(n * 2):
    a = i / (n * 2) * 2 * math.pi
    r = 74 if i % 2 == 0 else 84 + (6 if i % 6 == 1 else 0)
    pts.append(f"{r*math.cos(a):.1f} {r*math.sin(a):.1f}")
fur = "M" + " L".join(pts) + "Z"
holes = "".join(f'<rect x="{x}" y="226" width="10" height="7" rx="1.5"/><rect x="{x}" y="265" width="10" height="7" rx="1.5"/>' for x in range(-10, 500, 22))
html = html.replace("__MARK__", mark).replace("__FUR__", fur).replace("__HOLES__", holes)
favicon = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-16 -16 32 32">' + mark.replace("currentColor", "#12151c") + "</svg>"
assets = {"/_hub/favicon.svg": ("image/svg+xml", favicon.encode())}
for name, ctype in [("crafty.webp", "image/webp"), ("tochki.webp", "image/webp"), ("yubozi.webp", "image/webp"), ("yubi.webp", "image/webp"), ("kino.webp", "image/webp"), ("og.png", "image/png")]:
    p = os.path.join(H, "img", name)
    if os.path.exists(p):
        assets["/_hub/" + name] = (ctype, open(p, "rb").read())
open(os.path.join(H, "dist_index.html"), "w", encoding="utf-8").write(html)
A = {k: [t, base64.b64encode(b).decode()] for k, (t, b) in assets.items()}
worker = """// klavtar-games-hub: catalog page at games.klavtarlab.com/ and proxy for /tochki-osada/*.
// Routes: games.klavtarlab.com/ , games.klavtarlab.com/_hub/* , games.klavtarlab.com/tochki-osada*
// Everything else on the host is served by the klavtar-games worker (CraftyKrafts, custom domain).
const HTML = %s;
const ASSETS = %s;
const b64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const p = url.pathname;
    if (p === "/" || p === "/index.html") {
      return new Response(HTML, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=300" } });
    }
    if (ASSETS[p]) {
      const [type, data] = ASSETS[p];
      return new Response(b64(data), { headers: { "content-type": type, "cache-control": "public, max-age=86400" } });
    }
    if (p === "/tochki-osada") return Response.redirect(url.origin + "/tochki-osada/" + url.search, 301);
    if (p.startsWith("/tochki-osada/")) {
      const target = new URL(req.url);
      target.hostname = "tochki-osada.klavtarlab.workers.dev";
      target.pathname = p.slice("/tochki-osada".length) || "/";
      return env.TOCHKI.fetch(new Request(target, req));
    }
    return new Response("Not found", { status: 404 });
  },
};
""" % (json.dumps(html), json.dumps(A))
open(os.path.join(H, "worker.js"), "w", encoding="utf-8").write(worker)
print("worker.js", len(worker) // 1024, "KB; assets:", list(assets))

json.dump({"html": html, "assets": A}, open(os.path.join(H, "games-hub-bundle.json"), "w"))
print("games-hub-bundle.json written")
