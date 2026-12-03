"""
SECTION 3: Pre-filter the recipes  (run this file ONCE, before the app)

Why a separate file?
    RAW_recipes.csv from Kaggle is huge (~280 MB, ~230,000 recipes).
    Reading it every time the website reloads would be very slow, so we
    filter it one time here and save a much smaller CSV called
    filtered_recipes.csv. The app (app.py) only reads that small file.

Our two filters:
    1. Under 10 ingredients      ->  n_ingredients < 10
    2. Not over 1.5 hours        ->  minutes <= 90

How to run (from the folder that holds RAW_recipes.csv):
    python prefilter.py
"""

import ast            # turns the text "['salt', 'eggs']" into a real Python list
import pandas as pd   # reads and filters CSV files


# ---------- Step 1: read the Kaggle file ----------
print("Reading RAW_recipes.csv ...")
recipes = pd.read_csv("RAW_recipes.csv")


# ---------- Step 2: apply our two filters ----------
filtered = recipes[
    (recipes["n_ingredients"] < 10)
    & (recipes["minutes"] <= 90)
]


# ---------- Step 3: make the ingredient and step lists easy to read later ----------
# In the Kaggle file, ingredients are stored as one piece of text that LOOKS
# like a list:  "['chicken breasts', 'salt', 'olive oil']"
# ast.literal_eval turns that text into a real list, and ";".join(...)
# glues it back together as:  "chicken breasts;salt;olive oil"
# The app can then get the list back with a simple .split(";").
def list_text_to_string(list_text, separator):
    real_list = ast.literal_eval(list_text)
    return separator.join(real_list)

# .copy() makes "filtered" its own table so pandas doesn't warn us
filtered = filtered.copy()
filtered["ingredients"] = filtered["ingredients"].apply(list_text_to_string, separator=";")
filtered["steps"] = filtered["steps"].apply(list_text_to_string, separator="\n")


# ---------- Step 4: keep only the columns we need and save ----------
columns_to_keep = ["id", "name", "minutes", "n_ingredients", "ingredients", "steps"]
filtered = filtered[columns_to_keep]

filtered.to_csv("filtered_recipes.csv", index=False)

print(f"Started with {len(recipes)} recipes.")
print(f"Saved {len(filtered)} recipes to filtered_recipes.csv")
