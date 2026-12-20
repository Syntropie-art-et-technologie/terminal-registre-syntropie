# Terminal Registre — Syntropie

*Un service de [Syntropie](https://syntropie.netlify.app), agence de production et d'ingénierie culturelle — Paris.*
*Contact : syntropie.art@gmail.com · GitHub : [Syntropie-art-et-technologie](https://github.com/Syntropie-art-et-technologie)*

---

## Le problème

Syntropie tient une banque de données relationnelle de **5 865 identités** (registre actualisé le 20 décembre 2026) : lieux, galeries, fondations, revues, collectifs, laboratoires, studios. Cette banque est le différentiel de l'entreprise : chaque relation cartographiée devient un contact, un dossier, une mission, un revenu. Sa valeur dépend de sa qualité — doublons qui fragmentent une relation, statuts absents qui masquent l'état d'un contact, adresses « formulaire » confondues avec des emails publics, écrans de consultation (déjà-contactés, ne-plus-contacter) à respecter avant toute relance. Consulter un registre de cette taille dans un tableur brut expose à chacune de ces erreurs.

## La promesse

**Un terminal de consultation et de qualité qui rend le registre lisible, cherchable et mesurable, en lecture seule.**

1. **Chargement au schéma réel** — le registre entre au format CSV à 9 colonnes : `nom, type, ville_pays, thematiques, intersection_syntropie, contact, priorite, statut, section`. Une colonne absente bloque le chargement avec un message explicite.
2. **Recherche** — texte libre sur le nom, la ville, les thématiques et les intersections ; filtres exacts par type, section, priorité et statut ; pagination.
3. **Moteur de qualité** — doublons détectés par nom normalisé + ville, statuts incohérents ou absents signalés, contacts au statut « à vérifier » comptés, adresses « formulaire » distinguées des emails publics.
4. **Rapport chiffré** — compteurs par section, par statut et par priorité, taux de contacts vérifiés, compteurs des écrans (déjà-contactés, ne-plus-contacter).
5. **Interface de consultation** — recherche, filtres et panneau qualité dans une page légère servie par la même application.

## Architecture — trois couches, trois compétences

Les rôles ci-dessous décrivent l'architecture prévue du projet ; l'intervention de chaque personne se fait dans le cadre de services contractés — le texte ne promet le travail de personne.

- **Application et services — couche attribuée à Rômulo Tone, full-stack senior** (extraction et synchronisation de données, API REST, React, déploiement Docker/Kubernetes) : l'API de recherche (texte libre, filtres type/section/priorité/statut, pagination) et l'interface web légère servie par la même application. Dans cette version, l'interface utilise HTML/CSS/JavaScript vanilla, équivalent léger de la couche React prévue, servi directement par le serveur Python.
- **Qualité et pipelines de données — couche attribuée à Brendon Lucas Pereira da Silva, data scientist senior** (qualité de données, dédoublonnage, évaluation) : le moteur de qualité — détection des doublons par nom normalisé + ville (minuscules, espaces réduits, accents conservés, règle réelle de la banque), lignes aux statuts incohérents ou absents, contacts au statut « à vérifier », adresses « formulaire » distinguées des emails publics ; le rapport de qualité chiffré (compteurs par section, par statut, taux de contacts vérifiés).
- **Conception et matière — couche attribuée à Jackson Cardoso Leite** (conception du système Syntropie, cartographie relationnelle, banque de données comme œuvre et comme actif) : le modèle de lecture du registre (sections, priorités, intersections) et les règles d'écran (déjà-contactés, ne-plus-contacter) documentés comme garde-fous de consultation.

## Lien avec le poste F-PROSP-2

Le terminal est le socle du poste **F-PROSP-2** de Syntropie : corpus vérifié, terminal de connaissances et d'opportunités. La prospection travaille depuis un corpus dont la qualité est mesurée en continu ; le terminal fournit la consultation quotidienne de ce corpus et le rapport qui prouve son état.

## Démonstration

Le dépôt contient un jeu d'essai **fictif** de 22 lignes au schéma réel (`data/registre_essai.csv`) : noms, adresses et structures inventés, avec un doublon volontaire, un statut absent, un statut inconnu et des contacts « formulaire ». Le registre réel reste hors du dépôt, dans les systèmes de Syntropie.

```bash
python3 app.py
# Terminal sur http://127.0.0.1:8765 — jeu d'essai par défaut
curl "http://127.0.0.1:8765/api/recherche?q=lumière&par_page=5"
curl "http://127.0.0.1:8765/api/qualite"
curl "http://127.0.0.1:8765/api/sections"
~/workspace/.venvs/dossier-express/bin/python -m pytest tests/   # 11 tests
```

Sur un poste avec pytest installé globalement : `python3 -m pytest tests/`.

### Endpoints

| Route | Rôle |
|---|---|
| `GET /` | Interface web de consultation (recherche + filtres + panneau qualité) |
| `GET /api/recherche?q=&type=&section=&priorite=&statut=&page=&par_page=` | Recherche paginée au format JSON |
| `GET /api/qualite` | Rapport de qualité complet au format JSON |
| `GET /api/sections` | Sections du registre avec leurs compteurs |

### Configuration

| Variable | Rôle | Défaut |
|---|---|---|
| `REGISTRE_CSV` | Chemin du CSV du registre à consulter | `data/registre_essai.csv` (jeu d'essai fictif) |
| `PORT` | Port d'écoute du serveur | `8765` |

## Choix technique

Python 3.12, bibliothèque standard uniquement (`http.server`, `csv`, `json`) pour l'API et le service de l'interface ; interface web en HTML/CSS/JavaScript vanilla servie par l'application ; tests avec pytest. Zéro dépendance à l'exécution : le terminal démarre sur un poste nu avec Python 3.12.

## Périmètre de cette version

Outil **interne** de consultation, **lecture seule** : ses opérations se limitent à la lecture du CSV, à la recherche et au calcul du rapport de qualité. Les règles d'écran (déjà-contactés, ne-plus-contacter) apparaissent comme compteurs et comme statuts filtrables, garde-fous de consultation pour les opérateurs de Syntropie. Le registre réel se branche par la variable d'environnement `REGISTRE_CSV`, sur le poste de l'opérateur, hors dépôt.

## Feuille de route

- Vue par section avec seuils de qualité et alertes de dérive entre deux chargements.
- Export du rapport de qualité en CSV et en page imprimable pour les points de pilotage.
- Index de recherche plein texte avec classement par priorité.
- Couche React et déploiement conteneurisé (Docker/Kubernetes) selon l'architecture prévue, dans le cadre des services contractés.
- Historique des rapports de qualité pour suivre la progression du taux de contacts vérifiés.

## Licence

MIT — voir `LICENSE`. Un projet du laboratoire public de Syntropie.
