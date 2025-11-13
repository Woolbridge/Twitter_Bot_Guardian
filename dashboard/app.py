import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px
import sys
import os

# Ajouter le chemin src pour les imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

# Charger le modèle une fois au début
@st.cache_resource
def load_model():
    try:
        model = joblib.load('models/best_model.joblib')
        scaler_data = joblib.load('models/scaler_with_features.joblib')
        feature_names = scaler_data['feature_names']
        feature_importance = scaler_data.get('feature_importance', {})
        return model, scaler_data['scaler'], feature_names, feature_importance
    except Exception as e:
        st.error(f"Erreur de chargement du modèle: {e}")
        return None, None, None, None

model, scaler, feature_names, feature_importance = load_model()

st.set_page_config(
    page_title="🤖 Twitter Bot Detector", 
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Twitter Bot Detector")
st.markdown("Détectez les comptes bots Twitter avec l'Intelligence Artificielle")

# Sidebar avec informations
with st.sidebar:
    st.header("ℹ️ Informations")
    if model is not None:
        st.success(f"**Modèle chargé**\\n- {len(feature_names)} features")
        
        # Afficher les top features
        if feature_importance:
            top_features = list(feature_importance.get('feature', {}).values())[:3]
            st.info(f"**Top 3 features:**\\n1. {top_features[0]}\\n2. {top_features[1]}\\n3. {top_features[2]}")
    else:
        st.error("Modèle non chargé")
    
    st.markdown("---")
    st.markdown("**Features utilisées:**")
    if feature_names:
        for feature in feature_names:
            st.markdown(f"- {feature}")

if model is None:
    st.error("""
    ❌ **Modèle non trouvé** 
    
    Assurez-vous que:
    - Le modèle est entraîné (`python src/retrain_model.py`)
    - Les fichiers sont dans le dossier `models/`
    """)
else:
    st.success(f"✅ **Modèle chargé avec {len(feature_names)} features!**")
    
    tab1, tab2, tab3 = st.tabs(["🔍 Détection", "📊 Analyse", "🎯 Features"])
    
    with tab1:
        st.header("Analyser un compte Twitter")
        st.markdown("Renseignez les informations du compte à analyser:")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Métriques de base")
            followers = st.number_input("Nombre de followers", min_value=0, value=1000)
            following = st.number_input("Nombre d'amis", min_value=0, value=500)
            tweets = st.number_input("Nombre total de tweets", min_value=0, value=5000)
            listed = st.number_input("Nombre de listes", min_value=0, value=10)
            age_days = st.number_input("Âge du compte (jours)", min_value=1, value=365)
        
        with col2:
            st.subheader("👤 Informations du profil")
            has_description = st.checkbox("Description présente", value=True)
            has_location = st.checkbox("Localisation renseignée", value=True)
            verified = st.checkbox("Compte vérifié 🔒")
            default_profile = st.checkbox("Profile par défaut")
            default_image = st.checkbox("Image par défaut")
        
        # Calculs automatiques
        col1, col2 = st.columns(2)
        with col1:
            followers_ratio = st.number_input(
                "Ratio Followers/Amis", 
                min_value=0.0, 
                value=followers/(following + 1) if following > 0 else 0.0,
                step=0.1,
                help="Calculé automatiquement"
            )
        
        with col2:
            tweets_per_day = st.number_input(
                "Tweets par jour", 
                min_value=0.0, 
                value=tweets/(age_days + 1),
                step=0.1,
                help="Calculé automatiquement"
            )
        
        # Bouton d'analyse
        if st.button("🔍 Analyser le compte", type="primary", use_container_width=True):
            # Préparer les données avec TOUTES les features
            account_data = {
                'followers_count': followers,
                'following_count': following,
                'tweet_count': tweets,
                'listed_count': listed,
                'account_age_days': age_days,
                'has_description': 1 if has_description else 0,
                'has_location': 1 if has_location else 0,
                'followers_friends_ratio': followers_ratio,
                'tweets_per_day': tweets_per_day,
                'is_verified': 1 if verified else 0,
                'has_default_profile': 1 if default_profile else 0,
                'has_default_image': 1 if default_image else 0
            }
            
            # Créer le DataFrame
            features_df = pd.DataFrame([account_data])
            
            # S'assurer d'avoir toutes les features dans le bon ordre
            features_to_use = features_df.reindex(columns=feature_names, fill_value=0)
            
            # Prédiction
            features_scaled = scaler.transform(features_to_use)
            prediction = model.predict(features_scaled)[0]
            probability = model.predict_proba(features_scaled)[0]
            
            prob_bot = probability[1]
            prob_human = probability[0]
            
            # Affichage des résultats
            st.markdown("---")
            st.header("📊 Résultats de l'analyse")
            
            # Alertes colorées
            if prediction == 1:
                st.error(f"## 🚨 BOT DÉTECTÉ - {prob_bot:.1%} de confiance")
            else:
                st.success(f"## ✅ COMPTE HUMAIN - {prob_human:.1%} de confiance")
            
            # Jauge de probabilité
            fig = px.bar(
                x=['Humain', 'Bot'], 
                y=[prob_human, prob_bot],
                color=['Humain', 'Bot'],
                color_discrete_map={'Humain': 'green', 'Bot': 'red'},
                labels={'x': 'Classification', 'y': 'Probabilité'}
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.header("📊 Analyse des Features")
        
        if feature_importance:
            # Créer un graphique d'importance des features
            features = list(feature_importance.get('feature', {}).values())
            importances = list(feature_importance.get('importance', {}).values())
            
            importance_df = pd.DataFrame({
                'Feature': features,
                'Importance': importances
            }).sort_values('Importance', ascending=True)
            
            fig = px.bar(
                importance_df, 
                x='Importance', 
                y='Feature',
                orientation='h',
                title='Importance des Features dans la Détection'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Statistiques descriptives
        st.subheader("📈 Comprendre les Features")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**🔴 Signes de BOT:**")
            st.markdown("- Ratio Followers/Amis < 0.1")
            st.markdown("- Tweets par jour > 50")
            st.markdown("- Âge du compte < 100 jours")
            st.markdown("- Profile et image par défaut")
            st.markdown("- Pas de description/localisation")
        
        with col2:
            st.markdown("**🟢 Signes d'HUMAIN:**")
            st.markdown("- Ratio Followers/Amis > 1.0")
            st.markdown("- Tweets par jour < 10")
            st.markdown("- Âge du compte > 365 jours")
            st.markdown("- Profile personnalisé")
            st.markdown("- Description et localisation présentes")
    
    with tab3:
        st.header("🎯 Détails des Features")
        st.markdown(f"**Nombre total de features: {len(feature_names)}**")
        
        for i, feature in enumerate(feature_names, 1):
            with st.expander(f"{i}. {feature}"):
                if "followers" in feature:
                    st.markdown("**Nombre de followers du compte**")
                elif "following" in feature:
                    st.markdown("**Nombre de comptes suivis**")
                elif "tweet" in feature:
                    st.markdown("**Nombre total de tweets**")
                elif "listed" in feature:
                    st.markdown("**Nombre de listes où le compte apparaît**")
                elif "age" in feature:
                    st.markdown("**Âge du compte en jours**")
                elif "ratio" in feature:
                    st.markdown("**Ratio followers/amis**")
                elif "verified" in feature:
                    st.markdown("**Compte vérifié ou non**")
                elif "default" in feature:
                    st.markdown("**Profile ou image par défaut**")
                elif "description" in feature or "location" in feature:
                    st.markdown("**Présence d'informations de profile**")

# Footer
st.markdown("---")
st.markdown("*Twitter Bot Detector - Projet Machine Learning*")
