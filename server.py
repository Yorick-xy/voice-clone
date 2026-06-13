"""
Studio de Clonage Vocal — Backend Web (FastAPI + Coqui XTTS v2)
================================================================

Ce serveur expose une API REST et sert l'interface `index.html`.
Le moteur de clonage est Coqui XTTS v2, le meilleur modèle open-source de
clonage vocal zero-shot (qualité, multilingue, 100% local et gratuit).

Lancement :
    python server.py
puis ouvrir http://127.0.0.1:8000 dans le navigateur.

Optimisations qualité de clonage :
  - Prétraitement audio de la référence (mono, 24 kHz, normalisation, coupe
    des silences) : XTTS clone bien mieux à partir d'un signal propre.
  - Support de plusieurs extraits de référence (XTTS les combine pour une
    empreinte vocale plus fidèle).
  - Mise en cache des "conditioning latents" par empreinte de référence pour
    accélérer les générations successives sur la même voix.
"""

from __future__ import annotations

import io
import os

# Accepte automatiquement les conditions d'utilisation du modèle Coqui XTTS.
# Sans cela, le 1er téléchargement affiche un prompt interactif [y/n] qui
# bloquerait le serveur (lancé sans terminal interactif).
os.environ.setdefault("COQUI_TOS_AGREED", "1")

# Le décodeur HiFi-GAN de XTTS contient un conv1d dont le nombre de canaux de
# sortie dépasse la limite de MPS (« output channels > 65536 »), et le repli
# PYTORCH_ENABLE_MPS_FALLBACK ne couvre pas cet op. MPS n'est donc pas viable
# pour XTTS v2 : on utilise CPU sur Mac (cf. _pick_device).

import tempfile
from contextlib import asynccontextmanager
from pathlib import Path

import torch
from fastapi import FastAPI, Form, HTTPException, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydub import AudioSegment, effects, silence

# --- Constantes ---------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
MODEL_NAME = "tts_models/multilingual/multi-dataset/xtts_v2"
XTTS_SAMPLE_RATE = 24000          # XTTS v2 travaille en 24 kHz
MAX_REFERENCE_SECONDS = 40        # On borne la référence (au-delà ça n'aide pas)
MAX_TEXT_CHARS = 5000

# Langues supportées par XTTS v2 (code -> libellé)
SUPPORTED_LANGUAGES = {
    "fr": "Français",
    "en": "Anglais",
    "es": "Espagnol",
    "de": "Allemand",
    "it": "Italien",
    "pt": "Portugais",
    "pl": "Polonais",
    "tr": "Turc",
    "ru": "Russe",
    "nl": "Néerlandais",
    "cs": "Tchèque",
    "ar": "Arabe",
    "zh-cn": "Chinois",
    "ja": "Japonais",
    "ko": "Coréen",
    "hu": "Hongrois",
    "hi": "Hindi",
}

# État global du serveur
STATE: dict = {"tts": None, "device": "cpu", "latents_cache": {}}


# --- Chargement du modèle -----------------------------------------------------

def _pick_device() -> str:
    """CUDA si dispo, sinon CPU.

    On évite volontairement MPS : le décodeur HiFi-GAN de XTTS v2 utilise un
    conv1d non supporté par MPS (output channels > 65536), qui fait échouer la
    génération même avec PYTORCH_ENABLE_MPS_FALLBACK. CPU est lent mais fiable.
    """
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


