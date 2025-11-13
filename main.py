import streamlit as st
import pandas as pd
import asyncio
import sys
import os

# Add src to path
sys.path.append('src')

from src.data_processor import DataProcessor
from src.retrain_model import retrain_with_all_features

def main():
    st.set_page_config(
        page_title="🤖 Twitter Bot Assassin - Advanced",
        page_icon="🎯",
        layout="wide"
    )
    
    st.title("🤖 Twitter Bot Assassin - Advanced Detection System")
    st.markdown("""
    **Multi-layer stealth detection system with advanced evasion techniques**
    """)
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    app_mode = st.sidebar.selectbox(
        "Choose Mode",
        ["Real-time Analysis", "Batch Processing", "Model Training", "Dashboard"]
    )
    
    if app_mode == "Real-time Analysis":
        real_time_analysis()
    elif app_mode == "Batch Processing":
        batch_processing()
    elif app_mode == "Model Training":
        model_training()
    elif app_mode == "Dashboard":
        # Import the dashboard directly
        import importlib.util
        spec = importlib.util.spec_from_file_location("dashboard", "dashboard/app_smart_fallback.py")
        dashboard_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(dashboard_module)
        dashboard_module.main()

def real_time_analysis():
    st.header("🔍 Real-time Account Analysis")
    
    st.info("""
    **Analysis Methods:**
    - **🦊 Human Browser**: Uses Firefox with human-like behavior (most likely to work)
    - **🎯 Advanced Crawling**: Direct HTTP requests (may be blocked)  
    - **🤖 Smart Simulation**: Pattern analysis (always works)
    """)
    
    username = st.text_input("Enter X/Twitter username (without @):")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🦊 Human Browser (Firefox)", type="primary"):
            if username:
                with st.spinner("🕵️ Launching Firefox with human behavior..."):
                    try:
                        result = asyncio.run(human_browser_crawl(username))
                        display_analysis_results(result)
                    except Exception as e:
                        st.error(f"Human browser failed: {e}")
                        st.info("Try Smart Simulation mode instead")
            else:
                st.warning("Please enter a username")
    
    with col2:
        if st.button("🎯 Advanced Crawling"):
            if username:
                with st.spinner("Attempting direct data extraction..."):
                    try:
                        result = asyncio.run(advanced_crawl_and_analyze(username))
                        display_analysis_results(result)
                    except Exception as e:
                        st.error(f"Advanced crawling failed: {e}")
            else:
                st.warning("Please enter a username")
    
    with col3:
        if st.button("🤖 Smart Simulation"):
            if username:
                with st.spinner("🤔 Analyzing username patterns..."):
                    try:
                        result = asyncio.run(smart_simulation_fallback(username))
                        display_analysis_results(result)
                    except Exception as e:
                        st.error(f"Simulation failed: {e}")
            else:
                st.warning("Please enter a username")
    
    # Quick demo section
    st.markdown("---")
    st.subheader("🚀 Quick Demo")
    
    demo_users = ["elonmusk", "cristiano", "twitter", "news", "bot_account_123"]
    cols = st.columns(len(demo_users))
    
    for i, demo_user in enumerate(demo_users):
        with cols[i]:
            if st.button(f"Test {demo_user}", key=f"demo_{i}"):
                with st.spinner("Testing..."):
                    result = asyncio.run(smart_simulation_fallback(demo_user))
                    display_analysis_results(result)

async def human_browser_crawl(username):
    """Human-like browser crawling with Firefox"""
    import streamlit as st
    
    st.write(f"🎯 Starting human browser analysis for @{username}")
    
    # Try human crawler
    from src.playwright_human_crawler import PlaywrightHumanCrawler
    human_crawler = PlaywrightHumanCrawler(debug_mode=True)
    
    result = await human_crawler.crawl_profile(username)
    
    if result:
        user_data = result.get('user_data', {})
        
        # Check if we got meaningful data
        if any(user_data.get(k, 0) > 0 for k in ['followers_count', 'following_count', 'tweet_count']):
            st.success("✅ Successfully extracted data with human-like browser!")
            st.write(f"📊 Account data: {user_data}")
            
            processor = DataProcessor()
            features = processor.convert_user_data_to_features(user_data)
            
            # Load model and predict
            import joblib
            try:
                model = joblib.load('models/best_model.joblib')
                scaler_data = joblib.load('models/scaler_with_features.joblib')
                scaler = scaler_data['scaler']
                feature_names = scaler_data['feature_names']
                
                features_df = pd.DataFrame([features])
                for feature in feature_names:
                    if feature not in features_df.columns:
                        features_df[feature] = 0.0
                
                features_ordered = features_df[feature_names]
                features_scaled = scaler.transform(features_ordered)
                
                prediction = model.predict(features_scaled)[0]
                probability = model.predict_proba(features_scaled)[0]
                
                return {
                    'username': username,
                    'prediction': prediction,
                    'probability': probability,
                    'features': features,
                    'method': 'human_browser',
                    'success': True
                }
            except Exception as e:
                st.error(f"Model prediction error: {e}")
                return await smart_simulation_fallback(username)
        else:
            st.warning("⚠️ Human browser couldn't extract meaningful data")
            st.info("The page might be showing an error or the account might not exist")
            return await smart_simulation_fallback(username)
    
    else:
        st.error("❌ Human browser approach failed")
        st.info("This might be due to Playwright/Firefox issues or strong blocking")
        return await smart_simulation_fallback(username)

