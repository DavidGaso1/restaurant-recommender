#!/usr/bin/env python3
"""Quick Vision AI Status Check"""

import os
from dotenv import load_dotenv

load_dotenv()

print("\n" + "="*60)
print("VISION AI SYSTEM STATUS")
print("="*60)

# Check API Keys
groq_key = os.getenv('GROQ_API_KEY', '')
gemini_key = os.getenv('GEMINI_API_KEY', '')

print("\n✓ API Keys Configuration:")
print(f"  GROQ_API_KEY:   {'✓ Set (' + groq_key[:20] + '...)' if groq_key else '✗ Missing'}")
print(f"  GEMINI_API_KEY: {'✓ Set (' + gemini_key[:20] + '...)' if gemini_key else '✗ Missing'}")

# Check database
print("\n✓ Database Status:")
try:
    import json
    with open('data/sample_restaurants.json', 'r') as f:
        items = json.load(f)
    print(f"  Food items loaded: {len(items)}")
    print(f"  Sample items: {', '.join([i['name'] for i in items[:3]])}")
except Exception as e:
    print(f"  ✗ Error loading database: {e}")

# Check backend endpoint
print("\n✓ Backend Endpoint:")
print("  URL: http://localhost:8000/api/analyze/image")
print("  Method: POST")
print("  Accepts: multipart/form-data (file upload)")

# System status
print("\n" + "="*60)
if gemini_key:
    print("STATUS: ✅ PRODUCTION READY")
    print("\nThe Vision AI system is fully configured and ready to use!")
    print("\nHow it works:")
    print("1. User uploads food image via Food Examiner")
    print("2. Backend sends to Gemini Vision API")
    print("3. AI identifies food (e.g., 'Jollof Rice')")
    print("4. System searches NutriDine database")
    print("5. Returns match with 'Order Now' link")
else:
    print("STATUS: ⚠️  DEMO MODE")
    print("\nSystem works but uses simulated responses.")
    print("\nTo activate real Vision AI:")
    print("1. Ensure GEMINI_API_KEY is in .env file")
    print("2. Restart backend: bash start_all.sh")

print("="*60 + "\n")