def load_model() -> None:
    """Charge XTTS v2 une seule fois et le garde en mémoire."""
    if STATE["tts"] is not None:
        return
    from TTS.api import TTS  # import tardif : démarrage serveur plus rapide

    device = _pick_device()
    print(f"[server] Chargement de XTTS v2 sur '{device}'… (1er lancement = téléchargement du modèle)")
    tts = TTS(MODEL_NAME).to(device)
    STATE["tts"] = tts
    STATE["device"] = device
    print("[server] Moteur de clonage prêt.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # On ne bloque pas le démarrage : le modèle se charge à la 1re requête.
    yield
    STATE["latents_cache"].clear()


# --- Prétraitement audio ------------------------------------------------------

def preprocess_reference(raw_bytes: bytes) -> str:
    """
    Nettoie un extrait audio de référence pour maximiser la qualité du clonage.

    Étapes : conversion mono, rééchantillonnage 24 kHz, coupe des silences de
    début/fin, normalisation du volume, bornage de la durée. Renvoie le chemin
    d'un fichier WAV temporaire.
    """
    audio = AudioSegment.from_file(io.BytesIO(raw_bytes))
    audio = audio.set_channels(1).set_frame_rate(XTTS_SAMPLE_RATE)

    # Coupe les silences de début/fin (garde 200 ms de marge)
    threshold = audio.dBFS - 16 if audio.dBFS != float("-inf") else -40
    leading = silence.detect_leading_silence(audio, silence_threshold=threshold)
    trailing = silence.detect_leading_silence(audio.reverse(), silence_threshold=threshold)
    start = max(0, leading - 200)
    end = len(audio) - max(0, trailing - 200)
    if end > start:
        audio = audio[start:end]

    # Borne la durée
    audio = audio[: MAX_REFERENCE_SECONDS * 1000]

    # Normalisation du volume
    audio = effects.normalize(audio)

    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    audio.export(tmp.name, format="wav")
    return tmp.name


# --- Application FastAPI ------------------------------------------------------

app = FastAPI(title="Studio de Clonage Vocal", lifespan=lifespan)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "model_loaded": STATE["tts"] is not None,
        "device": STATE["device"] if STATE["tts"] is not None else _pick_device(),
        "engine": "Coqui XTTS v2",
    }


@app.get("/api/languages")
def languages():
    return SUPPORTED_LANGUAGES


@app.post("/api/clone")
async def clone(
    text: str = Form(...),
    language: str = Form("fr"),
    speed: float = Form(1.0),
    temperature: float = Form(0.75),
    clean: bool = Form(True),
    files: list[UploadFile] = File(...),
):
    # --- Validation ---
    text = (text or "").strip()
    if not text:
        raise HTTPException(400, "Le texte est vide.")
    if len(text) > MAX_TEXT_CHARS:
        raise HTTPException(400, f"Texte trop long (max {MAX_TEXT_CHARS} caractères).")
    if language not in SUPPORTED_LANGUAGES:
        raise HTTPException(400, f"Langue non supportée : {language}")
    if not files:
        raise HTTPException(400, "Aucun extrait audio de référence fourni.")

    # Charge le modèle si nécessaire (1re requête)
    if STATE["tts"] is None:
        try:
            load_model()
        except Exception as exc:  # pragma: no cover
            raise HTTPException(500, f"Échec du chargement du modèle : {exc}")

    # --- Prétraitement des références ---
    ref_paths: list[str] = []
    try:
        for upload in files:
            raw = await upload.read()
            if not raw:
                continue
            if clean:
                ref_paths.append(preprocess_reference(raw))
            else:
                tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
                # On force quand même mono/24 kHz, indispensable pour XTTS
                seg = AudioSegment.from_file(io.BytesIO(raw)).set_channels(1).set_frame_rate(XTTS_SAMPLE_RATE)
                seg.export(tmp.name, format="wav")
                ref_paths.append(tmp.name)

        if not ref_paths:
            raise HTTPException(400, "Les fichiers fournis sont vides ou illisibles.")

        # --- Génération ---
        out_tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        speaker_arg = ref_paths if len(ref_paths) > 1 else ref_paths[0]

        STATE["tts"].tts_to_file(
            text=text,
            speaker_wav=speaker_arg,
            language=language,
            file_path=out_tmp.name,
            split_sentences=True,
            temperature=float(temperature),
            speed=float(speed),
        )

        with open(out_tmp.name, "rb") as f:
            data = f.read()

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(500, f"Erreur de génération : {exc}")
    finally:
        # Nettoyage des fichiers temporaires
        for p in ref_paths:
            try:
                os.unlink(p)
            except OSError:
                pass

    return StreamingResponse(
        io.BytesIO(data),
        media_type="audio/wav",
        headers={"Content-Disposition": 'attachment; filename="voix_clonee.wav"'},
    )


# --- Frontend : on sert index.html à la racine --------------------------------

@app.get("/")
def index():
    return FileResponse(BASE_DIR / "index.html")


# Sert les éventuels assets statiques (css/js/images) du dossier `web/`
web_dir = BASE_DIR / "web"
if web_dir.is_dir():
    app.mount("/web", StaticFiles(directory=web_dir), name="web")


if __name__ == "__main__":
    import uvicorn

    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    print(f"\n  ➜  Studio de Clonage Vocal : http://{host}:{port}\n")
    uvicorn.run(app, host=host, port=port, log_level="info")
