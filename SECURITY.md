# Politique de sécurité — terminal-registre-syntropie

## Signaler une vulnérabilité

Écrire à syntropie.art@gmail.com avec l'objet « Sécurité — terminal-registre-syntropie ».
Ne pas ouvrir d'issue publique pour une faille non corrigée.
Réponse visée sous 5 jours ouvrés.

## Périmètre

Le terminal fonctionne en lecture seule sur un fichier CSV local désigné
par la variable d'environnement `REGISTRE_CSV`. Le registre réel de
Syntropie reste hors du dépôt et hors de tout service public : le dépôt
contient uniquement un jeu d'essai fictif (`data/registre_essai.csv`).
Aucun secret ne doit être commité : les secrets vivent dans les
variables d'environnement. Le serveur écoute par défaut sur
`127.0.0.1` (poste de l'opérateur).
