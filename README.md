# 🍽️ NutriDine - AI Restaurant Recommendation System

A sophisticated AI-powered restaurant recommendation system with personalized dining suggestions, health-conscious analysis, location-based recommendations, and intelligent machine learning algorithms.

---

## ✨ Key Features

- **🎯 Smart Recommendations** - Hybrid algorithm combining collaborative filtering + content-based filtering
- **📍 Location-Based** - Restaurant recommendations based on user location (Abuja, Nigeria)
- **⏰ Time-Aware** - Cuisine suggestions based on time of day and day of week
- **❤️ Health-Conscious** - AI Health Advisor with RAG (Retrieval-Augmented Generation) for personalized nutrition
- **🥗 Menu Analysis** - Analyze restaurant menus for allergens, dietary restrictions, and preferences
- **📊 Real-time Learning** - Learns from user interactions (views, likes, orders, ratings)
- **⚡ High Performance** - < 500ms API response times, optimized database queries

---

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------| 
| **Backend** | FastAPI, SQLAlchemy, PostgreSQL, Uvicorn |
| **Frontend** | React 18, Vite, Tailwind CSS, Zustand |
| **AI/ML** | Groq API, Google Gemini, ChromaDB (RAG), FastEmbed |
| **Restaurant Analyzer** | Location filtering, Time-based scoring, Dietary restrictions |
| **DevOps** | Docker, Docker Compose |
| **Database** | PostgreSQL 15+, SQLite (development) |

---

## 📁 Project Structure

```
restaurant-recommendation-system/
├── 📂 AI-Health-Advisor/           # RAG-based nutrition advisor
│   └── Code/
│       ├── ai_health_advisor.py    # Main health advisor
│       ├── vector_db_rag.py        # RAG engine
│       └── data/                   # Nutrition knowledge base
├── 📂 config/                      # Configuration files
├── 📂 data/                        # Consolidated data
│   ├── users.json                  # 58 user profiles (ND-format)
│   ├── restaurants.json            # 72 food items with locations
│   ├── user_preferences.json       # Cuisine preferences
│   └── user_tracking.json          # Activity tracking
├── 📂 frontend/                    # React application
├── 📂 models/                      # ML models & algorithms
│   ├── hybrid_recommender.py       # Hybrid recommendation
│   ├── ai_health_advisor.py        # AI advisor wrapper
│   └── collaborative_filtering.py  # CF algorithm
├── 📂 scripts/                     # Utility & deployment scripts
│   ├── consolidate_data.py         # Data migration
│   ├── init_db.py                  # Database setup
│   └── *.sh                        # Shell scripts
├── 📂 tests/                       # Test files
│   ├── test_api.py
│   ├── test_database.py
│   └── test_ai_advisor.py
├── 📂 utils/                       # Utility modules
├── api.py                          # FastAPI application
├── restaurant_analyzer.py          # Location/time-based analyzer
├── models_db.py                    # Database ORM models
└── requirements.txt                # Python dependencies
```

---

## ⚡ Quick Start

### Prerequisites
```bash
Python 3.8+ | PostgreSQL 12+ | Node.js 14+
```

### Installation

```bash
# 1. Clone and setup
git clone <repository>
cd restaurant-recommendation-system
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
# Create a .env with the keys listed under ⚙️ Configuration below.
# No .env is committed to the repo for security.

# 4. Initialize and seed the SQLite database (development)
python scripts/init_db.py

# 5. Start backend
uvicorn api:app --reload

# 6. Start frontend (new terminal)
cd frontend && npm install && npm run dev
```

### Access
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/docs

---

## 🔌 API Endpoints

### Restaurant Analyzer (NEW)

| Method | Endpoint | Purpose |
|--------|----------|---------| 
| `POST` | `/api/restaurant/recommend` | Location-based restaurant recommendations |
| `POST` | `/api/cuisine/suggest` | Time/day-based cuisine suggestions |
| `GET` | `/api/restaurant/{name}/analyze/{user_id}` | Menu safety analysis |
| `GET` | `/api/users/{user_id}/health-profile` | Enhanced user health profile |

