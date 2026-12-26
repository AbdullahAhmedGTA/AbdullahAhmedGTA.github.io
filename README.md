# Abdullah Ahmed — Portfolio

Bilingual (English / Arabic) static portfolio. No frameworks; the only JavaScript is the self-contained Inventory Control Tower demo and a small script that sizes its frame.

- Edit content in `content.py` (English and Arabic side by side).
- Build: `python build.py` → writes everything into `docs/`. The demo is re-copied from the local Inventory Control Tower project when that folder exists; otherwise the copy already in `docs/demo/` is kept.
- Preview: `python -m http.server 8765 --directory docs` → http://127.0.0.1:8765/
- Deploy: repository `AbdullahAhmedGTA.github.io`, Settings → Pages → Deploy from branch `main`, folder `/docs`.

Search for `[TODO` in `docs/` to find missing assets before publishing.
