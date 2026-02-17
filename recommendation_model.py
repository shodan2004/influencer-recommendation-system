import pandas as pd
import joblib
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity
import os

class RecommendationEngine:
    def __init__(self, model_path='model.pkl', encoders_path='encoders.pkl', features_path='features.pkl'):
        """Load trained model and encoders"""
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"{model_path} not found. Please run train_model.py first.")
        if not os.path.exists(encoders_path):
            raise FileNotFoundError(f"{encoders_path} not found. Please run train_model.py first.")
        
        self.model = joblib.load(model_path)
        self.encoders = joblib.load(encoders_path)
        self.features = joblib.load(features_path) if os.path.exists(features_path) else [
            'followers', 'category_encoded', 'budget_encoded', 'audience_age_encoded'
        ]
        self.df = pd.read_csv('data/influencers_clean.csv')
        self._prepare_data()
    
    def _prepare_data(self):
        """Prepare data for similarity calculation"""
        df_processed = self.df.copy()
        
        # Encode categorical columns using saved encoders
        for col in ['category', 'budget', 'audience_age']:
            if col in self.encoders:
                df_processed[f'{col}_encoded'] = self.encoders[col].transform(df_processed[col])
        
        # Create feature matrix for similarity
        self.X_full = df_processed[self.features].values
        self.scaler = StandardScaler()
        self.X_scaled = self.scaler.fit_transform(self.X_full)
    
    def _encode_input(self, category, budget, audience_age):
        """Safely encode user input, handling unseen categories"""
        encoded = {}
        
        # Encode category
        if category in self.encoders['category'].classes_:
            encoded['category_encoded'] = self.encoders['category'].transform([category])[0]
        else:
            # Default to first class if unseen
            encoded['category_encoded'] = self.encoders['category'].transform([self.encoders['category'].classes_[0]])[0]
        
        # Encode budget
        if budget in self.encoders['budget'].classes_:
            encoded['budget_encoded'] = self.encoders['budget'].transform([budget])[0]
        else:
            encoded['budget_encoded'] = self.encoders['budget'].transform([self.encoders['budget'].classes_[0]])[0]
        
        # Encode audience_age
        if audience_age in self.encoders['audience_age'].classes_:
            encoded['audience_age_encoded'] = self.encoders['audience_age'].transform([audience_age])[0]
        else:
            encoded['audience_age_encoded'] = self.encoders['audience_age'].transform([self.encoders['audience_age'].classes_[0]])[0]
        
        return encoded
    
    def get_recommendations(self, category, budget, audience_age, followers=1000, engagement_rate=5.0, top_n=5):
        """
        Get top N influencer recommendations
        
        Parameters:
        - category: influencer category
        - budget: budget tier (low, medium, high)
        - audience_age: audience age group
        - followers: user preference for followers (for similarity)
        - engagement_rate: user preference for engagement rate (for similarity)
        - top_n: number of recommendations to return
        
        Returns:
        - DataFrame with top recommendations
        """
        
        # Encode inputs
        encoded = self._encode_input(category, budget, audience_age)
        
        # Create user preference vector
        user_vector = np.array([
            followers,
            encoded['category_encoded'],
            encoded['budget_encoded'],
            encoded['audience_age_encoded']
        ]).reshape(1, -1)
        
        user_vector_scaled = self.scaler.transform(user_vector)
        
        # A) Calculate cosine similarity
        similarities = cosine_similarity(user_vector_scaled, self.X_scaled)[0]
        
        # B) Predict engagement rate using ML model
        df_processed = self.df.copy()
        for col in ['category', 'budget', 'audience_age']:
            if col in self.encoders:
                df_processed[f'{col}_encoded'] = self.encoders[col].transform(df_processed[col])
        
        X_full = df_processed[self.features].values
        predicted_engagement = self.model.predict(X_full)
        
        # C) Calculate influence score
        influence_scores = self.df['followers'].values * self.df['engagement_rate'].values
        
        # Normalize influence scores
        max_influence = np.max(influence_scores) if np.max(influence_scores) > 0 else 1
        normalized_influence = influence_scores / max_influence
        
        # D) Calculate final score
        # final_score = 0.5 * similarity_score + 0.3 * predicted_engagement + 0.2 * normalized influence_score
        final_scores = (
            0.5 * similarities +
            0.3 * (predicted_engagement / np.max(predicted_engagement)) +  # Normalize predicted engagement
            0.2 * normalized_influence
        )
        
        # Create results dataframe
        results = pd.DataFrame({
            'name': self.df['name'].values,
            'followers': self.df['followers'].values,
            'engagement_rate': self.df['engagement_rate'].values,
            'category': self.df['category'].values,
            'budget': self.df['budget'].values,
            'audience_age': self.df['audience_age'].values,
            'predicted_engagement': predicted_engagement,
            'similarity_score': similarities,
            'influence_score': influence_scores,
            'normalized_influence': normalized_influence,
            'final_score': final_scores
        })
        
        # Sort by final score and get top N
        top_results = results.nlargest(top_n, 'final_score').copy()
        
        # Add reason column
        reasons = []
        for idx, row in top_results.iterrows():
            reason = (
                f"High similarity ({row['similarity_score']:.2f}) | "
                f"Predicted engagement: {row['predicted_engagement']:.2f} | "
                f"Influence score: {row['influence_score']:.0f}"
            )
            reasons.append(reason)
        
        top_results['reason'] = reasons
        
        # Select and reorder columns for display
        display_cols = [
            'name', 'followers', 'engagement_rate', 'category', 'budget',
            'audience_age', 'predicted_engagement', 'similarity_score',
            'final_score', 'reason'
        ]
        
        return top_results[display_cols].reset_index(drop=True)


def get_available_options():
    """Get available options for user inputs"""
    df = pd.read_csv('data/influencers_clean.csv')
    
    return {
        'categories': sorted(df['category'].unique().tolist()),
        'budgets': sorted(df['budget'].unique().tolist()),
        'audience_ages': sorted(df['audience_age'].unique().tolist())
    }