### Core Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/health` | Server health check |
| `POST` | `/api/recommendations` | Get personalized recommendations |
| `POST` | `/api/analyze/food` | AI health analysis of food |
| `POST` | `/api/analyze/image` | Food recognition from image |
| `POST` | `/api/chat` | Chat with AI Health Advisor |

---

## 🎯 Restaurant Analyzer

The new `RestaurantAnalyzer` provides intelligent recommendations:

```python
from restaurant_analyzer import RestaurantAnalyzer, LocationQuery

analyzer = RestaurantAnalyzer()

# Location-based recommendations
location = LocationQuery(latitude=9.0765, longitude=7.3986, max_distance_km=10)
result = analyzer.recommend_restaurants("ND-001", location, top_n=5)

# Time-based cuisine suggestions
cuisines = analyzer.recommend_cuisine_by_time("ND-001", time_override=19)

# Menu analysis for allergens
analysis = analyzer.analyze_menu_for_user("Mama Put Kitchen", "ND-001")
```

### Features:
- **Location Filtering** - Uses Haversine formula for distance calculation
- **Dietary Restrictions** - Checks allergies and preferences
- **Time-Aware Scoring** - Breakfast/lunch/dinner/snack recommendations
- **Weekend Boost** - Special weekend cuisine preferences

---

## 🧠 AI Health Advisor

RAG-powered nutrition advisor with:

- **Nigerian Food Database** - Comprehensive nutrition data
- **Allergen Detection** - With severity levels and hidden sources
- **Personalized Advice** - Based on health goals and preferences
- **Multi-LLM Support** - Groq and Gemini APIs

---

## 📊 Data Structure

### Users (58 profiles)
```json
{
  "user_id": "ND-001",
  "first_name": "Sani",
  "location": { "city": "Abuja", "neighborhood": "Wuse" },
  "health_profile": {
    "bmi": 26.8,
    "health_goals": ["Build muscle"],
    "food_allergies": [{"allergen": "Nuts", "severity": "high"}]
  }
}
```

### Restaurants (72 items with Abuja locations)
```json
{
  "item_id": "food_023",
  "name": "Jollof Rice with Chicken",
  "restaurant": "Mama Put Kitchen",
  "location": {
    "city": "Abuja",
    "neighborhood": "Wuse",
    "coordinates": {"lat": 9.0765, "lng": 7.3986}
  }
}
```

---

## 🧪 Running Tests

```bash
# 1. Seed a throwaway SQLite database (tests need sample data)
python scripts/init_db.py

# 2. Run the automated test suite (36 tests)
python -m pytest -v

# Manually exercise the restaurant analyzer
python restaurant_analyzer.py
```

> **Note:** `tests/test_ai_advisor.py` is a manual smoke script that calls
> Groq/Gemini directly and is excluded from the automated suite. The automated
> suite covers the rule-based health analysis paths without API keys.

---

## ⚙️ Configuration

**Required in `.env`:**
```env
# AI APIs
GROQ_API_KEY=your_groq_key
GEMINI_API_KEY=your_gemini_key

# Database
DATABASE_URL=postgresql://user:pass@localhost/restaurant_recommendation

# Application
ENVIRONMENT=development
DEBUG=true
```

---

## 🚀 Deployment

```bash
# Docker
docker-compose up -d

# Scripts (in scripts/ folder)
./scripts/start_all.sh
./scripts/deploy.sh
```

---

## 📋 Requirements

- Python 3.8+ (3.12 recommended for PyTorch support)
- PostgreSQL 12+ or SQLite
- Node.js 14+
- 512MB RAM minimum

---

## 📜 License

MIT License

---

## 🙏 Acknowledgments

- AI-powered analysis by Groq & Google Gemini
- ChromaDB for vector storage
- FastEmbed for embeddings
- Built with FastAPI & React
