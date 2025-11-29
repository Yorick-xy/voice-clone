# 🎙️ Local Voice Clone Tool (XTTS v2)

Ce projet permet de cloner une voix à partir d'un extrait audio de **15 à 40 secondes** pour une fidélité optimale et de générer de la parole (Text-to-Speech) en français avec une haute qualité.

Il utilise le modèle **Coqui XTTS v2** et tourne entièrement en local sur votre machine (optimisé pour macOS Apple Silicon).

## ⚙️ Pré-requis Système

Avant de commencer, assurez-vous d'avoir installé **Homebrew** sur votre Mac.

### 1. Outils Système
Ouvrez votre terminal et installez les dépendances obligatoires (Python 3.10, FFmpeg, etc.) :
```bash
brew install python@3.10 ffmpeg espeak mecab
```

> ⚠️ **Attention** : Ce projet ne fonctionne pas avec Python 3.12 ou 3.13. Il est indispensable d'utiliser **Python 3.10**.

## 🛠️ Installation & Configuration

### 1. Création de l'environnement virtuel et Activation

Nous utilisons un environnement virtuel pour gérer les versions spécifiques des librairies.
```bash
# Suppression de l'ancien environnement si existant
rm -rf voice-clone

# Création de l'env avec Python 3.10
/opt/homebrew/bin/python3.10 -m venv voice-clone

# Activation de l'environnement
source voice-clone/bin/activate
```

### 2. Installation des Dépendances (Séquence Critique)

L'ordre et les versions sont critiques pour éviter les bugs (Numpy 2.x, PyTorch 2.6, etc.). Nous installons Streamlit et toutes les dépendances spécifiques en une seule séquence :
```bash
# Mise à jour de pip et installation de base
pip install --upgrade pip setuptools wheel
pip install TTS pydub streamlit watchdog

# DOWNGRADE CRITIQUE : Fixer les versions incompatibles
# 1. Fixe l'erreur 'weights_only=True'
pip install "torch==2.5.1" "torchaudio==2.5.1"
# 2. Fixe l'erreur 'BeamSearchScorer'
pip install "transformers==4.33.0"
# 3. Fixe l'erreur 'TTS requires numpy==1.22.0'
pip install "numpy==1.22.0"
```

**Vérification :** Après l'installation, vous pouvez vérifier l'état du système :
```bash
python -c "import torch; from pydub.utils import which; print('Torch Version:', torch.__version__); print('FFmpeg détecté:', which('ffmpeg') is not None)"
```

## 🚀 Utilisation (Mode Graphique Recommandé)

### 1. Préparation de l'audio source

- Enregistrez **15 à 40 secondes** de votre voix (format WAV ou MP3, sans bruit de fond).
- Nommez le fichier `ma_voix.wav` et placez-le à la racine du projet.
- Lancez le script de nettoyage pour créer `ma_voix_clean.wav` :
```bash
python nettoyage.py
```

### 2. Lancement de l'Interface Graphique (Streamlit)

L'interface web est la manière la plus simple d'utiliser le cloneur.
```bash
# Méthode la plus fiable pour lancer l'interface
python -m streamlit run app.py
```

🌐 Une page web s'ouvrira automatiquement à l'adresse `http://localhost:8501`. Utilisez-la pour glisser-déposer votre audio et régler les paramètres (speed, temperature) facilement.

### 3. Scripts de Ligne de Commande (Pour l'automatisation)

Les scripts suivants restent disponibles pour les tâches spécifiques (batch/longue durée) :

- `python generation.py` : Génère une phrase de test simple.
- `python live_clone.py` : Mode conversationnel interactif dans le terminal.
- `python livre_audio.py` : Convertit un fichier texte (`mon_texte.txt`) entier en un fichier final `.mp3` (192kbps).

## ⚙️ Réglages Avancés

Ces paramètres sont disponibles via des curseurs dans l'interface Streamlit et ajustables dans les fichiers Python pour les modes CLI :

### temperature (0.1 à 0.9)
- **0.65 - 0.75** : Recommandé. Stable et expressif.
- **> 0.8** : Très émotif mais risque de bégayer.
- **< 0.5** : Très stable mais robotique.

### speed (1.0)
- Augmentez à 1.1 ou 1.2 pour un débit plus rapide.

### split_sentences=True
- Toujours laisser sur `True` (défaut) pour que le modèle respire entre les phrases.

## ⚠️ Dépannage (Troubleshooting)

| Erreur | Cause | Solution |
|--------|-------|----------|
| `zsh: command not found: streamlit` | Le raccourci n'a pas été créé. | Utilisez : `python -m streamlit run app.py` |
| `ModuleNotFoundError: No module named 'TTS'` | Mauvaise version de Python (3.13). | Détruisez et recréez l'environnement avec `/opt/homebrew/bin/python3.10`. |
| `ImportError: BeamSearchScorer` | Version transformers trop récente. | Lancez : `pip install transformers==4.33.0` |
| `UnpicklingError: weights_only=True` | Version PyTorch trop récente (2.6). | Lancez : `pip install torch==2.5.1 torchaudio==2.5.1` |
| Voix métallique / chuchotement | Audio source de mauvaise qualité. | Utilisez `nettoyage.py` et assurez-vous que l'enregistrement original est clair. |
| `FileNotFoundError` / FFmpeg | FFmpeg manquant. | Lancez : `brew install ffmpeg` |