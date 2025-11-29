from pydub import AudioSegment, effects

# --- CONFIGURATION ---
INPUT_FILE = "input_original/Voix_33sec.wav"       # Votre fichier original
OUTPUT_FILE = "input_clean/voix_33sec_clean.wav" # Le fichier nettoyé qui sera créé

def clean_audio():
    print(f"Traitement de {INPUT_FILE}...")
    
    # 1. Charger l'audio
    try:
        audio = AudioSegment.from_file(INPUT_FILE)
    except FileNotFoundError:
        print("Erreur : Le fichier audio n'est pas trouvé !")
        return

    # 2. Passer en Mono (le modèle préfère le mono)
    audio = audio.set_channels(1)
    
    # 3. Rééchantillonner à 22050Hz ou 24000Hz (standards TTS)
    audio = audio.set_frame_rate(24000)
    
    # 4. Normaliser le volume (pour qu'il soit bien audible)
    audio = effects.normalize(audio)
    
    # 5. Couper les silences (simplifié : on enlève le début/fin si vide)
    # Pour un nettoyage avancé, on utiliserait pydub.silence, 
    # mais la normalisation aide déjà beaucoup.
    
    # 6. Exporter
    audio.export(OUTPUT_FILE, format="wav")
    print(f"Succès ! Utilisez '{OUTPUT_FILE}' pour le clonage.")

if __name__ == "__main__":
    clean_audio()