import streamlit as st
import torch
from TTS.api import TTS
import os
from pydub import AudioSegment, effects

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(page_title="Cloneur de Voix IA", page_icon="🎙️", layout="centered")

# --- FONCTIONS ---

# 1. Chargement du modèle (Mis en cache pour ne pas recharger à chaque clic)
@st.cache_resource
def load_model():
    print("Chargement du modèle XTTS...")
    # MPS n'est pas viable pour XTTS v2 (le décodeur HiFi-GAN utilise un conv1d
    # non supporté par MPS : "output channels > 65536"). On utilise CUDA si
    # dispo, sinon CPU (lent mais fiable sur Mac).
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)
    return tts

# 2. Fonction de nettoyage audio (intégrée)
def clean_audio_file(uploaded_file):
    audio = AudioSegment.from_file(uploaded_file)
    audio = audio.set_channels(1)  # Mono
    audio = audio.set_frame_rate(24000)
    audio = effects.normalize(audio)
    
    # Sauvegarde temporaire
    temp_path = "temp_reference.wav"
    audio.export(temp_path, format="wav")
    return temp_path

# --- INTERFACE GRAPHIQUE ---

st.title("🎙️ Studio de Clonage Vocal")
st.markdown("Générez de la voix synthétique réaliste à partir de votre propre voix, en local.")

# Chargement du modèle au démarrage
with st.spinner("Chargement du moteur IA en cours (cela prend quelques secondes)..."):
    tts = load_model()
st.success("Moteur IA prêt !")

st.divider()

# COLONNE GAUCHE / DROITE
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("1. Configuration")
    
    # Upload du fichier
    audio_file = st.file_uploader("Votre voix (Reference)", type=["wav", "mp3", "m4a"])
    
    st.markdown("---")
    st.markdown("**Réglages de la voix**")
    
    speed = st.slider("Vitesse", 0.5, 2.0, 1.0, 0.1, help="1.0 est la vitesse normale.")
    temperature = st.slider("Émotion / Variation", 0.1, 1.0, 0.75, 0.05, help="Plus haut = plus expressif mais instable. Plus bas = plus robotique.")
    
    clean_process = st.checkbox("Nettoyer l'audio source", value=True, help="Normalise le volume et convertit en mono automatiquement.")

with col2:
    st.subheader("2. Texte à dire")
    
    text_input = st.text_area(
        "Saisissez votre texte ici :", 
        height=200, 
        placeholder="Bonjour, ceci est un test..."
    )

    generate_btn = st.button("✨ Générer la voix", type="primary", use_container_width=True)

# --- ZONE DE GÉNÉRATION ---
if generate_btn:
    if not audio_file:
        st.error("Veuillez d'abord fournir un fichier audio de référence (colonne de gauche).")
    elif not text_input.strip():
        st.warning("Veuillez écrire du texte.")
    else:
        try:
            # 1. Préparation de la référence
            with st.status("Traitement en cours...", expanded=True) as status:
                
                # Sauvegarde temporaire de l'upload ou nettoyage
                if clean_process:
                    status.write("Nettoyage de l'audio source...")
                    ref_path = clean_audio_file(audio_file)
                else:
                    ref_path = "temp_reference.wav"
                    with open(ref_path, "wb") as f:
                        f.write(audio_file.getbuffer())

                # 2. Génération
                status.write("Synthèse vocale en cours...")
                output_path = "output_generated.wav"
                
                tts.tts_to_file(
                    text=text_input,
                    speaker_wav=ref_path,
                    language="fr",
                    file_path=output_path,
                    split_sentences=True,
                    temperature=temperature,
                    speed=speed
                )
                
                status.update(label="Terminé !", state="complete", expanded=False)

            # 3. Affichage du résultat
            st.divider()
            st.subheader("🎧 Résultat")
            st.audio(output_path)
            
            # Bouton de téléchargement
            with open(output_path, "rb") as file:
                st.download_button(
                    label="Télécharger le fichier (.wav)",
                    data=file,
                    file_name="ma_voix_clonee.wav",
                    mime="audio/wav"
                )

        except Exception as e:
            st.error(f"Une erreur est survenue : {e}")