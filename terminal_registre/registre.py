"""Chargement du registre CSV et recherche.

Schéma réel du registre (9 colonnes) :
nom, type, ville_pays, thematiques, intersection_syntropie,
contact, priorite, statut, section.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path

COLONNES = (
    "nom", "type", "ville_pays", "thematiques", "intersection_syntropie",
    "contact", "priorite", "statut", "section",
)


def normaliser(texte: str) -> str:
    """Minuscules, espaces réduits, accents conservés.

    Règle réelle de la banque : la comparaison écrase la casse et les
    espaces multiples, et conserve les accents (é reste é).
    """
    return " ".join((texte or "").lower().split())


@dataclass
class Entree:
    nom: str = ""
    type: str = ""
    ville_pays: str = ""
    thematiques: str = ""
    intersection_syntropie: str = ""
    contact: str = ""
    priorite: str = ""
    statut: str = ""
    section: str = ""
    ligne: int = 0  # numéro de ligne dans le CSV (en-tête = 1)

    def vers_dict(self) -> dict:
        return {c: getattr(self, c) for c in COLONNES} | {"ligne": self.ligne}


def charger_registre(chemin: str | Path) -> list[Entree]:
    chemin = Path(chemin)
    entrees: list[Entree] = []
    with chemin.open(encoding="utf-8-sig", newline="") as f:
        lecteur = csv.DictReader(f)
        manquantes = [c for c in COLONNES if c not in (lecteur.fieldnames or [])]
        if manquantes:
            raise ValueError(f"Colonnes absentes du CSV : {', '.join(manquantes)}")
        for i, brut in enumerate(lecteur, start=2):
            valeurs = {c: (brut.get(c) or "").strip() for c in COLONNES}
            if not any(valeurs.values()):
                continue
            entrees.append(Entree(**valeurs, ligne=i))
    return entrees


def rechercher(
    entrees: list[Entree],
    texte: str = "",
    type_: str = "",
    section: str = "",
    priorite: str = "",
    statut: str = "",
    page: int = 1,
    par_page: int = 20,
) -> dict:
    """Recherche texte libre + filtres exacts normalisés, avec pagination."""
    q = normaliser(texte)
    filtres = {
        "type": normaliser(type_),
        "section": normaliser(section),
        "priorite": normaliser(priorite),
        "statut": normaliser(statut),
    }

    def correspond(e: Entree) -> bool:
        if q:
            foin = normaliser(
                " ".join([e.nom, e.ville_pays, e.thematiques,
                          e.intersection_syntropie, e.type, e.section])
            )
            if q not in foin:
                return False
        return all(
            not valeur or normaliser(getattr(e, champ)) == valeur
            for champ, valeur in filtres.items()
        )

    resultats = [e for e in entrees if correspond(e)]
    page = max(1, page)
    par_page = max(1, min(par_page, 200))
    debut = (page - 1) * par_page
    return {
        "total": len(resultats),
        "page": page,
        "par_page": par_page,
        "pages": (len(resultats) + par_page - 1) // par_page if resultats else 0,
        "resultats": [e.vers_dict() for e in resultats[debut:debut + par_page]],
    }


def lister_sections(entrees: list[Entree]) -> list[dict]:
    compteurs: dict[str, int] = {}
    for e in entrees:
        compteurs[e.section] = compteurs.get(e.section, 0) + 1
    return [
        {"section": s, "total": n}
        for s, n in sorted(compteurs.items(), key=lambda kv: (-kv[1], kv[0]))
    ]


_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def nature_contact(contact: str) -> str:
    """Classe un contact : email, formulaire, ou absent."""
    c = (contact or "").strip()
    if not c:
        return "absent"
    if "formulaire" in c.lower():
        return "formulaire"
    if _EMAIL.search(c):
        return "email"
    return "autre"
