from __future__ import annotations
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
SEASON = json.loads((ROOT / "studio/season1.json").read_text(encoding="utf-8"))
CAST = json.loads((ROOT / "studio/characters.json").read_text(encoding="utf-8"))
OUT = ROOT / CONFIG["production"]["output_dir"]

def choose_episode():
    prepared_file = OUT / "episodes_prepared.json"
    prepared = json.loads(prepared_file.read_text(encoding="utf-8")) if prepared_file.exists() else []
    remaining = [e for e in SEASON["episodes"] if e["number"] not in prepared]
    if not remaining:
        raise RuntimeError("La saison 1 est entièrement préparée. Ajouter une nouvelle saison.")
    return remaining[0], prepared

def make_episode(ep):
    names = list(CAST.keys())[:5]
    lead = names[(ep["number"] - 1) % len(names)]
    beats = [
        ("Ouverture", "Présenter l'école, les amis et une situation immédiatement drôle."),
        ("Déclencheur", ep["premise"]),
        ("Tentative", f"{lead} propose une solution qui semble brillante, mais crée un nouvel imprévu."),
        ("Complications", "Les amis essaient plusieurs approches. Chacun apporte une idée liée à sa personnalité."),
        ("Déclic", "Lina observe un détail que les autres avaient négligé."),
        ("Résolution", "Le groupe coopère et règle le problème sans humilier personne."),
        ("Chute", "Une dernière plaisanterie ouvre sur la prochaine aventure.")
    ]
    scenes = []
    for i, (label, action) in enumerate(beats, 1):
        scenes.append({
            "scene": i, "label": label, "duration_seconds": 40 if i in (2,4) else 36,
            "action": action,
            "visual_prompt": (
                "Animation 3D familiale cinématographique, école contemporaine lumineuse, "
                "expressions faciales lisibles, mouvements corporels naturels, caméra fluide. "
                f"Personnages présents: {', '.join(names)}. Action: {action}. "
                "Respecter strictement les fiches d'identité des personnages; aucun texte incrusté."
            ),
            "dialogue": [
                {"character": lead, "line": "J'ai une idée ! Enfin… je crois."},
                {"character": "Lina", "line": "Avant de foncer, on pourrait peut-être réfléchir deux secondes ?"},
                {"character": "Tom", "line": "Je réfléchis mieux quand j'ai quelque chose à manger."}
            ]
        })
    return {
        "series": CONFIG["series"]["title"], "season": 1,
        "episode": ep["number"], "title": ep["title"], "premise": ep["premise"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "format": "16:9", "target_resolution": "1920x1080",
        "cast_bible": CAST, "scenes": scenes,
        "production_note": "Préproduction uniquement : dialogues de maquette, storyboard à développer et animation non générée."
    }

def main():
    OUT.mkdir(exist_ok=True)
    ep, prepared = choose_episode()
    data = make_episode(ep)
    target = OUT / f'episode-{ep["number"]:02d}.json'
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "latest_episode.txt").write_text(target.name, encoding="utf-8")
    prepared.append(ep["number"])
    (OUT / "episodes_prepared.json").write_text(json.dumps(prepared, indent=2), encoding="utf-8")
    print(f"Storyboard de préproduction créé : {target}")
    print("Aucune vidéo animée ni publication YouTube n'est produite dans ce mode.")

if __name__ == "__main__":
    main()