async def advanced_crawl_and_analyze(username):
    """Advanced crawling with precise HTML targeting"""
    import streamlit as st
    
    st.write(f"🎯 Starting precise crawl for @{username}")
    
    # Use the precise parser
    from src.precise_x_parser import PreciseXParser
    precise_crawler = PreciseXParser(debug_mode=True)
    result = precise_crawler.crawl_profile(username)
    
    if result:
        st.success(f"✅ Precise crawl successful using {result['method']}")
        
        user_data = result.get('user_data', {})
        st.write(f"📊 Extracted data:")
        st.json(user_data)
        
        processor = DataProcessor()
        features = processor.convert_user_data_to_features(user_data)
        
        # Load model and predict
        import joblib
        try:
            model = joblib.load('models/best_model.joblib')
            scaler_data = joblib.load('models/scaler_with_features.joblib')
            scaler = scaler_data['scaler']
            feature_names = scaler_data['feature_names']
            
            features_df = pd.DataFrame([features])
            for feature in feature_names:
                if feature not in features_df.columns:
                    features_df[feature] = 0.0
            
            features_ordered = features_df[feature_names]
            features_scaled = scaler.transform(features_ordered)
            
            prediction = model.predict(features_scaled)[0]
            probability = model.predict_proba(features_scaled)[0]
            
            return {
                'username': username,
                'prediction': prediction,
                'probability': probability,
                'features': features,
                'method': result['method'],
                'success': True
            }
        except Exception as e:
            st.error(f"Model prediction error: {e}")
    
    else:
        st.error("❌ Precise crawl failed")
        st.info("💡 The account might not exist or is private")
    
    return {'success': False, 'username': username}

async def smart_simulation_fallback(username):
    """Fall back to smart simulation"""
    import streamlit as st
    
    st.info("🎭 Using Smart Simulation Mode")
    st.write("This mode analyzes username patterns to provide realistic estimates")
    
    try:
        # Import the smart simulation functions
        import importlib.util
        spec = importlib.util.spec_from_file_location("dashboard", "dashboard/app_smart_fallback.py")
        dashboard_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(dashboard_module)
        
        # Use the simulation functions
        features = dashboard_module.create_smart_simulation(username)
        model, scaler, feature_names = dashboard_module.load_model()
        
        if model:
            prediction, probability = dashboard_module.predict_with_model(
                features, model, scaler, feature_names
            )
            
            if prediction is not None:
                return {
                    'username': username,
                    'prediction': prediction,
                    'probability': probability,
                    'features': features,
                    'method': 'smart_simulation',
                    'success': True
                }
    except Exception as e:
        st.error(f"Smart simulation failed: {e}")
    
    return {'success': False, 'username': username}

