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

from nitter_stealth_crawler import StealthNitterCrawler

# Configuration de la page
st.set_page_config(
    page_title="🤖 Twitter Bot Detector - Nitter",
    page_icon="🔍",
    layout="wide"
)

@st.cache_resource
def load_model():
    """Charge le modèle ML"""
    try:
        model = joblib.load('models/best_model.joblib')
        scaler_data = joblib.load('models/scaler_with_features.joblib')
        return model, scaler_data['scaler'], scaler_data['feature_names']
    except Exception as e:
        st.error(f"Erreur chargement modèle: {e}")
        return None, None, None

@st.cache_resource
def init_crawler():
    """Initialise le crawler Nitter"""
    return StealthNitterCrawler()

def predict_with_model(features_dict, model, scaler, feature_names):
    """Fait une prédiction avec le modèle"""
    try:
        features_df = pd.DataFrame([features_dict])
        features_ordered = features_df.reindex(columns=feature_names, fill_value=0)
        features_scaled = scaler.transform(features_ordered)
        
        prediction = model.predict(features_scaled)[0]
        probability = model.predict_proba(features_scaled)[0]
        
        return prediction, probability
    except Exception as e:
        st.error(f"Erreur prédiction: {e}")
        return None, None

def main():
    st.title("🤖 Twitter Bot Detector - Nitter")
    st.markdown("Analysez des comptes Twitter en temps réel avec Nitter")
    
    # Charger le modèle
    model, scaler, feature_names = load_model()
    
    if model is None:
        st.error("❌ Modèle non chargé")
        return
    
    # Initialiser le crawler
    crawler = init_crawler()
    
    # Onglets
    tab1, tab2 = st.tabs(["🔍 Analyse Temps Réel", "📊 Analyse Multiple"])
    
    with tab1:
        st.header("Analyse en Temps Réel avec Nitter")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            username = st.text_input(
                "Nom d'utilisateur Twitter (sans @)", 
                placeholder="elonmusk",
                help="Entrez le nom d'utilisateur exact pour analyse en temps réel"
            )
            
            if st.button("🔍 Analyser avec Nitter", type="primary"):
                if username:
                    with st.spinner(f"🔍 Crawling de @{username} avec Nitter..."):
                        user_data = crawler.get_user_data(username)
                    
                    if user_data:
                        features = crawler.prepare_features(user_data)
                        
                        # Prédiction
                        prediction, probability = predict_with_model(
                            features, model, scaler, feature_names
                        )
                        
                        if prediction is not None:
                            display_results(username, prediction, probability, features, user_data)
                        else:
                            st.error("❌ Erreur lors de la prédiction")
                    else:
                        st.error(f"❌ Impossible de récupérer les données de @{username}")
                        st.info("💡 Essayez avec un autre nom d'utilisateur")
                else:
                    st.warning("⚠️ Veuillez entrer un nom d'utilisateur")
        
        with col2:
            st.info("""
            **ℹ️ À propos de Nitter:**
            - Service open source alternatif à Twitter
            - Pas besoin de compte ou d'API
            - Données publiques uniquement
            - Respectueux de la vie privée
            """)
    
    with tab2:
        st.header("Analyse Multiple")
        
        st.warning("Fonctionnalité avancée - En développement")
        
        usernames_text = st.text_area(
            "Liste d'utilisateurs à analyser (un par ligne)",
            placeholder="elonmusk\ntwitter\nNASA\nverge",
            height=100
        )
        
        if st.button("📊 Analyser Multiple", type="secondary"):
            if usernames_text:
                usernames = [u.strip() for u in usernames_text.split('\n') if u.strip()]
                st.info(f"🔄 Analyse de {len(usernames)} comptes en cours...")
                
                results = []
                progress_bar = st.progress(0)
                
                for i, username in enumerate(usernames):
                    user_data = crawler.get_user_data(username)
                    
                    if user_data:
                        features = crawler.prepare_features(user_data)
                        prediction, probability = predict_with_model(
                            features, model, scaler, feature_names
                        )
                        
                        if prediction is not None:
                            results.append({
                                'username': username,
                                'prediction': 'Bot' if prediction == 1 else 'Human',
                                'bot_probability': probability[1],
                                'followers': features['followers_count'],
                                'following': features['following_count'],
                                'tweets_per_day': features['tweets_per_day']
                            })
                    
                    progress_bar.progress((i + 1) / len(usernames))
                
                if results:
                    results_df = pd.DataFrame(results)
                    st.dataframe(results_df)
                    
                    # Statistiques
                    bot_count = len([r for r in results if r['prediction'] == 'Bot'])
                    st.metric("Bots détectés", f"{bot_count}/{len(results)}")
                else:
                    st.warning("❌ Aucun résultat valide")
            else:
                st.warning("⚠️ Veuillez entrer au moins un nom d'utilisateur")

def display_results(username, prediction, probability, features, user_data):
    """Affiche les résultats de l'analyse"""
    st.markdown("---")
    st.header("📊 Résultats de l'Analyse")
    
    prob_bot = probability[1]
    prob_human = probability[0]
    
    # Résultat principal
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        if prediction == 1:
            if prob_bot > 0.8:
                st.error(f"## 🚨 BOT DÉTECTÉ - {prob_bot:.1%} de confiance")
            else:
                st.warning(f"## ⚠️ SUSPICION DE BOT - {prob_bot:.1%}")
        else:
            if prob_human > 0.8:
                st.success(f"## ✅ COMPTE HUMAIN - {prob_human:.1%} de confiance")
            else:
                st.info(f"## 🤔 PROBABLEMENT HUMAIN - {prob_human:.1%}")
    
    with col2:
        st.metric("Score Bot", f"{prob_bot:.1%}")
        st.metric("Followers", f"{features['followers_count']:,}")
    
    with col3:
        st.metric("Score Humain", f"{prob_human:.1%}")
        st.metric("Tweets/jour", f"{features['tweets_per_day']:.1f}")
    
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
        showlegend=False,
        height=300
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Détails du compte
    st.subheader("📋 Détails du Compte")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Abonnements", f"{features['following_count']:,}")
        st.metric("Tweets totaux", f"{features['tweet_count']:,}")
    
    with col2:
        st.metric("Âge du compte", f"{features['account_age_days']} jours")
        st.metric("Listes", features['listed_count'])
    
    with col3:
        ratio = features['followers_friends_ratio']
        st.metric("Ratio F/Ab", f"{ratio:.2f}")
        st.metric("Engagement", f"{features['engagement_ratio']:.2f}")
    
    with col4:
        st.metric("Vérifié", "✅" if features['is_verified'] else "❌")
        st.metric("Profile défaut", "✅" if features['has_default_profile'] else "❌")
    
    # Analyse des risques
    st.subheader("🔍 Analyse des Risques")
    
    risk_factors = []
    if features['account_age_days'] < 100:
        risk_factors.append(f"• Compte récent ({features['account_age_days']} jours)")
    if features['tweets_per_day'] > 50:
        risk_factors.append(f"• Activité élevée ({features['tweets_per_day']:.1f} tweets/jour)")
    if features['followers_friends_ratio'] < 0.1:
        risk_factors.append(f"• Ratio followers/amis faible ({features['followers_friends_ratio']:.2f})")
    if features['has_default_profile']:
        risk_factors.append("• Profile par défaut")
    if features['has_default_image']:
        risk_factors.append("• Image par défaut")
    
    if risk_factors:
        st.warning("**Points suspects détectés:**")
        for factor in risk_factors:
            st.write(factor)
    else:
        st.success("**Aucun point suspect majeur détecté**")

if __name__ == "__main__":
    main()
