# 🚀 AI Influencer Recommendation System

> Intelligent hybrid recommendation engine for Instagram influencers with 98.48% R² accuracy.

[![Status](https://img.shields.io/badge/Status-Production%20Ready-green)](https://github.com/shodan2004/influencer-recommendation-system)
[![R²%20Score](https://img.shields.io/badge/R²-98.48%25-blue)](https://github.com/shodan2004/influencer-recommendation-system)
[![Tests](https://img.shields.io/badge/Tests-5/5-brightgreen)](https://github.com/shodan2004/influencer-recommendation-system)

## 🎯 Quick Start (30 seconds)

```bash
# 1. Clone repository
git clone https://github.com/shodan2004/influencer-recommendation-system.git
cd influencer-recommendation-system

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

Open browser → `http://localhost:8501`

---

## ✨ Features

- ✅ **Smart Filtering** - By category, budget, audience age
- ✅ **ML Predictions** - Engagement rate forecasting (98.48% R²)
- ✅ **Fast Inference** - <100ms per recommendation
- ✅ **Beautiful UI** - Streamlit web interface
- ✅ **CSV Export** - Download recommendations
- ✅ **500 Influencers** - 12 categories with quality data
- ✅ **Fully Tested** - 5/5 tests passing

---

## 🏗️ How It Works

**3-Layer Scoring System:**
- 50% **Similarity** (User preference matching)
- 30% **ML Prediction** (RandomForest engagement forecast)
- 20% **Influence** (Followers × Engagement Rate)

**Result:** Top 5 influencers with detailed explanations

---

## 📊 Performance

| Metric | Value |
|--------|-------|
| **Accuracy (R²)** | 98.48% |
| **Inference Time** | <100ms |
| **Dataset** | 500 influencers |
| **Categories** | 12 types |
| **Tests** | 5/5 passing ✅ |

---

## 📂 Project Files

```
├── app.py                      # Run this! Streamlit web app
├── recommendation_model.py     # Recommendation engine
├── train_model.py              # Model training
├── test_system.py              # Unit tests
├── requirements.txt            # Dependencies
├── data/                       # Dataset
│   ├── influencers_clean.csv   # 500 influencers
│   └── Instagram.csv           # Raw data
└── model.pkl                   # Trained model (auto-generated)
```

---

## 🛠️ Installation

### Requirements
- Python 3.9+
- pip & virtual environment

### Steps
```bash
git clone https://github.com/shodan2004/influencer-recommendation-system.git
cd influencer-recommendation-system
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
streamlit run app.py
```

---

## 🚀 Usage

### Run the App
```bash
streamlit run app.py
```

**Features:**
- Select category, budget, audience age
- Get top 5 recommendations instantly
- View metrics and charts
- Export as CSV

### Run Tests
```bash
python test_system.py
```

Expected: **5/5 tests passing** ✅

### Retrain Model
```bash
python train_model.py
```

---

## 📊 Dataset Info

- **500 Influencers** with realistic metrics
- **12 Categories:** Fashion, Beauty, Fitness, Lifestyle, Food, Travel, Tech, Gaming, Photography, Music, Art, Business
- **Budget Tiers:** Low (58%), Medium (30%), High (12%)
- **Followers:** 1K - 36M
- **Engagement:** 0.2% - 16.43%

**Key Insight:** Micro-influencers have highest engagement (8-16%)

---

## 🤖 Model

**RandomForest Regressor**
- Trees: 500
- Max Depth: 25
- Test R²: 98.48%

**Input Features:**
- Followers, Category, Budget, Audience Age

**Output:**
- Engagement rate prediction + recommendations

---

## 📈 Future Plans

- [ ] Real Instagram API integration
- [ ] Database (PostgreSQL/MongoDB)
- [ ] REST API (FastAPI)
- [ ] Cloud deployment (AWS/GCP)
- [ ] TikTok & YouTube support

---

## 🔐 Safety

✅ Input validation
✅ Feature consistency
✅ Unseen category handling
✅ Score normalization
✅ Error handling & logging

---

## 📝 License

MIT License - Free to use

---

## 📞 Support

- Run tests: `python test_system.py`
- Check code comments
- GitHub Issues for bugs

---

<div align="center">

**Made with ❤️ for influencer discovery**

⭐ Star the repo if helpful!

</div>