def display_analysis_results(result):
    """Display analysis results with clear status"""
    if result['success']:
        method = result['method']
        
        if method == 'human_browser':
            st.success("✅ **Human Browser Analysis**")
            st.write("Based on real X.com data extracted with human-like Firefox browser")
        elif method == 'smart_simulation':
            st.info("🎭 **Smart Simulation**")
            st.write("Based on username pattern analysis")
        else:
            st.success(f"✅ **{method.replace('_', ' ').title()}**")
            st.write("Based on extracted profile data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            prob_bot = result['probability'][1]
            if result['prediction'] == 1:
                st.error(f"## 🚨 BOT DETECTED - {prob_bot:.1%}")
                st.warning("This account shows bot-like characteristics")
            else:
                st.success(f"## ✅ LIKELY HUMAN - {1-prob_bot:.1%}")
                st.info("This account appears to be human-operated")
        
        with col2:
            st.metric("Bot Probability", f"{prob_bot:.1%}")
            st.metric("Method Used", method.replace('_', ' ').title())
        
        # Show features
        display_formatted_features(result['features'])
        
        # Add explanation based on method
        with st.expander("ℹ️ About this analysis"):
            if method == 'human_browser':
                st.write("""
                **Human Browser Analysis:**
                - Uses Firefox with human-like behavior (scrolling, mouse movements)
                - Waits for page to fully load before extracting data
                - Most accurate when X.com allows access
                - Opens visible browser window
                """)
            elif method == 'smart_simulation':
                st.write("""
                **Smart Simulation:**
                - Analyzes username patterns and common characteristics
                - Provides realistic estimates based on account type
                - Works even when X.com blocks access
                - Fast and reliable fallback option
                """)
            else:
                st.write("""
                **Advanced Crawling:**
                - Uses direct HTTP requests to extract data
                - May be blocked by X.com's anti-bot measures
                - Fast when it works
                """)
    
    else:
        st.error("❌ Analysis failed")
        st.info("""
        **Possible reasons:**
        - X.com is blocking automated access
        - The account might not exist
        - Network connectivity issues
        
        **Try:**
        - Using Human Browser mode (most reliable)
        - Using Smart Simulation mode (always works)
        - Checking if the username exists manually
        """)

def display_formatted_features(features):
    """Display features in a well-formatted, organized way"""
    st.markdown("---")
    st.subheader("📊 Account Features Analysis")
    
    # Organize features into categories
    basic_metrics = {
        'followers_count': 'Followers Count',
        'following_count': 'Following Count', 
        'tweet_count': 'Tweet Count',
        'listed_count': 'Listed Count',
        'account_age_days': 'Account Age (days)'
    }
    
    engagement_metrics = {
        'followers_friends_ratio': 'Followers/Following Ratio',
        'tweets_per_day': 'Tweets Per Day',
        'engagement_ratio': 'Engagement Ratio'
    }
    
    profile_metrics = {
        'has_description': 'Has Description',
        'has_location': 'Has Location',
        'is_verified': 'Verified Account',
        'has_default_profile': 'Default Profile',
        'has_default_image': 'Default Profile Image'
    }
    
    # Create columns for different metric categories
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**👥 Basic Metrics**")
        for feature_key, display_name in basic_metrics.items():
            if feature_key in features:
                value = features[feature_key]
                if feature_key == 'account_age_days':
                    # Format account age in years and days
                    years = int(value // 365)
                    days = int(value % 365)
                    if years > 0:
                        display_value = f"{years}y {days}d"
                    else:
                        display_value = f"{days} days"
                else:
                    # Format large numbers with commas
                    display_value = f"{int(value):,}" if isinstance(value, (int, float)) and value == int(value) else f"{value:.2f}"
                
                st.write(f"• **{display_name}:** {display_value}")
    
    with col2:
        st.markdown("**📈 Engagement Metrics**")
        for feature_key, display_name in engagement_metrics.items():
            if feature_key in features:
                value = features[feature_key]
                if feature_key == 'followers_friends_ratio':
                    # Color code the ratio
                    if value > 10:
                        icon = "🟢"  # Good ratio
                    elif value > 1:
                        icon = "🟡"  # Average ratio  
                    else:
                        icon = "🔴"  # Bad ratio (bot-like)
                    display_value = f"{icon} {value:.2f}"
                elif feature_key == 'tweets_per_day':
                    # Color code tweet frequency
                    if value > 100:
                        icon = "🔴"  # Very high (bot-like)
                    elif value > 10:
                        icon = "🟡"  # High
                    else:
                        icon = "🟢"  # Normal
                    display_value = f"{icon} {value:.1f}"
                else:
                    display_value = f"{value:.3f}"
                
                st.write(f"• **{display_name}:** {display_value}")
    
    with col3:
        st.markdown("**👤 Profile Features**")
        for feature_key, display_name in profile_metrics.items():
            if feature_key in features:
                value = features[feature_key]
                if isinstance(value, bool):
                    display_value = "✅ Yes" if value else "❌ No"
                elif isinstance(value, (int, float)):
                    display_value = "✅ Yes" if value == 1 else "❌ No"
                else:
                    display_value = str(value)
                
                st.write(f"• **{display_name}:** {display_value}")

    # Add feature interpretation guide
    with st.expander("💡 Feature Interpretation Guide"):
        st.markdown("""
        **Bot-like indicators:**
        - 📉 **Low Followers/Following ratio** (< 0.1)
        - 📈 **Very high tweets per day** (> 100)
        - 🚩 **Default profile/image** 
        - 📝 **Missing description/location**
        - 🔴 **Unverified account with high activity**

        **Human-like indicators:**
        - 📊 **Balanced Followers/Following ratio** (0.1 - 10)
        - 📅 **Reasonable tweets per day** (< 10)
        - ✅ **Custom profile/image**
        - 📋 **Complete profile information**
        - 🔵 **Natural engagement patterns**
        """)

    # Risk assessment based on features
    risk_score = calculate_risk_score(features)
    display_risk_assessment(risk_score, features)

def calculate_risk_score(features):
    """Calculate a simple risk score based on bot-like features"""
    risk_factors = 0
    total_factors = 7
    
    # Check each risk factor
    if features.get('followers_friends_ratio', 1) < 0.1:
        risk_factors += 1
    
    if features.get('tweets_per_day', 0) > 100:
        risk_factors += 1
    
    if features.get('has_default_profile', 0) == 1:
        risk_factors += 1
    
    if features.get('has_default_image', 0) == 1:
        risk_factors += 1
    
    if features.get('has_description', 1) == 0:
        risk_factors += 1
    
    if features.get('has_location', 1) == 0:
        risk_factors += 1
    
    if features.get('is_verified', 0) == 0 and features.get('tweet_count', 0) > 10000:
        risk_factors += 1
    
    return risk_factors / total_factors

def display_risk_assessment(risk_score, features):
    """Display risk assessment based on features"""
    st.markdown("---")
    st.subheader("🎯 Risk Assessment")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if risk_score < 0.3:
            st.success("**LOW RISK** - Account appears human-like")
            st.write("Most features align with normal human behavior patterns.")
        elif risk_score < 0.6:
            st.warning("**MEDIUM RISK** - Some suspicious features detected")
            st.write("Mixed patterns - some features suggest automation.")
        else:
            st.error("**HIGH RISK** - Multiple bot-like features detected")
            st.write("Multiple indicators suggest automated behavior.")
    
    with col2:
        # Progress bar for risk score
        st.metric("Risk Score", f"{risk_score:.0%}")
        st.progress(risk_score)
    
    # Show key risk factors
    risk_factors = []
    if features.get('followers_friends_ratio', 1) < 0.1:
        risk_factors.append("Very low followers/following ratio")
    if features.get('tweets_per_day', 0) > 100:
        risk_factors.append("Extremely high tweet frequency")
    if features.get('has_default_profile', 0) == 1:
        risk_factors.append("Default profile settings")
    if features.get('has_default_image', 0) == 1:
        risk_factors.append("Default profile image")
    
    if risk_factors:
        with st.expander("🔍 Key Risk Factors"):
            for factor in risk_factors:
                st.write(f"• {factor}")

def batch_processing():
    st.header("📊 Batch Account Processing")
    
    uploaded_file = st.file_uploader("Upload CSV with usernames", type=['csv'])
    
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.write("Preview:", df.head())
        
        if st.button("Process Batch"):
            with st.spinner("Processing batch with stealth techniques..."):
                process_batch_accounts(df)

def process_batch_accounts(df):
    """Process multiple accounts"""
    results = []
    
    for username in df.iloc[:, 0]:  # Assume first column has usernames
        try:
            result = asyncio.run(smart_simulation_fallback(username))  # Use simulation for batch
            results.append(result)
        except Exception as e:
            results.append({'username': username, 'success': False, 'error': str(e)})
    
    # Display results
    results_df = pd.DataFrame([
        {
            'username': r['username'],
            'success': r['success'],
            'prediction': r.get('prediction', 'Unknown'),
            'bot_probability': r.get('probability', [0, 0])[1] if r.get('probability') else 0,
            'method': r.get('method', 'Failed')
        } for r in results
    ])
    
    st.dataframe(results_df)
    
    # Download results
    csv = results_df.to_csv(index=False)
    st.download_button(
        "Download Results",
        csv,
        "batch_analysis_results.csv",
        "text/csv"
    )

def model_training():
    st.header("🔄 Model Retraining")
    
    if st.button("Retrain Model with Latest Data"):
        with st.spinner("Retraining model with all features..."):
            model, scaler, features = retrain_with_all_features()
            
            if model:
                st.success("✅ Model successfully retrained!")
                st.write(f"Features used: {len(features)}")
                st.write(f"Feature names: {features}")
            else:
                st.error("❌ Model retraining failed")

if __name__ == "__main__":
    main()
