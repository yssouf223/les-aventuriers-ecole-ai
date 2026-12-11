# Les Aventuriers de l'École — Studio IA

Studio de production automatisée d'une série familiale originale en animation 3D.

## Objectif
- Un épisode original d'environ 5 minutes chaque samedi.
- Format 16:9, cible 1080p.
- Dialogues et voix en français.
- Humour familial accessible aux enfants et aux adultes.
- Personnages récurrents avec continuité visuelle et narrative.
- Préparation des titres, descriptions, miniatures et publication YouTube.

## Univers
L'histoire se déroule à l'École Horizon, dans la ville fictive de Belleville.

## Personnages principaux
Noé, Lina, Sami, Zoé et Tom forment le groupe d'amis au cœur des aventures. Les adultes récurrents sont M. Martin, Mme Rose, Papi Jo et la mère de Noé.

## Planning
Publication visée : chaque samedi à 18 h (heure de Bamako). L'activation de la publication automatique nécessitera la configuration des services et l'autorisation initiale du compte YouTube.

## État du projet
Initialisation du dépôt. Les fournisseurs de génération vidéo, voix et publication seront intégrés après vérification de leurs API, quotas et conditions d'accès.


## Studio 3D — prototype sans crédits vidéo

Un premier générateur de scène Blender réutilisable est disponible dans `studio/blender_starter.py`. Il crée une cour d'école, cinq personnages provisoires, une caméra, l'éclairage et une courte animation de démonstration.

Pour lancer le rendu cloud gratuit de cette maquette, ouvrir [Blender 3D Starter Preview](https://github.com/yssouf223/les-aventuriers-ecole-ai/actions/workflows/blender-preview.yml), puis **Run workflow**. Le fichier Blender modifiable, une image et une courte vidéo MP4 seront fournis comme artefact si le workflow réussit.

Consulter `studio/README_BLENDER.md` pour les détails et les limites. Cette maquette valide la chaîne de rendu ; elle ne constitue pas encore l'épisode complet ni les modèles finaux des personnages.
