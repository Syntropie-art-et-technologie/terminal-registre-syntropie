"""Serveur HTTP (bibliothèque standard) : API JSON + interface web."""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .qualite import rapport_qualite
from .registre import charger_registre, lister_sections, rechercher

RACINE = Path(__file__).resolve().parent.parent
DEFAUT_CSV = RACINE / "data" / "registre_essai.csv"
DOSSIER_STATIC = RACINE / "static"


def chemin_csv() -> Path:
    return Path(os.environ.get("REGISTRE_CSV", str(DEFAUT_CSV)))


def fabriquer_gestionnaire(chemin: Path):
    entrees = charger_registre(chemin)

    class Gestionnaire(BaseHTTPRequestHandler):
        def _json(self, objet, statut=200):
            corps = json.dumps(objet, ensure_ascii=False).encode("utf-8")
            self.send_response(statut)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(corps)))
            self.end_headers()
            self.wfile.write(corps)

        def do_GET(self):  # noqa: N802
            u = urlparse(self.path)
            params = {k: v[0] for k, v in parse_qs(u.query).items()}
            if u.path == "/api/recherche":
                self._json(rechercher(
                    entrees,
                    texte=params.get("q", ""),
                    type_=params.get("type", ""),
                    section=params.get("section", ""),
                    priorite=params.get("priorite", ""),
                    statut=params.get("statut", ""),
                    page=int(params.get("page", "1") or 1),
                    par_page=int(params.get("par_page", "20") or 20),
                ))
            elif u.path == "/api/qualite":
                self._json(rapport_qualite(entrees))
            elif u.path == "/api/sections":
                self._json({"sections": lister_sections(entrees), "total": len(entrees)})
            elif u.path in ("/", "/index.html"):
                self._fichier(DOSSIER_STATIC / "index.html", "text/html; charset=utf-8")
            elif u.path == "/style.css":
                self._fichier(DOSSIER_STATIC / "style.css", "text/css; charset=utf-8")
            elif u.path == "/app.js":
                self._fichier(DOSSIER_STATIC / "app.js", "text/javascript; charset=utf-8")
            else:
                self._json({"erreur": "route inconnue", "route": u.path}, 404)

        def _fichier(self, chemin_f: Path, type_mime: str):
            if not chemin_f.exists():
                self._json({"erreur": "fichier absent"}, 404)
                return
            corps = chemin_f.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", type_mime)
            self.send_header("Content-Length", str(len(corps)))
            self.end_headers()
            self.wfile.write(corps)

        def log_message(self, *args):  # silence
            pass

    return Gestionnaire


def main() -> None:
    port = int(os.environ.get("PORT", "8765"))
    chemin = chemin_csv()
    serveur = ThreadingHTTPServer(("127.0.0.1", port), fabriquer_gestionnaire(chemin))
    print(f"Terminal registre Syntropie — http://127.0.0.1:{port} — source : {chemin}")
    serveur.serve_forever()


if __name__ == "__main__":
    main()
