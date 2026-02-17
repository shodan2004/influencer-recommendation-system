import streamlit as st
import pandas as pd
import os
from recommendation_model import RecommendationEngine, get_available_options
import plotly.express as px

st.set_page_config(
    page_title="AI Influencer Recommendation System",
    page_icon="⭐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better look
st.markdown("""
    <style>
        .metric-box {
            background-color: #f0f2f6;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }
        .header-title {
            color: #1f77b4;
            font-size: 2.5em;
            font-weight: bold;
            text-align: center;
            margin-bottom: 10px;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 20px;
        }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and cache dataset"""
    return pd.read_csv('data/influencers_clean.csv')

@st.cache_resource
def load_recommendation_engine():
    """Load and cache recommendation engine"""
    try:
        engine = RecommendationEngine()
        return engine
    except FileNotFoundError as e:
        return None

def check_model_exists():
    """Check if trained model and encoders exist"""
    return os.path.exists('model.pkl') and os.path.exists('encoders.pkl')

# Header
st.markdown('<div class="header-title">⭐ AI Influencer Recommendation System</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Find the perfect influencers for your brand</div>', unsafe_allow_html=True)

# Check if model exists
if not check_model_exists():
    st.warning(
        "⚠️ Model not found! Please run `train_model.py` first to train the model.\n\n"
        "Run: `python train_model.py`"
    )
    st.stop()

# Load recommendation engine
engine = load_recommendation_engine()

if engine is None:
    st.error("❌ Failed to load recommendation engine. Please check the model files.")
    st.stop()

# Load dataset
df = load_data()

# Sidebar configuration
st.sidebar.title("🎯 Recommendation Filters")

options = get_available_options()

# Category selection
selected_category = st.sidebar.selectbox(
    "Select Category:",
    options=options['categories'],
    help="Choose the influencer category"
)

# Budget selection
selected_budget = st.sidebar.selectbox(
    "Select Budget Tier:",
    options=options['budgets'],
    help="Choose your budget tier"
)

# Audience age selection
selected_audience_age = st.sidebar.selectbox(
    "Select Audience Age Group:",
    options=options['audience_ages'],
    help="Choose target audience age"
)

# Advanced options (collapsed)
with st.sidebar.expander("⚙️ Advanced Settings"):
    preference_followers = st.slider(
        "Preferred Follower Count:",
        min_value=0,
        max_value=int(df['followers'].max()),
        value=1000,
        step=100,
        help="Reference follower count for similarity comparison"
    )
    
    preference_engagement = st.slider(
        "Preferred Engagement Rate:",
        min_value=0.0,
        max_value=float(df['engagement_rate'].max()),
        value=5.0,
        step=0.5,
        help="Reference engagement rate for similarity comparison"
    )
    
    num_recommendations = st.slider(
        "Number of Recommendations:",
        min_value=1,
        max_value=15,
        value=5,
        step=1
    )

# Main content area
col1, col2 = st.columns([3, 1])

with col1:
    st.subheader("📋 Recommendation Configuration")
    config_text = f"""
    **Selected Filters:**
    - 📁 Category: `{selected_category}`
    - 💰 Budget: `{selected_budget}`
    - 👥 Audience Age: `{selected_audience_age}`
    """
    st.markdown(config_text)

with col2:
    st.subheader("🔧 Status")
    st.info(f"✅ Model Loaded\n✅ Ready to Recommend")

# Recommendation button
if st.button("🚀 Get Recommendations", use_container_width=True, type="primary"):
    with st.spinner("🤔 Analyzing influencers..."):
        try:
            # Get recommendations
            recommendations = engine.get_recommendations(
                category=selected_category,
                budget=selected_budget,
                audience_age=selected_audience_age,
                followers=preference_followers,
                engagement_rate=preference_engagement,
                top_n=num_recommendations
            )
            
            if recommendations.empty:
                st.warning("No recommendations found with the selected criteria.")
            else:
                # Display top score metric
                top_score = recommendations['final_score'].iloc[0]
                top_name = recommendations['name'].iloc[0]
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric(
                        label="🏆 Top Influencer",
                        value=top_name[:20] + "..." if len(top_name) > 20 else top_name
                    )
                
                with col2:
                    st.metric(
                        label="⭐ Best Score",
                        value=f"{top_score:.4f}"
                    )
                
                with col3:
                    st.metric(
                        label="👥 Top Followers",
                        value=f"{int(recommendations['followers'].iloc[0]):,}"
                    )
                
                st.divider()
                
                # Display recommendations table
                st.subheader("📊 Top Recommendations")
                
                # Format dataframe for display
                display_df = recommendations.copy()
                display_df['followers'] = display_df['followers'].astype(int)
                display_df['engagement_rate'] = display_df['engagement_rate'].apply(lambda x: f"{x:.2f}%")
                display_df['predicted_engagement'] = display_df['predicted_engagement'].apply(lambda x: f"{x:.2f}")
                display_df['similarity_score'] = display_df['similarity_score'].apply(lambda x: f"{x:.4f}")
                display_df['final_score'] = display_df['final_score'].apply(lambda x: f"{x:.4f}")
                
                st.dataframe(
                    display_df,
                    use_container_width=True,
                    hide_index=True
                )
                
                st.divider()
                
                # Bar chart - Final scores ranking
                st.subheader("📈 Final Score Rankings")
                
                chart_df = recommendations[['name', 'final_score']].copy()
                chart_df['name'] = chart_df['name'].str[:15] + "..."
                chart_df = chart_df.sort_values('final_score', ascending=True)
                
                fig_bar = px.bar(
                    chart_df,
                    y='name',
                    x='final_score',
                    orientation='h',
                    color='final_score',
                    color_continuous_scale='Viridis',
                    title="Influencer Ranking by Final Score",
                    labels={'final_score': 'Final Score', 'name': 'Influencer'}
                )
                fig_bar.update_layout(
                    height=400,
                    showlegend=False,
                    hovermode='closest'
                )
                st.plotly_chart(fig_bar, use_container_width=True)
                
                st.divider()
                
                # Detailed insights
                st.subheader("🔍 Detailed Analysis")
                
                for idx, (_, row) in enumerate(recommendations.iterrows(), 1):
                    with st.expander(f"#{idx} - {row['name']} (Score: {row['final_score']:.4f})"):
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            st.metric("Followers", f"{int(row['followers']):,}")
                        with col2:
                            st.metric("Engagement Rate", f"{row['engagement_rate']:.2f}%")
                        with col3:
                            st.metric("Category", row['category'])
                        with col4:
                            st.metric("Budget", row['budget'])
                        
                        st.markdown(f"**Age Group:** {row['audience_age']}")
                        st.markdown(f"**Predicted Engagement:** {row['predicted_engagement']:.2f}")
                        st.markdown(f"**Similarity Score:** {row['similarity_score']:.4f}")
                        st.markdown(f"**Reason:** {row['reason']}")
                
                # Download data
                st.divider()
                st.subheader("📥 Export Results")
                
                csv = recommendations.to_csv(index=False)
                st.download_button(
                    label="📥 Download Recommendations as CSV",
                    data=csv,
                    file_name="influencer_recommendations.csv",
                    mime="text/csv"
                )
        
        except Exception as e:
            st.error(f"❌ Error generating recommendations: {str(e)}")
            st.info("Please ensure the model files are properly trained.")

# Footer
st.divider()
st.markdown("""
---
**About this System:**
- 🤖 Uses RandomForest ML model for engagement prediction
- 📊 Hybrid recommendation combining similarity + ML + influence metrics
- 🔒 Safely handles unseen categories
- 📈 Uses Cosine Similarity for profile matching

**How it works:**
1. **Similarity Score (50%)** - Matches user preferences with influencer profiles
2. **ML Prediction (30%)** - Predicts future engagement rate
3. **Influence Score (20%)** - Accounts for followers × engagement rate
""")
