import torch
from TTS.api import TTS
import os

# --- CONFIGURATION ---
# Sur Mac M1/M2, on utilise "cpu" car le support GPU (mps) est parfois instable 
# sur cette version spécifique de TTS. Le CPU est plus lent mais fonctionne à coup sûr.
device = "cpu" 

# Fichiers
REF_AUDIO = "input_clean/aug_clean.wav" # Utilisez le fichier nettoyé à l'étape 1
OUTPUT_FILE = "output/voix-aug.wav"

# Le texte à dire
TEXTE = """
Je n'ai rien compris
"""

def generate_voice():
    # Vérification
    if not os.path.exists(REF_AUDIO):
        print(f"Erreur : Le fichier {REF_AUDIO} est introuvable.")
        return

    print("Chargement du modèle XTTS-v2 (Patience pour le 1er téléchargement)...")
    # Le modèle se télécharge dans ~/Library/Application Support/tts/
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)

    print("Génération de l'audio en cours...")
    
    tts.tts_to_file(
        text=TEXTE,
        speaker_wav=REF_AUDIO,
        language="fr",
        file_path=OUTPUT_FILE,
        split_sentences=True  # Important pour les textes longs
    )
    
    print(f"Terminé ! Écoutez le fichier : {OUTPUT_FILE}")

if __name__ == "__main__":
    generate_voice()