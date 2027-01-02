# Vignes arrachées, Entre-deux-Mers

Site du projet de Matteo Lannelongue : que deviennent les vignes arrachées, et qu'en faire ?

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| `index.html` | La page en français |
| `en.html` | La page en anglais, fabriquée depuis `index.html` : ne pas la modifier à la main |
| `traduction/` | `traduire.py` et les textes anglais (`en.json`) |
| `data.js` | Les données des 8 501 parcelles (export du pipeline du 12 octobre 2026) |
| `pac2025.js` | La déclaration PAC 2025 de chaque parcelle (RPG 2025 de l’IGN, croisé par surface). À recalculer si `data.js` change : sinon la page l’ignore |
| `img/` | Les figures et les images de la page |
| `img/couverture.webp`, `img/couverture_1080.webp` | La page de garde : photo aérienne IGN 2024 autour de la parcelle 5398 à Capian, couleurs retouchées. Le contour de la parcelle est écrit dans `index.html` : ne pas recadrer l’image |
| `img/vignes_clair.webp`, `img/vignes_sombre.webp` | Les fonds des sections, en transparence : photos aériennes IGN 2024 à Mourens et à Targon, couleurs retouchées |
| `img/fond_large.webp`, `img/fond_carte.webp` | Le fond de la carte, même image. Leurs emprises sont écrites dans `index.html` : ne pas les recadrer |
| `img/cas_*.webp`, `img/vigne_*`, `img/arrachee_*` | Les parcelles 5265, 6619 et 5522 (gravure et photo IGN 2024, Sentinel-2 et spectre) |
| `img/en/` | Les figures et l’image de partage avec des textes en anglais |
| `img/partage.jpg` | L’image affichée quand on partage le lien du site (1200 × 630) |
| `videos/vignes_arrachees.mp4` | La vidéo explicative (5 min, 13 Mo) |
| `videos/vignes_arrachees.jpg` | L'image affichée avant la lecture |

Garde exactement cette arborescence : la page cherche la vidéo dans `videos/` à côté d'elle. Les noms sont sensibles à la casse.

En zoomant sur la carte, la page demande la photo aérienne 2024 au service public de l’IGN (`data.geopf.fr`) et la transforme en gravure dans le navigateur. Le bouton « Voir la vraie photo » affiche l’original. Si l’IGN ne répond pas, le fond vert reste affiché.

## Mettre à jour la version anglaise

Après chaque modification de `index.html`, lance la commande suivante à la racine du dépôt.

```bash
python3 traduction/traduire.py
```

Elle réécrit `en.html`. Si un texte français n’a pas encore sa traduction, elle s’arrête et le cite : ajoute-le dans `traduction/en.json`. La vidéo garde ses textes en français.

## Mettre le site en ligne avec GitHub Pages

1. Crée un dépôt public sur GitHub (par exemple `vignes-arrachees`).
2. Dans le dépôt : **Add file**, puis **Upload files**. Glisse le contenu du dossier (les fichiers `index.html`, `en.html`, `data.js`, `pac2025.js` et les dossiers `img` et `videos`), pas le dossier parent. Valide avec **Commit changes**.
3. Va dans **Settings**, puis **Pages** (section « Code, planning, and automation »).
4. Sous **Build and deployment**, choisis **Source : Deploy from a branch**, la branche `main` et le dossier `/(root)`, puis **Save**.
5. Après une à deux minutes, le site est en ligne à l'adresse `https://<ton-identifiant>.github.io/vignes-arrachees/`.

Par le navigateur, GitHub accepte des fichiers de 25 Mo au plus : la vidéo fait 13 Mo, elle passe.

## Partager et exporter

* Chaque fiche a son lien, par exemple `https://matteolng.github.io/vignes_arrachees/#parcelle-5160`. Le bouton « Copier le lien de la fiche » le copie.
* Le bouton « Télécharger le tableau (CSV) » de la carte exporte toutes les parcelles. Le séparateur est le point-virgule et les décimales ont une virgule. Dans QGIS, ajoute une couche de texte délimité, coche la virgule comme séparateur décimal, puis choisis `longitude` et `latitude` (WGS 84). Depuis la page anglaise, le séparateur est la virgule et les décimales ont un point.
* Si l’adresse du site change, corrige les balises `og:url` et `og:image` en haut de `index.html` et dans `traduction/en.json`, sinon l’aperçu de partage disparaît.

## Si la vidéo ne s'affiche pas

* Vérifie que `videos/vignes_arrachees.mp4` est bien dans le dépôt, à ce chemin exact.
* Ouvre `https://<ton-identifiant>.github.io/vignes-arrachees/videos/vignes_arrachees.mp4` : si le fichier ne se lit pas, il manque ou il est mal nommé.
* Le reste du site fonctionne sans la vidéo, qui affiche alors un message à sa place.
