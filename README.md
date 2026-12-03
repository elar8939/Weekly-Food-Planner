# Food Waste Reducer
MCEN 1030 Final Project – A Python-based weekly food planner designed to reduce food waste.

## Data Source
Download RAW_recipes.csv from the following Kaggle dataset:
[[Download Recipe Dataset](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions/data?select=RAW_recipes.csv)
](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions?select=RAW_recipes.csv)
Place RAW_recipes.csv in the same folder as app.py and prefilter.py before running the code.

## Set Up
1. Install the libraries: pip install streamlit pandas
2. Download RAW_recipes.csv from the Kaggle page (Food.com Recipes and Interactions).
3. Put it in the same folder as prefilter.py and app.py.
4. Do this by deleting the file location and replacing that text with cmd, then hit enter.
5. Next, in the terminal that opens, type python3 prefilter.py and hit enter.
6. Wait for it to run and then type streamlit run app.py and hit enter.
7. The website should now open.
   
## How the Code Works
1. Input: Editable table (st.data_editor). Rows with a date go to fridge_items. Rows with "N/A" go to pantry_items.
2. Calendar: 7 st.columns per week, starting on this week's Monday. Food expiring within 3 days (SOON_DAYS) shows in a red st.error box. Later food shows in a green st.success box.
3. Pre-filter: Keeps recipes with fewer than 10 ingredients and 90 minutes or less. Saves filtered_recipes.csv.
4. Matching: Checks each recipe ingredient against the fridge, then the pantry, then the staples list. Keeps recipes that use at least 1 fridge item and are missing no more than the slider value. Sorts them by urgency, then fewest missing, then quickest to make.

## Matching Rules
1. Fridge and pantry items match if they share one important word. For example, "chicken" matches "chicken breasts". Plurals are removed first ("eggs" becomes "egg"). Describing words are skipped: all colors, fresh, ground, dried, chopped, shredded, peeled, crushed, raw, smoked, roasted, baked, grilled, plus a few more common ones like diced and frozen. "Orange" is not treated as a color because it is also a fruit.
2. Staples (salt, pepper, oils, water, butter, garlic powder, onion powder, paprika, cinnamon) must match exactly, including common versions like "kosher salt" or "olive oil". If staples matched single words, "onion powder" would make every recipe with real onions look covered.
3. Urgency points for each fridge item a recipe uses = 7 minus days left, with a minimum of 1. Food expiring today scores 7 and food a week out scores 1. A recipe's urgency is the sum of these points.
4. Expired food is shown on the calendar but is not used for recipe suggestions.

Note: Streamlit re-runs this whole file from top to bottom every time
the user changes anything on the page. That is why there is no main loop.
