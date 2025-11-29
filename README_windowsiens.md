# 🎙️ Local Voice Clone Tool (XTTS v2) - Version Windows

Ce projet permet de cloner une voix à partir d'un extrait audio de **15 à 40 secondes** pour une fidélité optimale et de générer de la parole (Text-to-Speech) en français avec une haute qualité.

Il utilise le modèle **Coqui XTTS v2** et tourne entièrement en local sur votre machine (optimisé pour Windows 10/11).

## ⚙️ Pré-requis Système

### 1. Installation de Python 3.10

1. Téléchargez **Python 3.10** depuis le site officiel : [https://www.python.org/downloads/release/python-31011/](https://www.python.org/downloads/release/python-31011/)
2. Lors de l'installation, **cochez impérativement** la case "Add Python to PATH"
3. Vérifiez l'installation en ouvrant PowerShell ou CMD :
```cmd
python --version
```

> ⚠️ **Attention** : Ce projet ne fonctionne pas avec Python 3.12 ou 3.13. Il est indispensable d'utiliser **Python 3.10**.

### 2. Installation de FFmpeg

FFmpeg est nécessaire pour le traitement audio.

**Option 1 : Installation manuelle**
1. Téléchargez FFmpeg depuis : [https://github.com/BtbN/FFmpeg-Builds/releases](https://github.com/BtbN/FFmpeg-Builds/releases)
2. Choisissez la version `ffmpeg-master-latest-win64-gpl.zip`
3. Extrayez l'archive dans un dossier (exemple : `C:\ffmpeg`)
4. Ajoutez FFmpeg au PATH système :
   - Ouvrez les Paramètres Windows > Système > Informations système > Paramètres système avancés
   - Cliquez sur "Variables d'environnement"
   - Dans "Variables système", sélectionnez "Path" et cliquez sur "Modifier"
   - Ajoutez le chemin vers le dossier `bin` de FFmpeg (exemple : `C:\ffmpeg\bin`)
   - Cliquez sur OK

**Option 2 : Installation avec Chocolatey (si installé)**
```cmd
choco install ffmpeg
```

**Vérification :**
```cmd
ffmpeg -version
```

### 3. Installation d'eSpeak NG (optionnel)

Pour une meilleure synthèse vocale :

1. Téléchargez eSpeak NG depuis : [https://github.com/espeak-ng/espeak-ng/releases](https://github.com/espeak-ng/espeak-ng/releases)
2. Installez le fichier `.msi` pour Windows
3. Ajoutez le dossier d'installation au PATH (similaire à FFmpeg)

## 🛠️ Installation & Configuration

### 1. Création de l'environnement virtuel et Activation

Ouvrez PowerShell ou l'Invite de commandes dans le dossier du projet.
```cmd
# Suppression de l'ancien environnement si existant
rmdir /s /q voice-clone

# Création de l'environnement virtuel avec Python 3.10
python -m venv voice-clone

# Activation de l'environnement (PowerShell)
voice-clone\Scripts\Activate.ps1

# OU activation (CMD)
voice-clone\Scripts\activate.bat
```

> 💡 **Note** : Si PowerShell bloque l'exécution du script, lancez d'abord : `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### 2. Installation des Dépendances (Séquence Critique)

L'ordre et les versions sont critiques pour éviter les bugs (Numpy 2.x, PyTorch 2.6, etc.). Nous installons Streamlit et toutes les dépendances spécifiques en une seule séquence :
```cmd
# Mise à jour de pip et installation de base
python -m pip install --upgrade pip setuptools wheel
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
```cmd
python -c "import torch; from pydub.utils import which; print('Torch Version:', torch.__version__); print('FFmpeg détecté:', which('ffmpeg') is not None)"
```

## 🚀 Utilisation (Mode Graphique Recommandé)

### 1. Préparation de l'audio source

- Enregistrez **15 à 40 secondes** de votre voix (format WAV ou MP3, sans bruit de fond).
- Nommez le fichier `ma_voix.wav` et placez-le à la racine du projet.
- Lancez le script de nettoyage pour créer `ma_voix_clean.wav` :
```cmd
python nettoyage.py
```

### 2. Lancement de l'Interface Graphique (Streamlit)

L'interface web est la manière la plus simple d'utiliser le cloneur.
```cmd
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
| `'streamlit' n'est pas reconnu` | Le raccourci n'a pas été créé ou PATH incorrect. | Utilisez : `python -m streamlit run app.py` |
| `ModuleNotFoundError: No module named 'TTS'` | Mauvaise version de Python ou environnement non activé. | Vérifiez que vous êtes dans l'environnement virtuel et que Python 3.10 est installé. |
| `ImportError: BeamSearchScorer` | Version transformers trop récente. | Lancez : `pip install transformers==4.33.0` |
| `UnpicklingError: weights_only=True` | Version PyTorch trop récente (2.6). | Lancez : `pip install torch==2.5.1 torchaudio==2.5.1` |
| Voix métallique / chuchotement | Audio source de mauvaise qualité. | Utilisez `nettoyage.py` et assurez-vous que l'enregistrement original est clair. |
| `FileNotFoundError` / FFmpeg | FFmpeg manquant ou PATH incorrect. | Vérifiez l'installation de FFmpeg et que le dossier `bin` est dans le PATH. |
| `Activate.ps1 cannot be loaded` | PowerShell bloque l'exécution de scripts. | Lancez : `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| Erreur avec Microsoft Visual C++ | Composants manquants pour compiler certaines bibliothèques. | Installez "Microsoft C++ Build Tools" : [https://visualstudio.microsoft.com/visual-cpp-build-tools/](https://visualstudio.microsoft.com/visual-cpp-build-tools/) |

## 💻 Configuration GPU (Optionnel)

Si vous avez une carte graphique NVIDIA, vous pouvez activer l'accélération GPU pour de meilleures performances :
```cmd
# Désinstallez d'abord PyTorch CPU
pip uninstall torch torchaudio

# Installez PyTorch avec support CUDA
pip install torch==2.5.1+cu118 torchaudio==2.5.1+cu118 --index-url https://download.pytorch.org/whl/cu118
```

> 💡 **Note** : Assurez-vous d'avoir les drivers NVIDIA à jour et CUDA 11.8 installé.