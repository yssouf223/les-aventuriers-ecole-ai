from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHARACTERS = json.loads((ROOT / "studio/characters.json").read_text(encoding="utf-8"))
SCRIPT = json.loads((ROOT / "studio/scripts/episode-01.json").read_text(encoding="utf-8"))
OUT = ROOT / "output" / "visual"
OUT.mkdir(parents=True, exist_ok=True)

STYLE = (
    "Animation 3D familiale de qualité cinéma, personnages stylisés originaux, "
    "expressions faciales lisibles, éclairage doux cinématographique, couleurs "
    "riches et harmonieuses, matières détaillées, profondeur de champ subtile, "
    "mouvements naturels, mise en scène dynamique, format horizontal 16:9, "
    "aucun texte incrusté, aucun logo, aucune marque."
)

NEGATIVE = (
    "Ne pas modifier les visages, âges apparents, coiffures, proportions, "
    "couleurs identitaires ou vêtements de référence. Pas de photoréalisme, "
    "pas de style anime, pas de personnages supplémentaires, pas de membres "
    "déformés, pas de texte, pas de sous-titres, pas de changement de décor "
    "injustifié, pas de violence."
)

LOCATIONS = {
    "Arrivée à Horizon": "Entrée principale de l'École Horizon à Belleville, matin ensoleillé, portail moderne, cour accueillante.",
    "Le plan secret": "Coin de la cour près d'un banc, petit chariot, matériel de bricolage scolaire inoffensif et confettis.",
    "Le déclenchement": "Même cour et même chariot, cadrage rapproché sur le dispositif de confettis et les enfants réunis.",
    "La pagaille": "Cour de l'École Horizon, confettis qui s'envolent, chariot qui roule lentement, agitation comique sans danger.",
    "L'observation de Lina": "Près du banc de la cour, câble visible coincé sous une roue du chariot, les enfants observent le mécanisme.",
    "Réparer ensemble": "Même emplacement, les enfants coopèrent calmement pour arrêter et sécuriser le petit dispositif.",
    "La chute": "Cour de l'École Horizon après l'incident, M. Martin face au groupe, confettis au sol, ambiance chaleureuse."
}

CAMERA = [
    "Plan d'établissement en travelling avant lent, puis plan moyen sur les personnages.",
    "Plan moyen en léger travelling latéral, gros plan bref sur le gadget de Sami.",
    "Alternance de gros plans sur le bouton et les réactions, puis plan large au déclenchement.",
    "Plan large dynamique avec travelling latéral suivant le chariot, réactions comiques des enfants.",
    "Gros plan sur Lina qui remarque le câble, puis insert net sur la roue et le câble.",
    "Plan moyen circulaire autour du groupe qui coopère, gestes coordonnés et expressions rassurées.",
    "Plan moyen sur M. Martin, champ-contrechamp avec Noé et Lina, conclusion sur le groupe souriant."
]

ACTION = [
    "Noé entre dans la cour avec assurance et un sourire fier; Lina le regarde avec amusement.",
    "Sami présente son petit dispositif; Zoé se penche pour examiner l'invention; Tom regarde les confettis avec gourmandise.",
    "Noé fait un geste théâtral; Sami tend la main vers le bouton; les amis réagissent juste avant le déclenchement.",
    "Des confettis tourbillonnent; le chariot roule doucement; Zoé se met en mouvement tandis que Tom protège le goûter.",
    "Lina lève la main pour attirer l'attention et montre le câble; les autres se penchent pour regarder.",
    "Zoé stabilise le chariot, Sami débranche le mécanisme et Noé aide; Tom vérifie son goûter avec soulagement.",
    "M. Martin parle avec un sourire contenu; Noé répond fièrement; Lina ajoute une remarque malicieuse."
]

def main():
    scene_pack = []
    for idx, scene in enumerate(SCRIPT["scenes"]):
        speakers = list(dict.fromkeys(speaker for speaker, _ in scene["lines"]))
        cast = []
        for speaker in speakers:
            if speaker == "Narrateur":
                continue
            info = CHARACTERS.get(speaker)
            if info:
                cast.append({
                    "name": speaker,
                    "identity_lock": info["visual_lock"],
                    "personality": info["traits"]
                })

        prompt = (
            f"{STYLE} Décor : {LOCATIONS.get(scene['name'], 'Décor scolaire cohérent')}"
            f" Personnages présents : {', '.join(speakers)}. "
            f"Action animée : {ACTION[idx] if idx < len(ACTION) else 'Jeu naturel des personnages.'} "
            f"Caméra : {CAMERA[idx] if idx < len(CAMERA) else 'Plan moyen stable.'} "
            "Respecter strictement les références de personnages fournies."
        )
        scene_pack.append({
            "scene_number": idx + 1,
            "scene_name": scene["name"],
            "target_duration_seconds": 8,
            "location": LOCATIONS.get(scene["name"], ""),
            "speakers": speakers,
            "character_references": cast,
            "camera_direction": CAMERA[idx] if idx < len(CAMERA) else "",
            "animation_action": ACTION[idx] if idx < len(ACTION) else "",
            "video_prompt_fr": prompt,
            "negative_prompt_fr": NEGATIVE
        })

    package = {
        "series": "Les Aventuriers de l'École",
        "episode": SCRIPT["episode"],
        "title": SCRIPT["title"],
        "format": "16:9",
        "target_resolution": "1920x1080",
        "rendering_status": "prompts_only_no_video_provider_connected",
        "global_style": STYLE,
        "global_negative_prompt": NEGATIVE,
        "character_bible": CHARACTERS,
        "scenes": scene_pack
    }

    json_path = OUT / "episode-01-visual-pack.json"
    json_path.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Dossier visuel — épisode 1",
        "",
        f"**{SCRIPT['title']}**",
        "",
        "> Ce dossier contient des références et prompts de préparation. Il ne contient pas de vidéo rendue.",
        "",
        "## Verrouillage des personnages",
        ""
    ]
    for name, info in CHARACTERS.items():
        lines += [f"### {name}", info["visual_lock"], ""]
    lines += ["## Plans animés", ""]
    for item in scene_pack:
        lines += [
            f"### Plan {item['scene_number']} — {item['scene_name']}",
            f"Durée cible : {item['target_duration_seconds']} secondes",
            "",
            f"**Action :** {item['animation_action']}",
            "",
            f"**Caméra :** {item['camera_direction']}",
            "",
            "**Prompt vidéo :**",
            item["video_prompt_fr"],
            "",
            "**À éviter :**",
            item["negative_prompt_fr"],
            ""
        ]
    (OUT / "episode-01-visual-pack.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Dossier visuel créé : {json_path}")
    print(f"{len(scene_pack)} plans préparés. Aucun moteur vidéo n'a été appelé.")

if __name__ == "__main__":
    main()
