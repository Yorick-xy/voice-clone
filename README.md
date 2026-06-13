# 🎙️ Studio de Clonage Vocal — Projet Web (XTTS v2)

Application **web** de clonage vocal : clonez n'importe quelle voix à partir d'un
court extrait audio (idéalement **6 à 30 s** de voix claire) et générez de la
parole synthétique dans 17 langues.

- **Interface** : un fichier `index.html` moderne (glisser-déposer, lecteur audio,
  réglages, téléchargement).
- **Moteur** : **Coqui XTTS v2** — le meilleur modèle open-source de clonage vocal
  zero-shot. Tourne **100% en local** (aucune donnée envoyée vers le cloud),
  gratuit, optimisé pour macOS Apple Silicon (MPS) / CUDA / CPU.
- **Backend** : un petit serveur **FastAPI** (`server.py`) qui sert `index.html`
  et expose l'API de clonage.

> ℹ️ **Pourquoi un serveur ?** Un vrai clonage vocal neuronal de qualité ne peut
> pas tourner dans un simple `index.html` ouvert en double-clic : il lui faut le
> moteur IA. Ici, vous lancez une commande, puis tout se passe dans le navigateur.

---

## 🚀 Démarrage rapide

### macOS (le plus simple)
Double-cliquez sur **`run.command`**. Au premier lancement, il crée
l'environnement, installe les dépendances, puis ouvre le navigateur.

### Manuel (toutes plateformes)
```bash
# 1. Outils système (macOS / Homebrew)
brew install python@3.10 ffmpeg espeak mecab

# 2. Environnement virtuel (Python 3.10 ou 3.11 — PAS 3.12+)
/opt/homebrew/bin/python3.10 -m venv voice-clone
source voice-clone/bin/activate

# 3. Dépendances
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

# 4. Lancement du serveur web
python server.py
```

Puis ouvrez **http://127.0.0.1:8000** dans votre navigateur.

> Le **premier** lancement télécharge le modèle XTTS v2 (~2 Go) dans
> `~/Library/Application Support/tts/`. Patientez quelques minutes.

---

## 🖥️ Utilisation de l'interface

1. **Glissez vos extraits audio** de référence (WAV/MP3/M4A). Plusieurs extraits
   propres = clone plus fidèle.
2. Choisissez la **langue**, ajustez **vitesse** et **expressivité**.
3. Tapez le **texte** à prononcer.
4. Cliquez **✨ Générer la voix**, écoutez et téléchargez le `.wav`.

L'option « Nettoyer l'audio » applique automatiquement : conversion mono,
rééchantillonnage 24 kHz, suppression des silences et normalisation du volume —
ce qui améliore nettement la qualité du clone.

---

## 🔌 API (pour l'automatisation)

| Méthode | Route | Description |
|---------|-------|-------------|
| `GET`  | `/api/health`    | État du moteur (modèle chargé, device). |
| `GET`  | `/api/languages` | Langues supportées. |
| `POST` | `/api/clone`     | Génère la voix. `multipart/form-data`. |

Exemple :
```bash
curl -X POST http://127.0.0.1:8000/api/clone \
  -F "text=Bonjour, ceci est un test." \
  -F "language=fr" -F "speed=1.0" -F "temperature=0.75" \
  -F "files=@mon_extrait.wav" \
  --output voix_clonee.wav
```

---

## ⚙️ Réglages

| Paramètre | Plage | Conseil |
|-----------|-------|---------|
| **temperature** (expressivité) | 0.1 – 1.0 | `0.65–0.75` = stable et naturel. `>0.8` = très émotif mais peut bégayer. |
| **speed** (vitesse) | 0.5 – 2.0 | `1.0` normal ; `1.1–1.2` pour un débit plus dynamique. |

Conseils pour la **référence audio** : voix claire, sans musique ni bruit de
fond, 6 à 30 secondes. Au-delà de 40 s, l'extrait est tronqué automatiquement.

---

## 🧰 Scripts en ligne de commande (hérités)

Restent disponibles pour les tâches batch :
- `python generation.py` — génère une phrase de test.
- `python live_clone.py` — mode conversationnel dans le terminal.
- `python livre_audio.py` — convertit un fichier texte entier en `.mp3`.
- `python nettoyage.py` — nettoie un fichier audio en ligne de commande.

> L'ancienne interface Streamlit (`app.py`) reste utilisable via
> `python -m streamlit run app.py`, mais le projet web (`server.py` + `index.html`)
> la remplace.

---

## ⚠️ Dépannage

| Erreur | Cause | Solution |
|--------|-------|----------|
| `ModuleNotFoundError: No module named 'TTS'` | Mauvaise version de Python (3.12+). | Recréez le venv avec `python3.10`. |
| `ModuleNotFoundError: fastapi` | Dépendances web absentes. | `pip install -r requirements.txt` |
| `ImportError: BeamSearchScorer` | `transformers` trop récent. | `pip install transformers==4.33.0` |
| `UnpicklingError: weights_only=True` | PyTorch trop récent (2.6+). | `pip install torch==2.5.1 torchaudio==2.5.1` |
| `numpy` incompatible | TTS exige numpy 1.22. | `pip install numpy==1.22.0` |
| `FileNotFoundError` / FFmpeg | FFmpeg manquant. | `brew install ffmpeg` |
| Voix métallique / chuchotement | Référence de mauvaise qualité. | Utilisez une voix claire, activez « Nettoyer l'audio ». |
| `bin/pip: No such file or directory` | venv déplacé (chemin cassé). | Recréez : `python3.10 -m venv voice-clone`. |

> ⚠️ Les versions sont **critiques** : `torch==2.5.1`, `transformers==4.33.0`,
> `numpy==1.22.0`. Coqui TTS ne fonctionne pas avec Python ≥ 3.12.
