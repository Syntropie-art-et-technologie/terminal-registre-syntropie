"""Moteur de qualité : doublons, cohérence des statuts, contacts.

Règles d'écran documentées comme garde-fous de consultation :
- les lignes au statut « déjà contacté » signalent un contact établi ;
- les lignes au statut « ne plus contacter » sortent de toute relance.
Le terminal reste en lecture seule : il signale, il modifie rien.
"""
from __future__ import annotations

from collections import Counter, defaultdict

from .registre import Entree, nature_contact, normaliser

STATUTS_CONNUS = {
    "vérifié", "à vérifier", "contacté", "déjà contacté", "ne plus contacter",
}


def detecter_doublons(entrees: list[Entree]) -> list[dict]:
    """Groupes de lignes partageant nom normalisé + ville normalisée."""
    groupes: dict[tuple[str, str], list[Entree]] = defaultdict(list)
    for e in entrees:
        cle = (normaliser(e.nom), normaliser(e.ville_pays))
        if cle[0]:
            groupes[cle].append(e)
    return [
        {
            "nom": membres[0].nom,
            "ville_pays": membres[0].ville_pays,
            "occurrences": len(membres),
            "lignes": [m.ligne for m in membres],
        }
        for cle, membres in sorted(groupes.items())
        if len(membres) > 1
    ]


def rapport_qualite(entrees: list[Entree]) -> dict:
    total = len(entrees)
    doublons = detecter_doublons(entrees)
    incoherents = [
        e.vers_dict() for e in entrees
        if not e.statut.strip() or normaliser(e.statut) not in STATUTS_CONNUS
    ]
    a_verifier = [e for e in entrees if normaliser(e.statut) == "à vérifier"]
    natures = Counter(nature_contact(e.contact) for e in entrees)
    verifies = sum(1 for e in entrees if normaliser(e.statut) == "vérifié")
    return {
        "total": total,
        "par_section": dict(Counter(e.section for e in entrees)),
        "par_statut": dict(Counter(e.statut for e in entrees)),
        "par_priorite": dict(Counter(e.priorite for e in entrees)),
        "doublons": doublons,
        "nombre_groupes_doublons": len(doublons),
        "lignes_en_doublon": sum(d["occurrences"] for d in doublons),
        "statuts_incoherents_ou_absents": incoherents,
        "nombre_statuts_incoherents_ou_absents": len(incoherents),
        "contacts_a_verifier": len(a_verifier),
        "contacts": {
            "email": natures.get("email", 0),
            "formulaire": natures.get("formulaire", 0),
            "absent": natures.get("absent", 0),
            "autre": natures.get("autre", 0),
        },
        "taux_contacts_verifies": round(verifies / total, 4) if total else 0.0,
        "ecrans": {
            "deja_contactes": sum(
                1 for e in entrees if normaliser(e.statut) == "déjà contacté"
            ),
            "ne_plus_contacter": sum(
                1 for e in entrees if normaliser(e.statut) == "ne plus contacter"
            ),
        },
    }
