from __future__ import annotations

import asyncio
import json
import re
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = json.loads(
    (ROOT / "studio/scripts/episode-01.json").read_text(encoding="utf-8")
)
OUT = ROOT / "output" / "voice"
OUT.mkdir(parents=True, exist_ok=True)

# Identité vocale stable : une voix retenue est conservée pour toutes
# les répliques suivantes du personnage.
# Les profils de secours privilégient des voix françaises standard connues.
VOICE_PROFILES = {
    "Narrateur": ["fr-FR-HenriNeural", "fr-FR-YvesNeural"],
    "Noé": ["fr-FR-HenriNeural", "fr-FR-YvesNeural"],
    "Lina": ["fr-FR-EloiseNeural", "fr-FR-DeniseNeural"],
    "Sami": ["fr-FR-AlainNeural", "fr-FR-HenriNeural"],
    "Zoé": ["fr-FR-EloiseNeural", "fr-FR-DeniseNeural"],
    "Tom": ["fr-FR-YvesNeural", "fr-FR-HenriNeural"],
    "M. Martin": ["fr-FR-ClaudeNeural", "fr-FR-HenriNeural"],
    "Mme Rose": ["fr-FR-DeniseNeural", "fr-FR-EloiseNeural"],
    "Papi Jo": ["fr-FR-YvesNeural", "fr-FR-HenriNeural"],
    "Mère de Noé": ["fr-FR-DeniseNeural", "fr-FR-EloiseNeural"],
}

RETRIES_PER_VOICE = 3
RETRY_DELAY_SECONDS = 3
PAUSE_BETWEEN_LINES = 1.2


def safe_name(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", value).strip("-").lower()


def ffconcat_quote(path: Path) -> str:
    # Le format concat de FFmpeg utilise des apostrophes simples.
    # Échapper les apostrophes éventuelles et écrire des chemins absolus.
    value = str(path.resolve()).replace("'", "'\\''")
    return f"file '{value}'"


async def save_with_retry(text: str, voice: str, target: Path) -> None:
    last_error = None
    for attempt in range(1, RETRIES_PER_VOICE + 1):
        try:
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(str(target))
            if target.exists() and target.stat().st_size > 1000:
                await asyncio.sleep(PAUSE_BETWEEN_LINES)
                return
            raise RuntimeError(f"Fichier audio vide ou incomplet pour {voice}")
        except Exception as exc:
            last_error = exc
            target.unlink(missing_ok=True)
            if attempt < RETRIES_PER_VOICE:
                wait = RETRY_DELAY_SECONDS * attempt
                print(
                    f"Échec temporaire avec {voice} "
                    f"(essai {attempt}/{RETRIES_PER_VOICE}) : {exc}. "
                    f"Nouvelle tentative dans {wait}s.",
                    flush=True,
                )
                await asyncio.sleep(wait)
    raise RuntimeError(
        f"Voix {voice} indisponible après plusieurs essais : {last_error}"
    )


async def synthesize():
    concat_file = OUT / "concat.txt"
    entries: list[Path] = []
    selected_voices: dict[str, str] = {}
    index = 0

    for scene in SCRIPT["scenes"]:
        for speaker, line in scene["lines"]:
            index += 1
            target = OUT / f"{index:03d}-{safe_name(speaker)}.mp3"
            candidates = VOICE_PROFILES.get(
                speaker, ["fr-FR-HenriNeural", "fr-FR-YvesNeural"]
            )

            if speaker in selected_voices:
                voice = selected_voices[speaker]
                await save_with_retry(line, voice, target)
            else:
                last_error = None
                for voice in candidates:
                    try:
                        await save_with_retry(line, voice, target)
                        selected_voices[speaker] = voice
                        print(f"Voix retenue pour {speaker} : {voice}", flush=True)
                        break
                    except Exception as exc:
                        last_error = exc
                        target.unlink(missing_ok=True)
                        print(
                            f"Voix de secours pour {speaker} après échec de "
                            f"{voice}: {exc}",
                            flush=True,
                        )
                else:
                    raise RuntimeError(
                        f"Aucune voix disponible pour {speaker}. "
                        f"Dernière erreur : {last_error}"
                    )

            entries.append(target)

    # Important : un vrai saut de ligne après chaque entrée.
    # L'ancien code écrivait les deux caractères \\ et n, ce qui
    # collait les chemins les uns aux autres dans le manifeste.
    manifest = "\n".join(ffconcat_quote(path) for path in entries) + "\n"
    concat_file.write_text(manifest, encoding="utf-8")

    output_audio = OUT / "episode-01-voix.mp3"
    result = subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0",
            "-i", str(concat_file), "-c:a", "libmp3lame",
            "-q:a", "3", str(output_audio),
        ],
        cwd=OUT,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError("Échec FFmpeg : " + result.stderr[-3000:])

    if not output_audio.exists() or output_audio.stat().st_size < 1000:
        raise RuntimeError("FFmpeg n'a pas produit un fichier audio valide.")

    print("Voix de l'épisode générées :", output_audio, flush=True)
    print(
        "Répartition des voix :",
        json.dumps(selected_voices, ensure_ascii=False, indent=2),
        flush=True,
    )
    print(
        "Aperçu vocal uniquement : aucune animation vidéo n'est incluse.",
        flush=True,
    )


if __name__ == "__main__":
    asyncio.run(synthesize())
