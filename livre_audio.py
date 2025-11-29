REF_AUDIO = "input_clean/ma_voix_clean.wav"
INPUT_TEXT_FILE = "audio_book_input/mon_texte.txt"
OUTPUT_FILE = "audio_book_output/mon_livre_audio.wav"

import torch
from TTS.api import TTS
from pydub import AudioSegment
import os
import time

# --- CONFIGURATION ---
device = "cpu"
REF_AUDIO = "input_clean/ma_voix_clean.wav"
INPUT_TEXT_FILE = "audio_book_input/mon_texte.txt"
OUTPUT_FILE = "audio_book_output/mon_livre_audio.mp3"  # Extension .mp3

PAUSE_DUREE = 600  # Pause entre les paragraphes (ms)

def generate_long_audio():
    # 1. Vérifications
    if not os.path.exists(INPUT_TEXT_FILE):
        print(f"Erreur : Créez d'abord le fichier '{INPUT_TEXT_FILE}' avec votre texte.")
        return

    # 2. Chargement du modèle
    print("--- Chargement du modèle XTTS (Patientez)... ---")
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)
    
    # 3. Lecture et nettoyage du texte
    with open(INPUT_TEXT_FILE, "r", encoding="utf-8") as f:
        full_text = f.read()

    # Découpage par paragraphes
    paragraphs = [p.strip() for p in full_text.split('\n') if p.strip()]
    total_paras = len(paragraphs)
    print(f"\nTexte chargé : {total_paras} paragraphes à traiter.")
    
    final_audio = AudioSegment.empty()
    silence = AudioSegment.silent(duration=PAUSE_DUREE)

    # 4. Boucle de génération
    start_time = time.time()
    
    for i, paragraph in enumerate(paragraphs):
        print(f"Traitement du paragraphe {i+1}/{total_paras}...")
        temp_file = "temp_fragment.wav"
        
        try:
            # Génération (toujours en wav temporaire pour la qualité brute)
            tts.tts_to_file(
                text=paragraph,
                speaker_wav=REF_AUDIO,
                language="fr",
                file_path=temp_file,
                split_sentences=True,
                speed=1.0, 
                temperature=0.75
            )
            
            # Assemblage
            segment = AudioSegment.from_wav(temp_file)
            final_audio += segment + silence
            
            # Nettoyage temporaire
            if os.path.exists(temp_file):
                os.remove(temp_file)
                
        except Exception as e:
            print(f"Erreur sur le paragraphe {i+1}: {e}")
            continue

    # 5. Exportation MP3
    print(f"\nConversion et exportation en MP3 : {OUTPUT_FILE}...")
    
    # Export en MP3, bitrate 192k (qualité podcast)
    final_audio.export(OUTPUT_FILE, format="mp3", bitrate="192k")
    
    duration = time.time() - start_time
    print(f"Terminé en {int(duration)} secondes ! Fichier MP3 prêt.")
    
    # Lecture automatique
    os.system(f"afplay {OUTPUT_FILE}")

if __name__ == "__main__":
    generate_long_audio()