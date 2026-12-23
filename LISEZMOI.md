# yoann-audoin.com — mode d'emploi

Tout se fait depuis github.com, dans le navigateur. Chaque modification met le site à jour tout seul en 1 à 2 minutes.

## Ajouter une photo
1. Ouvre le dossier `photos/comedien` (ou `photos/tournage`).
2. **Add file → Upload files**, glisse ta photo, puis **Commit changes**.
3. Pour qu'elle soit rangée à la bonne date, commence son nom par l'année et le mois : `2026-03_mocap-01.jpg`.
   Sans date, elle s'affiche en premier.

La taille n'a pas d'importance : le site crée lui-même une version légère et une vignette.

## Ajouter un projet Modèle
Crée un dossier `photos/modele/2026-05_nom-du-projet/` et mets-y les photos.
- `_titre.txt` : le titre affiché (ex. `So' 2`).
- `_texte.txt` : une phrase sous le titre (facultatif).
- Avant/après : deux fichiers `1-avant.jpg` et `1-apres.jpg` deviennent un curseur.

## Ajouter une vidéo
Ouvre `data/videos.json`, clique sur le crayon, copie une ligne et change-la :
```
{"id": "ID_YOUTUBE", "titre": "Titre", "categorie": "Courts-métrages", "annee": "2026"},
```
- `id` : ce qui suit `v=` dans le lien YouTube.
- `categorie` : `Bandes démo`, `Courts-métrages`, `Pubs & clips`, `Mes réalisations`, ou une nouvelle (elle apparaît toute seule dans les filtres).
- Le bouton ▶ SHOWREEL se règle à part, dans `assets/js/site.js`, ligne `showreel` (identifiant YouTube).
- La vidéo de fond du haut de page, ce sont les fichiers `assets/video/showreel-1920.mp4` (ordi) et `showreel-960.mp4` (téléphone).
- Attention aux virgules : chaque ligne finit par une virgule, sauf la dernière.

## Ajouter ou changer le CV et la sedcard
Dépose le PDF dans un dossier `docs/`, puis mets son chemin dans `assets/js/site.js`, bloc `SITE`, lignes `cv` et `sedcard`
(ex. `cv: "docs/CV-Yoann-Audoin-2026.pdf",`). Tant qu'une ligne est vide (`""`), le bouton correspondant n'apparaît pas.

## Liens (IMDb, Instagram, mail, showreel)
En haut de `assets/js/site.js`, bloc `SITE`.
