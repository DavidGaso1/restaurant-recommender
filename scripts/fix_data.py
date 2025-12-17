import json
import os

# Read the current data
with open('data/sample_restaurants.json', 'r') as f:
    items = json.load(f)

# Track unique items
unique_items = {}
cleaned_items = []

for item in items:
    item_id = item.get('item_id')
    name = item.get('name')
    
    # Create a unique key
    key = f"{item_id}_{name}"
    
    if key not in unique_items:
        unique_items[key] = item
        cleaned_items.append(item)

# Renumber items sequentially
for i, item in enumerate(cleaned_items, 1):
    item['item_id'] = f"food_{i:03d}"

print(f"Original items: {len(items)}")
print(f"Cleaned items: {len(cleaned_items)}")
print(f"Duplicates removed: {len(items) - len(cleaned_items)}")

# Save cleaned data
with open('data/sample_restaurants.json', 'w') as f:
    json.dump(cleaned_items, f, indent=2)

print("\n Data cleaned successfully!")
print("Run 'python app.py' to test the fixed system")
