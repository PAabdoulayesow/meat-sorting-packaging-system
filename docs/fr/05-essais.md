# 05 — Essais (FAT virtuels)

`python -m pytest -v` → 24 essais système + 22 essais de la cellule d'emballage (`cells/packaging_line`).

| Domaine | Essais |
|---|---|
| Vision classement | Classes de persillé A/AA/AAA/Prime, surface à ±3 %, image vide refusée |
| Vision étiquette | Codes 0–4 (OK, pas d'étiquette, inclinaison, position, code-barres) |
| Tri | Bonne voie, non-lecture et produit inconnu en voie de fin, confirmation absente → MISSORT |
| Basculeur hydraulique | Cycle complet, pas de départ sans protecteur/bac/pression, protecteur ouvert en levée → arrêt et maintien, perte de serrage → arrêt |
| Mélange / GS1 | Carré de Pearson, clés SSCC et GTIN |
| Traçabilité | Toute boîte expédiée est sur une palette et traçable, rejets métal jamais expédiés, traçabilité aval trouve les clients |
