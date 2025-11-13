import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
import os

# Ajouter le chemin src
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from realtime_crawler import RealTimeCrawler

# Configuration de la page
st.set_page_config(
    page_title="🤖 Twitter Bot Detector - Temps Réel",
    page_icon="🕒",
    layout="wide"
)

@st.cache_resource
def load_components():
    """Charge le modèle et initialise le crawler"""
    try:
        model = joblib.load('models/best_model.joblib')
        scaler_data = joblib.load('models/scaler_with_features.joblib')
        crawler = RealTimeCrawler()
        
        return model, scaler_data, crawler
    except Exception as e:
        st.error(f"Erreur de chargement: {e}")
        return None, None, None

def main():
    st.title("🤖 Twitter Bot Detector - Temps Réel")
    st.markdown("Analysez des comptes Twitter en direct avec l'IA")
    
    # Charger les composants
    model, scaler_data, crawler = load_components()
    
    if model is None:
        st.error("❌ Composants non chargés")
        return
    
    # Initialiser le crawler
    if not crawler.initialize():
        st.warning("""
        ⚠️ **Twikit non configuré**
        
        Pour analyser des comptes en temps réel:
        1. Créez un fichier `.env` à la racine du projet
        2. Ajoutez vos identifiants Twitter:
        ```
        TWITTER_EMAIL=votre_email
        TWITTER_USERNAME=votre_username
        TWITTER_PASSWORD=votre_password
        ```
        3. Redémarrez l'application
        """)
    
    # Onglets
    tab1, tab2, tab3 = st.tabs(["🔍 Analyse Temps Réel", "📊 Manuel", "🎯 Multiple"])
    
    with tab1:
        st.header("Analyse en Temps Réel")
        
        if not crawler.twikit_client.client:
            st.warning("Twikit non configuré - Utilisation du mode manuel")
        
        username = st.text_input("Nom d'utilisateur Twitter (sans @)", 
                               placeholder="elonmusk",
                               help="Entrez le nom d'utilisateur exact")
        
        if st.button("🔍 Analyser en Temps Réel", type="primary"):
            if username:
                with st.spinner(f"Analyse de @{username} en cours..."):
                    prediction, probability, features = crawler.predict_user(username)
                
                if prediction is not None:
                    # Affichage des résultats
                    st.markdown("---")
                    
                    prob_bot = probability[1]
                    prob_human = probability[0]
                    
                    # Résultat principal
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        if prediction == 1:
                            st.error(f"## 🚨 BOT DÉTECTÉ - {prob_bot:.1%} de confiance")
                        else:
                            st.success(f"## ✅ COMPTE HUMAIN - {prob_human:.1%} de confiance")
                    
                    with col2:
                        st.metric("Score Bot", f"{prob_bot:.1%}")
                        st.metric("Score Humain", f"{prob_human:.1%}")
                    
                    # Graphique
                    fig = go.Figure()
                    fig.add_trace(go.Bar(
                        x=['Humain', 'Bot'],
                        y=[prob_human, prob_bot],
                        marker_color=['green', 'red'],
                        text=[f'{prob_human:.1%}', f'{prob_bot:.1%}'],
                        textposition='auto',
                    ))
                    fig.update_layout(
                        title="Probabilités de Classification",
                        showlegend=False
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Détails du compte
                    if features:
                        st.subheader("📊 Détails du Compte")
                        
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            st.metric("Followers", f"{features.get('followers_count', 0):,}")
                            st.metric("Abonnements", f"{features.get('following_count', 0):,}")
                        
                        with col2:
                            st.metric("Tweets", f"{features.get('tweet_count', 0):,}")
                            st.metric("Listes", features.get('listed_count', 0))
                        
                        with col3:
                            age_days = features.get('account_age_days', 0)
                            st.metric("Âge du compte", f"{age_days} jours")
                            tweets_per_day = features.get('tweets_per_day', 0)
                            st.metric("Tweets/jour", f"{tweets_per_day:.1f}")
                        
                        with col4:
                            st.metric("Vérifié", "✅" if features.get('verified') else "❌")
                            ratio = features.get('followers_friends_ratio', 0)
                            st.metric("Ratio F/Ab", f"{ratio:.2f}")
                
                else:
                    st.error(f"❌ Impossible d'analyser @{username}")
            else:
                st.warning("⚠️ Veuillez entrer un nom d'utilisateur")
    
    with tab2:
        st.header("Analyse Manuelle")
        # (Garder l'interface manuelle existante)
        st.info("Utilisez l'onglet 'Temps Réel' pour l'analyse automatique")
    
    with tab3:
        st.header("Analyse Multiple")
        
        st.warning("Fonctionnalité avancée - En développement")
        
        usernames_text = st.text_area(
            "Liste d'utilisateurs (un par ligne)",
            placeholder="elonmusk\ntwitter\nNASA",
            help="Entrez un nom d'utilisateur par ligne"
        )
        
        if st.button("📊 Analyser Multiple", type="secondary"):
            if usernames_text:
                usernames = [u.strip() for u in usernames_text.split('\n') if u.strip()]
                st.info(f"Analyse de {len(usernames)} comptes...")
                
                # Ici vous implémenteriez l'analyse multiple
            else:
                st.warning("Veuillez entrer au moins un nom d'utilisateur")

if __name__ == "__main__":
    main()
