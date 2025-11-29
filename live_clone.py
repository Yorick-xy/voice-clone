import torch
from TTS.api import TTS
import os
import time

# --- CONFIGURATION ---
device = "cpu"
REF_AUDIO = "input_clean/voix_33sec_clean.wav" # Votre fichier source nettoyé

def interactive_mode():
    if not os.path.exists(REF_AUDIO):
        print(f"Erreur : {REF_AUDIO} introuvable.")
        return

    print("\n--- CHARGEMENT DU MOTEUR VOCAL (Patientez...) ---")
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)
    print("--- PRÊT À PARLER ! ---\n")

    count = 1
    
    while True:
        try:
            # 1. Saisie du texte
            user_text = input(f"\n[{count}] Entrez votre texte (ou 'q' pour quitter) : \n> ")
            
            if user_text.lower() in ['q', 'quit', 'exit']:
                print("Fermeture...")
                break
            
            if not user_text.strip():
                continue

            # 2. Génération
            output_filename = f"output/output_{count}.wav"
            print(f"  -> Génération de '{output_filename}'...")
            
            start_time = time.time()
            
            # Paramètres avancés modifiables ici :
            # temperature : 0.1 (robotique) à 0.9 (très expressif/instable). 0.7 est l'idéal.
            # speed : Vitesse de lecture (1.0 = normal)
            tts.tts_to_file(
                text=user_text,
                speaker_wav=REF_AUDIO,
                language="fr",
                file_path=output_filename,
                split_sentences=True, # Important pour les longs textes
                temperature=0.80, # Voix plus naturelle
                speed=1.2 # Vitesse augmentée de 20%
            )
            
            elapsed = time.time() - start_time
            print(f"  -> Terminé en {elapsed:.1f}s !")
            
            # 3. Lecture automatique (Optionnel, marche sur Mac)
            os.system(f"afplay {output_filename}")
            
            count += 1
            
        except KeyboardInterrupt:
            print("\nArrêt du programme.")
            break
        except Exception as e:
            print(f"Erreur lors de la génération : {e}")

if __name__ == "__main__":
    interactive_mode()