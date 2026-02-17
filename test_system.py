"""
Complete System Validation Test
Tests all components of the Influencer Recommendation System
"""

import sys
import os

def test_imports():
    """Test all required imports"""
    print("\n📦 Testing Imports...")
    try:
        import pandas as pd
        import joblib
        from sklearn.preprocessing import LabelEncoder
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.metrics.pairwise import cosine_similarity
        import streamlit as st
        import plotly.express as px
        print("   ✅ All imports successful")
        return True
    except ImportError as e:
        print(f"   ❌ Import failed: {e}")
        return False

def test_data():
    """Test data loading"""
    print("\n📊 Testing Data Loading...")
    try:
        import pandas as pd
        df = pd.read_csv('data/influencers_clean.csv')
        assert len(df) > 0, "Dataset is empty"
        assert 'name' in df.columns, "Missing 'name' column"
        assert 'category' in df.columns, "Missing 'category' column"
        assert 'followers' in df.columns, "Missing 'followers' column"
        assert 'engagement_rate' in df.columns, "Missing 'engagement_rate' column"
        assert 'budget' in df.columns, "Missing 'budget' column"
        assert 'audience_age' in df.columns, "Missing 'audience_age' column"
        print(f"   ✅ Data loaded: {len(df)} influencers, {len(df.columns)} columns")
        print(f"   ✅ Columns: {', '.join(df.columns)}")
        return True
    except Exception as e:
        print(f"   ❌ Data loading failed: {e}")
        return False

def test_model_files():
    """Test model files exist"""
    print("\n🤖 Testing Model Files...")
    files = {
        'model.pkl': 'Trained RandomForest model',
        'encoders.pkl': 'Category encoders',
        'features.pkl': 'Feature order'
    }
    all_exist = True
    for filename, description in files.items():
        if os.path.exists(filename):
            size = os.path.getsize(filename)
            print(f"   ✅ {filename} ({size} bytes) - {description}")
        else:
            print(f"   ❌ {filename} - NOT FOUND")
            all_exist = False
    return all_exist

def test_recommendation_engine():
    """Test recommendation engine"""
    print("\n🔧 Testing Recommendation Engine...")
    try:
        from recommendation_model import RecommendationEngine, get_available_options
        
        # Load engine
        engine = RecommendationEngine()
        print("   ✅ Engine loaded successfully")
        
        # Get options
        options = get_available_options()
        print(f"   ✅ Categories: {options['categories']}")
        print(f"   ✅ Budgets: {options['budgets']}")
        print(f"   ✅ Age Groups: {options['audience_ages']}")
        
        # Test recommendation
        recommendations = engine.get_recommendations(
            category=options['categories'][0],
            budget=options['budgets'][0],
            audience_age=options['audience_ages'][0],
            followers=1000,
            engagement_rate=5.0,
            top_n=5
        )
        
        print(f"   ✅ Generated {len(recommendations)} recommendations")
        
        # Check required columns
        required_cols = [
            'name', 'followers', 'engagement_rate', 'category', 'budget',
            'audience_age', 'predicted_engagement', 'similarity_score',
            'final_score', 'reason'
        ]
        for col in required_cols:
            if col in recommendations.columns:
                print(f"   ✅ Column '{col}' present")
            else:
                print(f"   ❌ Column '{col}' MISSING")
                return False
        
        # Check top recommendation
        top = recommendations.iloc[0]
        print(f"\n   🏆 Top Recommendation: {top['name']}")
        print(f"      - Final Score: {top['final_score']:.4f}")
        print(f"      - Followers: {int(top['followers']):,}")
        print(f"      - Engagement: {top['engagement_rate']:.2f}%")
        print(f"      - Predicted: {top['predicted_engagement']:.2f}")
        print(f"      - Similarity: {top['similarity_score']:.4f}")
        
        return True
    except Exception as e:
        print(f"   ❌ Recommendation engine test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_feature_consistency():
    """Test feature order consistency"""
    print("\n⚙️ Testing Feature Consistency...")
    try:
        import joblib
        features = joblib.load('features.pkl')
        expected = ['followers', 'category_encoded', 'budget_encoded', 'audience_age_encoded']
        if features == expected:
            print(f"   ✅ Features match: {features}")
            return True
        else:
            print(f"   ❌ Feature mismatch!")
            print(f"      Expected: {expected}")
            print(f"      Got: {features}")
            return False
    except Exception as e:
        print(f"   ❌ Feature test failed: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("🧪 AI INFLUENCER RECOMMENDATION SYSTEM - VALIDATION TEST")
    print("=" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("Data", test_data),
        ("Model Files", test_model_files),
        ("Feature Consistency", test_feature_consistency),
        ("Recommendation Engine", test_recommendation_engine),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"   ❌ {test_name} test error: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! System is ready to use.")
        print("\n🚀 To run the app: streamlit run app.py")
        return 0
    else:
        print("\n⚠️ Some tests failed. Please review the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(run_all_tests())
