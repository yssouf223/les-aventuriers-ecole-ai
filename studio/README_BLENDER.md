# Studio 3D — démarrage

## Aperçu Blender sans crédits vidéo

Le fichier `studio/blender_starter.py` construit une première scène 3D réutilisable :
- décor de cour et façade de l'École Horizon ;
- cinq personnages provisoires avec palette et proportions cohérentes ;
- caméra et éclairage ;
- courte animation de placement du groupe et salut de Noé ;
- fichier Blender modifiable et image de contrôle.

**Important :** c'est un prototype de mise en scène, pas encore le modèle final des personnages, un rig professionnel, ni l'épisode complet. Les personnages sont construits avec des formes simples pour valider la chaîne technique avant de créer des modèles détaillés et des animations de dialogue.

## Lancer le rendu gratuit dans GitHub

1. Ouvrir l'onglet **Actions** du dépôt.
2. Choisir **Blender 3D Starter Preview**.
3. Appuyer sur **Run workflow**, puis confirmer.
4. À la fin, ouvrir le résultat et télécharger l'artefact **aventuriers-studio-3d-preview**.

Le rendu cloud utilise Blender et FFmpeg, sans crédits d'une plateforme vidéo IA. Les limites d'utilisation gratuites de GitHub Actions s'appliquent.

## Rendu sur le Fujitsu

Installer Blender depuis https://www.blender.org/download/ puis, dans un terminal ouvert à la racine du dépôt :

```bash
blender -b --python studio/blender_starter.py
blender -b output/blender/aventuriers_starter.blend -a
```

Les images sont créées dans `output/blender/`. Pour assembler la séquence en MP4, FFmpeg doit être installé :

```bash
ffmpeg -framerate 24 -i output/blender/frame_%04d.png -c:v libx264 -pix_fmt yuv420p output/blender/preview.mp4
```

Le rendu local peut être lent sur un ordinateur sans carte graphique dédiée. Commencer avec une résolution réduite et ne pas lancer plusieurs rendus simultanément.

## Prochaine étape

Après validation du premier aperçu, remplacer progressivement les personnages provisoires par des modèles 3D détaillés, créer des rigs réutilisables (visage, bouche, bras, jambes), puis relier chaque réplique du scénario à l'animation et à la voix. La génération des épisodes complets et leur publication YouTube ne sont pas encore automatisées.
