import pandas as pd
import json
import os

# Download URLs from Explore Agent
urls = [
    "https://huggingface.co/datasets/jacktol/usda-branded-food-data/resolve/main/data/train-00000-of-00002.parquet",
    "https://huggingface.co/datasets/jacktol/usda-branded-food-data/resolve/main/data/train-00001-of-00002.parquet"
]

# Column names from Explore Agent
FOOD_NAME_COL = 'FOOD_NAME'
CALORIES_COL = 'ENERGY (KCAL)'
PROTEIN_COL = 'PROTEIN (G)'
FAT_COL = 'TOTAL LIPID (FAT) (G)'
CARBS_COL = 'CARBOHYDRATE, BY DIFFERENCE (G)'

print("Downloading and processing Parquet files...")

dfs = []
for i, url in enumerate(urls):
    print(f"Downloading shard {i+1}/2...")
    df = pd.read_parquet(url)
    print(f"  Loaded {len(df)} rows")
    # Keep only needed columns
    cols = [FOOD_NAME_COL, CALORIES_COL, PROTEIN_COL, FAT_COL, CARBS_COL]
    df = df[cols].copy()
    dfs.append(df)

print("\nConcatenating shards...")
combined = pd.concat(dfs, ignore_index=True)
print(f"Total rows: {len(combined)}")

print("\nNormalizing food names...")
# Normalize: lowercase, strip whitespace
combined['normalized_name'] = combined[FOOD_NAME_COL].str.lower().str.strip()

print("Deduplicating by normalized name (keeping first occurrence)...")
combined = combined.drop_duplicates(subset=['normalized_name'], keep='first')
print(f"After deduplication: {len(combined)}")

print("\nBuilding nutrients.json...")
nutrients = {}
for _, row in combined.iterrows():
    key = row['normalized_name']
    nutrients[key] = {
        "calories": float(row[CALORIES_COL]) if pd.notna(row[CALORIES_COL]) else None,
        "protein_g": float(row[PROTEIN_COL]) if pd.notna(row[PROTEIN_COL]) else None,
        "fat_g": float(row[FAT_COL]) if pd.notna(row[FAT_COL]) else None,
        "carbs_g": float(row[CARBS_COL]) if pd.notna(row[CARBS_COL]) else None
    }

# Save to JSON
with open('nutrients.json', 'w') as f:
    json.dump(nutrients, f, indent=2)

print(f"\nSaved nutrients.json with {len(nutrients)} entries")
print("\nSample entries:")
for i, (k, v) in enumerate(list(nutrients.items())[:5]):
    print(f"  {k}: {v}")
