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

# Une voix fixe par personnage : le choix est conservé pendant tout l'épisode.
# Les identifiants sont des voix françaises répertoriées par Microsoft.
VOICE_PROFILES = {
    "Narrateur": ["fr-FR-LucienMultilingualNeural", "fr-FR-YvesNeural"],
    "Noé": ["fr-FR-JeromeNeural", "fr-FR-YvesNeural", "fr-FR-HenriNeural"],
    "Lina": ["fr-FR-EloiseNeural", "fr-FR-CoralieNeural", "fr-FR-DeniseNeural"],
    "Sami": ["fr-FR-ClaudeNeural", "fr-FR-JeromeNeural", "fr-FR-HenriNeural"],
    "Zoé": ["fr-FR-CoralieNeural", "fr-FR-EloiseNeural", "fr-FR-DeniseNeural"],
    "Tom": ["fr-FR-MauriceNeural", "fr-FR-YvesNeural", "fr-FR-HenriNeural"],
    "M. Martin": ["fr-FR-HenriNeural", "fr-FR-ClaudeNeural"],
    "Mme Rose": ["fr-FR-DeniseNeural", "fr-FR-JacquelineNeural"],
    "Papi Jo": ["fr-FR-RemyMultilingualNeural", "fr-FR-MauriceNeural"],
    "Mère de Noé": ["fr-FR-JacquelineNeural", "fr-FR-DeniseNeural"],
}

RETRIES_PER_VOICE = 3
RETRY_DELAY_SECONDS = 2


def safe_name(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", value).strip("-").lower()


async def save_with_retry(text: str, voice: str, target: Path) -> None:
    last_error = None
    for attempt in range(1, RETRIES_PER_VOICE + 1):
        try:
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(str(target))
            if target.exists() and target.stat().st_size > 1000:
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
                    f"Nouvelle tentative dans {wait}s."
                )
                await asyncio.sleep(wait)
    raise RuntimeError(f"Voix {voice} indisponible après plusieurs essais : {last_error}")


async def synthesize():
    concat_file = OUT / "concat.txt"
    entries = []
    selected_voices: dict[str, str] = {}
    index = 0

    for scene in SCRIPT["scenes"]:
        for speaker, line in scene["lines"]:
            index += 1
            target = OUT / f"{index:03d}-{safe_name(speaker)}.mp3"
            candidates = VOICE_PROFILES.get(
                speaker, ["fr-FR-HenriNeural", "fr-FR-RemyMultilingualNeural"]
            )

            # Si la voix principale échoue, on choisit une voix de secours une fois
            # et on la garde pour toutes les répliques suivantes du même personnage.
            if speaker in selected_voices:
                voice = selected_voices[speaker]
                await save_with_retry(line, voice, target)
            else:
                last_error = None
                for voice in candidates:
                    try:
                        await save_with_retry(line, voice, target)
                        selected_voices[speaker] = voice
                        print(f"Voix retenue pour {speaker} : {voice}")
                        break
                    except Exception as exc:
                        last_error = exc
                        target.unlink(missing_ok=True)
                        print(f"Voix de secours pour {speaker} après échec de {voice}: {exc}")
                else:
                    raise RuntimeError(
                        f"Aucune voix disponible pour {speaker}. Dernière erreur : {last_error}"
                    )

            entries.append(target)

    concat_file.write_text(
        "".join(f"file '{p.name}'\\n" for p in entries), encoding="utf-8"
    )
    result = subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
            "-c:a", "libmp3lame", "-q:a", "3", str(OUT / "episode-01-voix.mp3"),
        ],
        cwd=OUT,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError("Échec FFmpeg : " + result.stderr[-2000:])

    print("Voix de l'épisode générées :", OUT / "episode-01-voix.mp3")
    print("Répartition des voix :", json.dumps(selected_voices, ensure_ascii=False, indent=2))
    print("Aperçu vocal uniquement : aucune animation vidéo n'est incluse.")


if __name__ == "__main__":
    asyncio.run(synthesize())
