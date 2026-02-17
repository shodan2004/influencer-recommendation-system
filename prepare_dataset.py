"""
Dataset Preparation Script
Transforms Kaggle Instagram Influencers dataset to match our system format
"""

import pandas as pd
import numpy as np
import os

def prepare_instagram_dataset(input_file='Instagramdata.csv', output_file='data/influencers_clean.csv'):
    """
    Transform Kaggle Instagram dataset to required format
    
    Expected columns in input:
    - Name or Username or profile or account
    - Category or Niche or industry
    - Followers or followers or Engagement
    """
    
    print("=" * 60)
    print("📊 DATASET PREPARATION")
    print("=" * 60)
    
    # Check if file exists
    if not os.path.exists(input_file):
        print(f"❌ File not found: {input_file}")
        print("\n📥 Please download from: https://www.kaggle.com/datasets/suayb/instagram-influencers")
        print("   1. Extract the ZIP file")
        print("   2. Find 'Instagramdata.csv' or similar")
        print("   3. Place it in the project root folder")
        return False
    
    # Load data
    print(f"\n📂 Loading: {input_file}")
    df = pd.read_csv(input_file)
    print(f"   Loaded: {len(df)} rows × {len(df.columns)} columns")
    print(f"   Columns: {list(df.columns)}")
    
    # Identify and rename columns
    print("\n🔍 Mapping columns...")
    
    # Create a copy for processing
    df_clean = df.copy()
    
    # Map name column (try common variations)
    name_col = None
    for col in ['Name', 'name', 'Username', 'username', 'profile', 'Profile', 'account', 'Account']:
        if col in df_clean.columns:
            name_col = col
            break
    
    if name_col is None:
        print("   ⚠️ Could not find name column, using first column")
        name_col = df_clean.columns[0]
    
    df_clean['name'] = df_clean[name_col].astype(str)
    print(f"   ✅ Name: {name_col}")
    
    # Map followers column
    followers_col = None
    for col in ['Followers', 'followers', 'follower_count', 'Follower_count']:
        if col in df_clean.columns:
            followers_col = col
            break
    
    if followers_col is None:
        print("   ⚠️ Could not find followers column")
        df_clean['followers'] = 1000  # Default value
    else:
        df_clean['followers'] = pd.to_numeric(df_clean[followers_col], errors='coerce').fillna(1000).astype(int)
        print(f"   ✅ Followers: {followers_col}")
    
    # Map engagement rate
    engagement_col = None
    for col in ['Engagement', 'engagement', 'engagement_rate', 'Engagement_rate', 'engagement %']:
        if col in df_clean.columns:
            engagement_col = col
            break
    
    if engagement_col is None:
        print("   ⚠️ Could not find engagement column, calculating...")
        df_clean['engagement_rate'] = np.random.uniform(1, 10, len(df_clean))
    else:
        # Convert to numeric, handle % sign if present
        df_clean['engagement_rate'] = df_clean[engagement_col].astype(str).str.rstrip('%')
        df_clean['engagement_rate'] = pd.to_numeric(df_clean['engagement_rate'], errors='coerce').fillna(5.0)
        print(f"   ✅ Engagement: {engagement_col}")
    
    # Map category
    category_col = None
    for col in ['Category', 'category', 'Niche', 'niche', 'Industry', 'industry', 'Type', 'type']:
        if col in df_clean.columns:
            category_col = col
            break
    
    if category_col is None:
        print("   ⚠️ Could not find category column, using 'general'")
        df_clean['category'] = 'general'
    else:
        df_clean['category'] = df_clean[category_col].astype(str).fillna('general')
        print(f"   ✅ Category: {category_col}")
    
    # Create budget tiers based on followers
    print("\n💰 Creating budget tiers...")
    def get_budget(followers):
        if followers < 100000:
            return 'low'
        elif followers < 1000000:
            return 'medium'
        else:
            return 'high'
    
    df_clean['budget'] = df_clean['followers'].apply(get_budget)
    print(f"   ✅ Budget distribution:")
    print(f"      Low (< 100k):         {(df_clean['budget'] == 'low').sum()} influencers")
    print(f"      Medium (100k-1M):     {(df_clean['budget'] == 'medium').sum()} influencers")
    print(f"      High (> 1M):          {(df_clean['budget'] == 'high').sum()} influencers")
    
    # Create audience age groups (random, based on engagement patterns)
    print("\n👥 Creating audience age groups...")
    age_groups = ['13-17', '18-25', '25-34', '35-50', '50+']
    
    # Simple heuristic: higher engagement often = younger audience
    engagement_sorted = df_clean['engagement_rate'].rank(pct=True)
    
    def assign_age_group(pct_rank):
        if pct_rank < 0.2:
            return np.random.choice(['13-17', '18-25'], p=[0.3, 0.7])
        elif pct_rank < 0.4:
            return np.random.choice(['18-25', '25-34'], p=[0.6, 0.4])
        elif pct_rank < 0.6:
            return np.random.choice(['25-34', '35-50'], p=[0.6, 0.4])
        elif pct_rank < 0.8:
            return np.random.choice(['35-50', '50+'], p=[0.6, 0.4])
        else:
            return '50+'
    
    df_clean['audience_age'] = engagement_sorted.apply(assign_age_group)
    print(f"   ✅ Age distribution:")
    for age in age_groups:
        count = (df_clean['audience_age'] == age).sum()
        print(f"      {age}: {count} influencers")
    
    # Select and order required columns
    print("\n📋 Selecting final columns...")
    required_cols = ['name', 'category', 'followers', 'engagement_rate', 'budget', 'audience_age']
    df_final = df_clean[required_cols].copy()
    
    # Remove any duplicates by name
    df_final = df_final.drop_duplicates(subset=['name'])
    
    # Remove rows with missing critical data
    df_final = df_final.dropna(subset=['name', 'followers', 'engagement_rate'])
    
    print(f"   ✅ Final shape: {len(df_final)} rows × {len(df_final.columns)} columns")
    
    # Create output directory if needed
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # Save
    print(f"\n💾 Saving to: {output_file}")
    df_final.to_csv(output_file, index=False)
    print(f"   ✅ Saved successfully!")
    
    # Preview
    print("\n👀 Preview (first 5 rows):")
    print(df_final.head().to_string(index=False))
    
    print("\n" + "=" * 60)
    print("✅ DATASET PREPARATION COMPLETE")
    print("=" * 60)
    print("\n🚀 Next steps:")
    print("   1. Run: python train_model.py")
    print("   2. Run: streamlit run app.py")
    print("\n")
    
    return True

if __name__ == "__main__":
    # Try common filenames
    possible_files = ['Instagramdata.csv', 'instagram.csv', 'influencers.csv', 'data.csv']
    
    found = False
    for filename in possible_files:
        if os.path.exists(filename):
            prepare_instagram_dataset(filename)
            found = True
            break
    
    if not found:
        print("\n❌ Could not find dataset file")
        print("\nTried looking for:")
        for f in possible_files:
            print(f"   - {f}")
        print("\n📥 DOWNLOAD INSTRUCTIONS:")
        print("   1. Go to: https://www.kaggle.com/datasets/suayb/instagram-influencers")
        print("   2. Click 'Download'")
        print("   3. Extract the ZIP")
        print("   4. Put CSV file in project root")
        print("   5. Run: python prepare_dataset.py")
