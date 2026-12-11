from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHARACTERS = json.loads((ROOT / "studio/characters.json").read_text(encoding="utf-8"))
SCRIPT = json.loads((ROOT / "studio/scripts/episode-01.json").read_text(encoding="utf-8"))
OUT = ROOT / "output" / "visual"
OUT.mkdir(parents=True, exist_ok=True)

STYLE = (
    "Animation 3D familiale originale de qualité cinéma, personnages stylisés "
    "expressifs, animation corporelle fluide et naturelle, expressions faciales "
    "lisibles, éclairage cinématographique doux, couleurs riches et harmonieuses, "
    "matières détaillées, profondeur de champ subtile, mise en scène dynamique, "
    "format horizontal 16:9, rendu cible 1920x1080, aucun texte incrusté, aucun logo."
)
NEGATIVE = (
    "Ne jamais modifier l'identité des personnages : mêmes visages, âges apparents, "
    "coiffures, proportions, couleurs et vêtements de référence d'un plan à l'autre. "
    "Pas de photoréalisme, pas d'anime, pas de personnages supplémentaires, pas de "
    "membres déformés, pas de texte, pas de sous-titres, pas de violence, pas de "
    "changement de décor ou de météo injustifié."
)

def character_refs(speakers):
    refs = []
    for name in speakers:
        if name == "Narrateur":
            continue
        info = CHARACTERS.get(name)
        if info:
            refs.append({
                "name": name,
                "identity_lock": info["visual_lock"],
                "personality": info["traits"]
            })
    return refs

def main():
    shots = []
    shot_number = 0
    for scene in SCRIPT["scenes"]:
        speakers = list(dict.fromkeys(speaker for speaker, _ in scene["lines"]))
        refs = character_refs(speakers)
        for beat_index, beat in enumerate(scene["visual_beats"], start=1):
            shot_number += 1
            prompt = (
                f"{STYLE} Décor précis : {scene['location']} "
                f"Personnages visibles : {', '.join(speakers)}. "
                f"Action de ce plan : {beat} "
                "Conserver la position spatiale, les accessoires et la continuité "
                "avec le plan précédent. Jouer les gestes, regards et réactions "
                "de façon lisible, sans accélération artificielle. "
                "Respecter les fiches de référence des personnages."
            )
            shots.append({
                "shot_number": shot_number,
                "scene_name": scene["name"],
                "beat_in_scene": beat_index,
                "target_duration_seconds": 10,
                "location": scene["location"],
                "speakers_in_scene": speakers,
                "character_references": refs,
                "animation_direction": beat,
                "video_prompt_fr": prompt,
                "negative_prompt_fr": NEGATIVE
            })

    total_seconds = sum(shot["target_duration_seconds"] for shot in shots)
    package = {
        "series": "Les Aventuriers de l'École",
        "episode": SCRIPT["episode"],
        "title": SCRIPT["title"],
        "target_episode_duration_seconds": SCRIPT.get("target_duration_seconds", 300),
        "planned_visual_coverage_seconds": total_seconds,
        "format": "16:9",
        "target_resolution": "1920x1080",
        "rendering_status": "prompts_only_no_video_provider_connected",
        "global_style": STYLE,
        "global_negative_prompt": NEGATIVE,
        "character_bible": CHARACTERS,
        "shots": shots
    }

    json_path = OUT / "episode-01-visual-pack.json"
    json_path.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Dossier visuel — épisode 1",
        "",
        f"**{SCRIPT['title']}**",
        "",
        f"Couverture visuelle préparée : **{len(shots)} plans / {total_seconds // 60} min {total_seconds % 60:02d} s**.",
        "",
        "> Ce dossier contient des prompts de préparation. Il ne contient pas de vidéo rendue.",
        "",
        "## Verrouillage des personnages",
        ""
    ]
    for name, info in CHARACTERS.items():
        lines += [f"### {name}", info["visual_lock"], ""]
    lines += ["## Plans animés", ""]
    for shot in shots:
        lines += [
            f"### Plan {shot['shot_number']} — {shot['scene_name']} (partie {shot['beat_in_scene']})",
            f"Durée cible : {shot['target_duration_seconds']} secondes",
            "",
            f"**Action :** {shot['animation_direction']}",
            "",
            "**Prompt vidéo :**",
            shot["video_prompt_fr"],
            "",
            "**À éviter :**",
            shot["negative_prompt_fr"],
            ""
        ]
    (OUT / "episode-01-visual-pack.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Dossier visuel créé : {json_path}")
    print(f"{len(shots)} plans préparés pour {total_seconds} secondes de couverture visuelle.")
    print("Aucun moteur vidéo n'a été appelé.")

if __name__ == "__main__":
    main()
