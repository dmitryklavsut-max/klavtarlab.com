// klavtar-games-hub: catalog page at games.klavtarlab.com/ and /tochki-osada/* proxy.
// Routes: games.klavtarlab.com/ , games.klavtarlab.com/index.html , games.klavtarlab.com/_hub/* , games.klavtarlab.com/tochki-osada*
// All other paths stay with the klavtar-games worker (CraftyKrafts) on the custom domain.
// Page + images live in one JSON bundle (BUNDLE_URL) built by build_hub.py.
let cache = null;
async function bundle(env) {
  if (cache && cache.url === env.BUNDLE_URL) return cache.data;
  const r = await fetch(env.BUNDLE_URL, { cf: { cacheTtl: 86400, cacheEverything: true } });
  if (!r.ok) throw new Error("bundle " + r.status);
  const data = await r.json();
  cache = { url: env.BUNDLE_URL, data };
  return data;
}
const b64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const p = url.pathname;
    if (p === "/tochki-osada") return Response.redirect(url.origin + "/tochki-osada/" + url.search, 301);
    if (p.startsWith("/tochki-osada/")) {
      const t = new URL(req.url);
      t.hostname = "tochki-osada.klavtarlab.workers.dev";
      t.pathname = p.slice("/tochki-osada".length) || "/";
      return env.TOCHKI.fetch(new Request(t, req));
    }
    const b = await bundle(env);
    if (p === "/" || p === "/index.html") {
      return new Response(b.html, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=300" } });
    }
    const a = b.assets[p];
    if (a) return new Response(b64(a[1]), { headers: { "content-type": a[0], "cache-control": "public, max-age=86400" } });
    return new Response("Not found", { status: 404 });
  },
};
