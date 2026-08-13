# 🍽️ NutriDine - AI Restaurant Recommendation System

A sophisticated AI-powered restaurant recommendation system with personalized dining suggestions, health-conscious analysis, location-based recommendations, and intelligent machine learning algorithms.

> **Repository split:** this is the restaurant recommendation engine. The AI Health
> Advisor (RAG nutrition analysis) lives in
> [`ai-nutrition-advisor`](https://github.com/DavidGaso1/ai-nutrition-advisor) and the
> multilingual voice agent lives in [`nutrivoice`](https://github.com/DavidGaso1/nutrivoice).

---

## ✨ Key Features

- **🎯 Smart Recommendations** - Hybrid algorithm combining collaborative filtering + content-based filtering
- **📍 Location-Based** - Restaurant recommendations based on user location (Abuja, Nigeria)
- **⏰ Time-Aware** - Cuisine suggestions based on time of day and day of week
- **❤️ Health-Conscious** - Integrates with the AI Health Advisor (separate repo) for personalized nutrition
- **🥗 Menu Analysis** - Analyze restaurant menus for allergens, dietary restrictions, and preferences
- **📊 Real-time Learning** - Learns from user interactions (views, likes, orders, ratings)
- **⚡ High Performance** - < 500ms API response times, optimized database queries

---

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------| 
| **Backend** | FastAPI, SQLAlchemy, PostgreSQL, Uvicorn |
| **Frontend** | React 18, Vite, Tailwind CSS, Zustand |
| **AI/ML** | scikit-learn (collaborative + content-based filtering) |
| **Restaurant Analyzer** | Location filtering, Time-based scoring, Dietary restrictions |
| **DevOps** | Docker, Docker Compose |
| **Database** | PostgreSQL 15+, SQLite (development) |

---

## 📁 Project Structure

```
restaurant-recommender/
├── 📂 data/                        # Consolidated data
│   ├── users.json                  # 58 user profiles (ND-format)
│   ├── restaurants.json            # 72 food items with locations
│   ├── user_preferences.json       # Cuisine preferences
│   └── user_tracking.json          # Activity tracking
├── 📂 frontend/                    # React application
├── 📂 models/                      # ML models & algorithms
│   ├── hybrid_recommender.py       # Hybrid recommendation
│   ├── content_based.py            # Content-based filtering
│   └── collaborative_filtering.py  # CF algorithm
├── 📂 scripts/                     # Utility & deployment scripts
│   ├── init_db.py                  # Database setup
│   └── *.sh                        # Shell scripts
├── 📂 tests/                       # Test files
│   ├── test_api.py
│   └── test_database.py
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
git clone https://github.com/DavidGaso1/restaurant-recommender.git
cd restaurant-recommender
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
| `GET` | `/api/items` | List/search food items |
| `GET` | `/api/users` | List user profiles |

> **Note:** health-analysis endpoints (`/api/analyze/*`, `/api/chat`) were moved to
> [`ai-nutrition-advisor`](https://github.com/DavidGaso1/ai-nutrition-advisor) and
> return `501 Not Implemented` here when that package isn't installed.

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

The RAG-powered nutrition advisor was split into its own repository:

👉 [`ai-nutrition-advisor`](https://github.com/DavidGaso1/ai-nutrition-advisor) — Nigerian food database, allergen detection, personalized advice, and multi-LLM support (Groq + Gemini).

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

# 2. Run the automated test suite (33 tests)
python -m pytest -v

# Manually exercise the restaurant analyzer
python restaurant_analyzer.py
```

---

## ⚙️ Configuration

**Required in `.env`:**
```env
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

- Python 3.9+ (3.11/3.12 recommended)
- PostgreSQL 12+ or SQLite
- Node.js 14+
- 512MB RAM minimum

---

## 📜 License

MIT License

---

## 🙏 Acknowledgments

- Built with FastAPI & React
- scikit-learn for the recommendation engine
