# Pipeline de production

Le générateur actuel prépare une bible, un scénario de base et un storyboard JSON. Il ne prétend pas produire une animation 3D complète.

## Étapes à intégrer
1. Scénario enrichi et contrôle anti-répétition.
2. Génération de plans vidéo animés via un fournisseur disposant d'une API autorisée.
3. Synthèse vocale française et mixage.
4. Montage 16:9 en 1080p avec FFmpeg.
5. Vérification humaine du rendu, des droits et de la sécurité des contenus.
6. Envoi YouTube via OAuth et YouTube Data API.

## Secrets GitHub à prévoir
- VIDEO_PROVIDER_API_KEY : clé d'un fournisseur vidéo dont l'API permet réellement la génération de clips.
- YOUTUBE_CLIENT_ID et YOUTUBE_CLIENT_SECRET : identifiants OAuth.
- YOUTUBE_REFRESH_TOKEN : jeton obtenu après autorisation initiale du propriétaire de la chaîne.

Ne jamais placer de secrets dans config.json ou dans le dépôt.

## Activation prudente
Le workflow tourne en mode préparation seulement. La publication est désactivée par défaut. Il faut valider la génération vidéo, le montage, la licence commerciale et l'autorisation YouTube avant d'activer l'upload.
