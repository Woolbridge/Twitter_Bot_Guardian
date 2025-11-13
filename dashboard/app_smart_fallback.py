import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px
import plotly.graph_objects as go
import re
import random
from datetime import datetime

# Configuration de la page
st.set_page_config(
    page_title="🤖 Twitter Bot Detector - Smart Mode",
    page_icon="🎯",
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

def create_smart_simulation(username):
    """Crée une simulation intelligente basée sur le username"""
    
    # Détection du type de compte par le username
    username_lower = username.lower()
    
    if any(pattern in username_lower for pattern in ['elon', 'musk', 'official', 'twitter', 'nasa', 'spacex']):
        # Compte célèbre/organisation
        return {
            'followers_count': random.randint(5000000, 100000000),
            'following_count': random.randint(100, 2000),
            'tweet_count': random.randint(10000, 50000),
            'listed_count': random.randint(100, 1000),
            'account_age_days': random.randint(2000, 6000),
            'has_description': 1,
            'has_location': 1,
            'followers_friends_ratio': random.uniform(10, 100),
            'tweets_per_day': random.uniform(1, 10),
            'engagement_ratio': random.uniform(0.1, 0.5),
            'is_verified': 1,
            'has_default_profile': 0,
            'has_default_image': 0
        }
    
    elif any(pattern in username_lower for pattern in ['bot', 'spam', 'fake', 'robot', 'automated']):
        # Compte bot suspect
        return {
            'followers_count': random.randint(10, 500),
            'following_count': random.randint(2000, 10000),
            'tweet_count': random.randint(50000, 200000),
            'listed_count': random.randint(0, 5),
            'account_age_days': random.randint(1, 100),
            'has_description': random.choice([0, 1]),
            'has_location': 0,
            'followers_friends_ratio': random.uniform(0.001, 0.1),
            'tweets_per_day': random.uniform(100, 1000),
            'engagement_ratio': random.uniform(0.001, 0.01),
            'is_verified': 0,
            'has_default_profile': 1,
            'has_default_image': 1
        }
    
    elif any(pattern in username_lower for pattern in ['news', 'media', 'update', 'alert']):
        # Compte média/actualités
        return {
            'followers_count': random.randint(10000, 500000),
            'following_count': random.randint(100, 1000),
            'tweet_count': random.randint(50000, 200000),
            'listed_count': random.randint(50, 500),
            'account_age_days': random.randint(1000, 4000),
            'has_description': 1,
            'has_location': 1,
            'followers_friends_ratio': random.uniform(10, 50),
            'tweets_per_day': random.uniform(20, 100),
            'engagement_ratio': random.uniform(0.05, 0.2),
            'is_verified': random.choice([0, 1]),
            'has_default_profile': 0,
            'has_default_image': 0
        }
    
    else:
        # Compte utilisateur normal
        return {
            'followers_count': random.randint(100, 5000),
            'following_count': random.randint(50, 800),
            'tweet_count': random.randint(100, 5000),
            'listed_count': random.randint(1, 50),
            'account_age_days': random.randint(100, 2000),
            'has_description': random.choice([0, 1]),
            'has_location': random.choice([0, 1]),
            'followers_friends_ratio': random.uniform(0.1, 5),
            'tweets_per_day': random.uniform(0.1, 5),
            'engagement_ratio': random.uniform(0.01, 0.1),
            'is_verified': 0,
            'has_default_profile': random.choice([0, 1]),
            'has_default_image': random.choice([0, 1])
        }

def main():
    st.title("🤖 Twitter Bot Detector - Smart Simulation")
    st.markdown("""
    💡 **Mode Simulation Intelligente**  
    *Les services Nitter sont temporairement indisponibles.  
    Ce mode utilise une simulation réaliste basée sur le pattern du username.*
    """)
    
    # Charger le modèle
    model, scaler, feature_names = load_model()
    
    if model is None:
        st.error("❌ Modèle non chargé")
        return
    
    # Interface principale
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🔍 Analyse de Compte")
        
        username = st.text_input(
            "Nom d'utilisateur Twitter",
            placeholder="elonmusk, newsbot, john_doe...",
            help="Le système détectera automatiquement le type de compte"
        )
        
        if st.button("🎯 Analyser avec Simulation Intelligente", type="primary"):
            if username:
                with st.spinner("🤔 Analyse du pattern du username..."):
                    # Simulation intelligente
                    features = create_smart_simulation(username)
                    
                    # Prédiction
                    prediction, probability = predict_with_model(
                        features, model, scaler, feature_names
                    )
                
                if prediction is not None:
                    display_results(username, prediction, probability, features)
                else:
                    st.error("❌ Erreur lors de la prédiction")
            else:
                st.warning("⚠️ Veuillez entrer un nom d'utilisateur")
    
    with col2:
        st.subheader("ℹ️ À propos")
        st.info("""
        **Types détectés:**
        - 🎭 **Célébrités/Orgas**: @elonmusk, @NASA
        - 🤖 **Bots suspects**: @spambot, @fakeaccount  
        - 📰 **Médias**: @CNN, @BBC
        - 👤 **Utilisateurs normaux**: @john_doe
        
        *Basé sur l'analyse des patterns de usernames*
        """)
    
    # Section démo
    st.markdown("---")
    st.subheader("🎮 Démonstration Rapide")
    
    demo_users = ["elonmusk", "spambot123", "CNN", "random_user_42"]
    cols = st.columns(len(demo_users))
    
    for i, demo_user in enumerate(demo_users):
        with cols[i]:
            if st.button(f"Test {demo_user}", key=f"demo_{i}"):
                features = create_smart_simulation(demo_user)
                prediction, probability = predict_with_model(features, model, scaler, feature_names)
                
                if prediction is not None:
                    prob_bot = probability[1]
                    if prediction == 1:
                        st.error(f"🚨 BOT ({prob_bot:.1%})")
                    else:
                        st.success(f"✅ HUMAIN ({1-prob_bot:.1%})")

def display_results(username, prediction, probability, features):
    """Affiche les résultats"""
    st.markdown("---")
    st.header("📊 Résultats de l'Analyse")
    
    prob_bot = probability[1]
    prob_human = probability[0]
    
    # Résultat principal
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if prediction == 1:
            st.error(f"## 🚨 SUSPICION DE BOT - {prob_bot:.1%}")
            st.warning("Ce compte présente des caractéristiques typiques des bots")
        else:
            st.success(f"## ✅ PROBABLEMENT HUMAIN - {prob_human:.1%}")
            st.info("Ce compte semble être géré par un humain")
    
    with col2:
        st.metric("Score Bot", f"{prob_bot:.1%}")
        st.metric("Score Humain", f"{prob_human:.1%}")
        st.metric("Confiance", f"{max(probability):.1%}")
    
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
        title="Distribution des Probabilités",
        showlegend=False,
        height=300
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Détails de la simulation
    st.subheader("🔍 Caractéristiques Simulées")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("**📈 Métriques:**")
        st.write(f"• Followers: {features['followers_count']:,}")
        st.write(f"• Following: {features['following_count']:,}")
        st.write(f"• Tweets: {features['tweet_count']:,}")
    
    with col2:
        st.write("**📊 Ratios:**")
        st.write(f"• F/Ab: {features['followers_friends_ratio']:.2f}")
        st.write(f"• Tweets/jour: {features['tweets_per_day']:.1f}")
        st.write(f"• Engagement: {features['engagement_ratio']:.2f}")
    
    with col3:
        st.write("**👤 Profile:**")
        st.write(f"• Âge: {features['account_age_days']} jours")
        st.write(f"• Vérifié: {'✅' if features['is_verified'] else '❌'}")
        st.write(f"• Profile défaut: {'✅' if features['has_default_profile'] else '❌'}")

if __name__ == "__main__":
    main()
