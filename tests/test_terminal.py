"""Tests du terminal registre : normalisation, doublons, recherche, qualité.

Jeu d'essai fictif uniquement (data/registre_essai.csv).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from terminal_registre.qualite import detecter_doublons, rapport_qualite  # noqa: E402
from terminal_registre.registre import (  # noqa: E402
    Entree, charger_registre, lister_sections, nature_contact, normaliser, rechercher,
)

CSV_ESSAI = RACINE / "data" / "registre_essai.csv"


@pytest.fixture(scope="module")
def entrees():
    return charger_registre(CSV_ESSAI)


def test_chargement_jeu_essai(entrees):
    assert len(entrees) == 22
    assert entrees[0].nom == "Atelier Lumière Fictif"
    assert entrees[0].section.startswith("A01")


def test_normalisation():
    assert normaliser("  Atelier   Lumière  FICTIF ") == "atelier lumière fictif"
    # Accents conservés : é et e restent distincts.
    assert normaliser("Été") == "été"
    assert normaliser("Été") != normaliser("Ete")
    assert normaliser("") == ""
    assert normaliser("   ") == ""


def _entree(nom, ville, **kw):
    return Entree(nom=nom, ville_pays=ville, **kw)


def test_doublons_vrai_positif():
    lignes = [
        _entree("Atelier Lumière Fictif", "Paris France", ligne=2),
        _entree("Atelier  Lumière Fictif", "Paris  France", ligne=3),
        _entree("Autre Lieu", "Paris France", ligne=4),
    ]
    doublons = detecter_doublons(lignes)
    assert len(doublons) == 1
    assert doublons[0]["occurrences"] == 2
    assert doublons[0]["lignes"] == [2, 3]


def test_doublons_vrai_negatif_variante_ville():
    # Même nom, villes différentes : deux entrées distinctes.
    lignes = [
        _entree("Atelier Lumière Fictif", "Paris France", ligne=2),
        _entree("Atelier Lumière Fictif", "Lyon France", ligne=3),
    ]
    assert detecter_doublons(lignes) == []


def test_doublons_dans_jeu_essai(entrees):
    doublons = detecter_doublons(entrees)
    assert len(doublons) == 1
    assert doublons[0]["occurrences"] == 2
    assert doublons[0]["ville_pays"] == "Paris France"


def test_recherche_texte_libre(entrees):
    r = rechercher(entrees, texte="lumière")
    assert r["total"] == 3  # deux à Paris, une à Lyon
    r = rechercher(entrees, texte="poésie")
    assert r["total"] >= 2


def test_recherche_filtres(entrees):
    r = rechercher(entrees, section="R12 — Web3 et studios")
    assert r["total"] == 2
    r = rechercher(entrees, statut="ne plus contacter")
    assert r["total"] == 1
    assert r["resultats"][0]["nom"] == "Festival Signal Estival"
    r = rechercher(entrees, type_="lieu", priorite="haute")
    assert r["total"] >= 1
    assert all(x["type"] == "lieu" and x["priorite"] == "haute" for x in r["resultats"])


def test_recherche_pagination(entrees):
    r = rechercher(entrees, par_page=5, page=2)
    assert r["total"] == 22
    assert r["pages"] == 5
    assert len(r["resultats"]) == 5


def test_nature_contact():
    assert nature_contact("a@b.example") == "email"
    assert nature_contact("formulaire sur le site") == "formulaire"
    assert nature_contact("") == "absent"
    assert nature_contact("téléphone du secrétariat") == "autre"


def test_rapport_qualite_compteurs(entrees):
    q = rapport_qualite(entrees)
    assert q["total"] == 22
    assert sum(q["par_section"].values()) == 22
    assert sum(q["par_statut"].values()) == 22
    assert q["nombre_groupes_doublons"] == 1
    assert q["lignes_en_doublon"] == 2
    # Une ligne sans statut, une ligne au statut inconnu.
    assert q["nombre_statuts_incoherents_ou_absents"] == 2
    assert q["contacts_a_verifier"] == q["par_statut"].get("à vérifier", 0)
    assert q["contacts_a_verifier"] == 5
    assert q["contacts"]["formulaire"] == 4
    assert q["contacts"]["email"] == 16
    assert q["contacts"]["absent"] == 2
    assert q["ecrans"]["ne_plus_contacter"] == 1
    assert q["ecrans"]["deja_contactes"] == 2
    assert 0 < q["taux_contacts_verifies"] < 1


def test_sections(entrees):
    sections = lister_sections(entrees)
    noms = {s["section"] for s in sections}
    assert "A01 — Lieux d'exposition" in noms
    assert sum(s["total"] for s in sections) == 22
