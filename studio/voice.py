from __future__ import annotations
import asyncio, json, re, subprocess
from pathlib import Path
import edge_tts

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = json.loads((ROOT / "studio/scripts/episode-01.json").read_text(encoding="utf-8"))
OUT = ROOT / "output" / "voice"
OUT.mkdir(parents=True, exist_ok=True)

VOICES = {
    "Narrateur": "fr-FR-HenriNeural",
    "Noé": "fr-FR-EloiNeural",
    "Lina": "fr-FR-DeniseNeural",
    "Sami": "fr-FR-HenriNeural",
    "Zoé": "fr-FR-EloiNeural",
    "Tom": "fr-FR-HenriNeural",
    "M. Martin": "fr-FR-RemyMultilingualNeural"
}

def safe_name(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", value).strip("-").lower()

async def synthesize():
    concat_file = OUT / "concat.txt"
    entries = []
    index = 0
    for scene_no, scene in enumerate(SCRIPT["scenes"], 1):
        for speaker, line in scene["lines"]:
            index += 1
            target = OUT / f"{index:03d}-{safe_name(speaker)}.mp3"
            voice = VOICES.get(speaker, "fr-FR-HenriNeural")
            communicate = edge_tts.Communicate(line, voice)
            await communicate.save(str(target))
            entries.append(target)
    concat_file.write_text(
        "".join(f"file '{p.name}'\n" for p in entries), encoding="utf-8"
    )
    result = subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
         "-c:a", "libmp3lame", "-q:a", "3", str(OUT / "episode-01-voix.mp3")],
        cwd=OUT, check=False, capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError("Échec FFmpeg : " + result.stderr[-1500:])
    print(f"Voix générées : {OUT / 'episode-01-voix.mp3'}")
    print("Aperçu vocal uniquement : aucune animation vidéo n'est incluse.")

if __name__ == "__main__":
    asyncio.run(synthesize())
