# games.klavtarlab.com — games catalog

- `index.html` — catalog page (EN/PL/RU, game list in the `GAMES` array).
- `python3 build_hub.py` → `games-hub-bundle.json` (page + images). Upload it to the Higgsfield CDN and set the new URL in the `BUNDLE_URL` variable of the Cloudflare Worker `klavtar-games-hub`.
- `worker-hub.js` — Worker source. Routes: `games.klavtarlab.com/`, `/index.html`, `/_hub/*`, `/tochki-osada*` (proxied to the `tochki-osada` Worker via service binding `TOCHKI`).
- Everything else on the host (CraftyKrafts at `/craftykrafts/`) is served by the `klavtar-games` Worker on the custom domain.
