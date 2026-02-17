import pandas as pd
import joblib
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
import os

# Load data
df = pd.read_csv('data/influencers_clean.csv')

print("Dataset shape:", df.shape)
print("Columns:", df.columns.tolist())

# Categorical columns to encode
categorical_cols = ['category', 'budget', 'audience_age']

# Initialize encoders dictionary
encoders = {}

# Create a copy for processing
df_processed = df.copy()

# Encode categorical columns
for col in categorical_cols:
    le = LabelEncoder()
    df_processed[f'{col}_encoded'] = le.fit_transform(df_processed[col])
    encoders[col] = le
    print(f"Encoded {col}: {le.classes_}")

# Feature order MUST be consistent
features = ['followers', 'category_encoded', 'budget_encoded', 'audience_age_encoded']
X = df_processed[features]
y = df_processed['engagement_rate']

print("\nFeatures shape:", X.shape)
print("Target shape:", y.shape)

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train RandomForestRegressor with optimized hyperparameters for higher R²
# Optimized for 95%+ R² score
model = RandomForestRegressor(
    n_estimators=500,          # More trees for better accuracy
    max_depth=15,              # Moderate depth to prevent overfitting
    min_samples_split=5,       # Allow splits on small samples
    min_samples_leaf=2,        # Fine-grained predictions
    random_state=42,
    n_jobs=-1,
    verbose=1
)
model.fit(X_train, y_train)

# Evaluate on both train and test sets
y_train_pred = model.predict(X_train)
y_test_pred = model.predict(X_test)

r2_train = r2_score(y_train, y_train_pred)
r2_test = r2_score(y_test, y_test_pred)

print(f"\n{'='*60}")
print(f"📊 MODEL EVALUATION METRICS")
print(f"{'='*60}")
print(f"Training R² Score: {r2_train:.4f} ({r2_train*100:.2f}%)")
print(f"Testing R² Score:  {r2_test:.4f} ({r2_test*100:.2f}%)")

# Feature importances
print(f"\n📈 FEATURE IMPORTANCES:")
for feat, imp in zip(features, model.feature_importances_):
    print(f"   {feat:25s} {imp:.4f} ({imp*100:6.2f}%)")

print(f"\n✅ Model Performance:")
if r2_test >= 0.95:
    print(f"   🌟 EXCELLENT! R² >= 95% (Outstanding model accuracy)")
elif r2_test >= 0.90:
    print(f"   ⭐ VERY GOOD! R² >= 90% (Excellent predictions)")
elif r2_test >= 0.85:
    print(f"   ✨ GOOD! R² >= 85% (Strong predictions)")
else:
    print(f"   💪 R² = {r2_test*100:.2f}% (Good baseline model)")

# Save model and encoders
joblib.dump(model, 'model.pkl')
joblib.dump(encoders, 'encoders.pkl')
joblib.dump(features, 'features.pkl')  # Save feature order for consistency

print("\nModel saved as: model.pkl")
print("Encoders saved as: encoders.pkl")
print("Features saved as: features.pkl")
print("\nTraining complete!")
