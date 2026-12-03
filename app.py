"""
Weekly Food Planner - Reduce Food Waste
MCEN 1030 Final Project

How to run:
    1. Run prefilter.py once to make filtered_recipes.csv
    2. In the terminal:  streamlit run app.py
    3. A web page opens in your browser.

The page has three parts:
    SECTION 1 - the user types in their food and expiration dates
    SECTION 2 - a calendar shows when each food expires (red = soon, green = later)
    SECTION 4 - recipes that use the user's food, food expiring soonest first
    (SECTION 3, the recipe pre-filter, lives in prefilter.py)

Note: Streamlit re-runs this whole file from top to bottom every time
the user changes anything on the page. That is why there is no main loop.
"""

import os
from datetime import date, datetime, timedelta

import pandas as pd
import streamlit as st


# =====================================================================
# SETTINGS - numbers and lists we might want to change
# =====================================================================

# Food expiring within this many days is shown in RED. Later food is GREEN.
SOON_DAYS = 3

# How many recipe suggestions to show
NUM_RECIPES_TO_SHOW = 10

# Staples we assume every kitchen has. A recipe ingredient counts as a staple
# only if it EXACTLY matches one of these names. We list the common ways
# Food.com writes each staple (for example "kosher salt" or "olive oil").
# (We use exact matches here on purpose: if we matched single words, "onion
# powder" would make every recipe with a real "onion" look covered.)
STAPLES = [
    # salt
    "salt", "kosher salt", "sea salt", "salt and pepper",
    # pepper
    "pepper", "black pepper", "ground black pepper", "fresh ground pepper",
    "fresh ground black pepper", "freshly ground black pepper",
    # oils
    "oil", "olive oil", "extra virgin olive oil", "vegetable oil",
    "canola oil", "cooking oil",
    # water
    "water", "cold water", "warm water", "hot water", "boiling water",
    # butter
    "butter", "unsalted butter",
    # spices
    "garlic powder", "onion powder", "paprika", "smoked paprika",
    "cinnamon", "ground cinnamon",
]

# Words that DESCRIBE food instead of NAMING it. We skip these when comparing
# words, so "green onion" doesn't match "green pepper" just because both
# contain "green", and "fresh spinach" still matches "spinach".
IGNORE_WORDS = [
    # colors ("orange" is left out on purpose, because it is also a fruit)
    "red", "green", "yellow", "white", "black", "brown", "purple", "pink",
    # describing words from our project plan
    "fresh", "ground", "dried", "chopped", "shredded", "peeled", "crushed",
    "raw", "smoked", "roasted", "baked", "grilled",
    # other common describing words in Food.com ingredient names
    "frozen", "canned", "sliced", "diced", "minced", "large", "small",
    "boneless", "skinless", "whole",
    # words that show up in many different foods, so they cause false matches
    # (without these, "tomato sauce" would match "soy sauce")
    "powder", "sauce", "juice",
    # small connecting words
    "of", "and", "or", "with",
]


# =====================================================================
# HELPER FUNCTIONS
# =====================================================================

def clean_text(value):
    """Turn a table cell into a clean string. Empty cells become ""."""
    if pd.isna(value):
        return ""
    return str(value).strip()


def make_singular(word):
    """Very simple plural remover so "eggs" matches "egg"."""
    if word.endswith("ies"):                        # berries  -> berry
        return word[:-3] + "y"
    if word.endswith("oes"):                        # tomatoes -> tomato
        return word[:-2]
    if word.endswith("s") and not word.endswith("ss"):   # eggs -> egg (but not "glass")
        return word[:-1]
    return word


def important_words(ingredient):
    """
    Break an ingredient name into its important words.
    Example: "Boneless Chicken Breasts" -> ["chicken", "breast"]
    """
    text = ingredient.lower().replace("-", " ").replace(",", " ")
    words = []
    for word in text.split():
        word = make_singular(word)
        if word not in IGNORE_WORDS:
            words.append(word)
    return words


def share_a_word(words_a, words_b):
    """True if the two word lists have at least ONE word in common."""
    for word in words_a:
        if word in words_b:
            return True
    return False


def urgency_points(days_left):
    """
    More points for food that expires sooner.
    Expires today = 7 points, tomorrow = 6, ... a week or more away = 1 point.
    """
    return max(1, 7 - days_left)


def get_expiration(item):
    """Used to sort fridge items by expiration date."""
    return item["expires"]


@st.cache_data   # Streamlit remembers the result, so the CSV is read only once
def load_recipes():
    return pd.read_csv("filtered_recipes.csv")


# =====================================================================
# PAGE SETUP
# =====================================================================

st.set_page_config(page_title="Weekly Food Planner", layout="wide")
st.title("🥕 Weekly Food Planner")
st.write("Enter the food you bought, see when it expires, and get recipes "
         "that use up your food before it goes bad.")

today = date.today()


# =====================================================================
# SECTION 1: Ask the user for their ingredients
# =====================================================================

st.header("1. Your Groceries")
st.info(
    "**Tips:**\n"
    "- Use simple ingredient names: **chicken**, not *Tyson boneless skinless chicken breast*.\n"
    "- Type the expiration date as **MM/DD/YYYY** (for example 12/06/2026).\n"
    "- For canned goods and spices, type **N/A** as the date."
)

# Example rows so the table isn't empty. Dates are based on today's date,
# so the example always shows something in the calendar.
def date_from_today(days):
    return (today + timedelta(days=days)).strftime("%m/%d/%Y")

starting_table = pd.DataFrame({
    "Ingredient": ["chicken", "spinach", "eggs", "milk", "tomatoes", "black beans", "cumin"],
    "Quantity":   ["2 lb", "1 bag", "12", "half gallon", "4", "2 cans", "1 jar"],
    "Expiration Date": [date_from_today(2), date_from_today(1), date_from_today(10),
                        date_from_today(5), date_from_today(4), "N/A", "N/A"],
})

# st.data_editor shows a table the user can edit. num_rows="dynamic" lets
# them add rows (with the + at the bottom) and delete rows.
user_table = st.data_editor(
    starting_table,
    num_rows="dynamic",
    key="grocery_table",
    column_config={
        "Ingredient": st.column_config.TextColumn("Ingredient"),
        "Quantity": st.column_config.TextColumn("Quantity"),
        "Expiration Date": st.column_config.TextColumn(
            "Expiration Date", help="MM/DD/YYYY, or N/A for canned goods and spices"),
    },
)

# Sort each row into one of two lists:
#   fridge_items -> food with an expiration date (goes on the calendar)
#   pantry_items -> canned goods / spices marked N/A (no date)
fridge_items = []
pantry_items = []
bad_rows = []

for index, row in user_table.iterrows():
    name = clean_text(row["Ingredient"]).lower()
    quantity = clean_text(row["Quantity"])
    date_text = clean_text(row["Expiration Date"])

    if name == "":                       # skip empty rows
        continue

    if date_text.upper() == "N/A":
        pantry_items.append(name)
    else:
        try:
            expires = datetime.strptime(date_text, "%m/%d/%Y").date()
            fridge_items.append({
                "name": name,
                "quantity": quantity,
                "expires": expires,
                "days_left": (expires - today).days,
            })
        except ValueError:               # the date wasn't typed as MM/DD/YYYY
            bad_rows.append(name)

if len(bad_rows) > 0:
    st.warning("These items need a date like 12/05/2026 (or N/A): " + ", ".join(bad_rows))

fridge_items.sort(key=get_expiration)    # soonest expiration first

if len(fridge_items) == 0:
    st.write("Add at least one item with an expiration date to see your calendar and recipes.")
    st.stop()                            # stop here, nothing else to show yet


# =====================================================================
# SECTION 2: Expiration calendar
# =====================================================================

st.header("2. Expiration Calendar")
st.write(f"🔴 Red = expires within {SOON_DAYS} days (or already expired)  |  🟢 Green = later")

weeks_to_show = st.slider("Weeks to show", min_value=1, max_value=6, value=2)

# The calendar starts on the Monday of this week.
# today.weekday() is 0 for Monday, 1 for Tuesday, ... 6 for Sunday.
first_monday = today - timedelta(days=today.weekday())

for week in range(weeks_to_show):
    day_columns = st.columns(7)          # one column for each day of the week

    for day_number in range(7):
        day = first_monday + timedelta(days=week * 7 + day_number)

        with day_columns[day_number]:
            label = day.strftime("%a %b %d")         # e.g. "Mon Dec 01"
            if day == today:
                st.markdown(f"**📍 {label} (today)**")
            else:
                st.markdown(f"**{label}**")

            # Show every food that expires on this day
            for item in fridge_items:
                if item["expires"] == day:
                    text = item["name"].title()
                    if item["quantity"] != "":
                        text = text + f" ({item['quantity']})"

                    if item["days_left"] <= SOON_DAYS:
                        st.error(text)       # red box
                    else:
                        st.success(text)     # green box
    st.divider()

# A simple list of everything, soonest first (also shows food beyond the calendar)
summary_rows = []
for item in fridge_items:
    if item["days_left"] < 0:
        status = "❌ Expired"
    elif item["days_left"] <= SOON_DAYS:
        status = "🔴 Eat soon"
    else:
        status = "🟢 OK"
    summary_rows.append({
        "Ingredient": item["name"].title(),
        "Quantity": item["quantity"],
        "Eat by": item["expires"].strftime("%m/%d/%Y"),
        "Days left": item["days_left"],
        "Status": status,
    })
st.subheader("Eat-by list")
st.dataframe(pd.DataFrame(summary_rows), hide_index=True)

if len(pantry_items) > 0:
    st.write("**Pantry items (no expiration):** " + ", ".join(pantry_items))


# =====================================================================
# SECTION 4: Recipe matching
# =====================================================================

st.header("3. Recipe Suggestions")

if not os.path.exists("filtered_recipes.csv"):
    st.error("filtered_recipes.csv not found. Run prefilter.py first.")
    st.stop()

recipes = load_recipes()

max_missing = st.slider("Most ingredients you're willing to buy", min_value=0, max_value=5, value=2)

# We don't suggest recipes for food that is already expired.
usable_fridge = []
for item in fridge_items:
    if item["days_left"] >= 0:
        item["words"] = important_words(item["name"])   # find the words once, reuse them
        usable_fridge.append(item)

pantry_words = []
for name in pantry_items:
    pantry_words.append(important_words(name))

st.caption(f"Searching {len(recipes)} recipes (under 10 ingredients, 90 minutes or less).")

results = []

# .to_dict("records") turns the table into a list of dictionaries,
# one per recipe, e.g. recipe["name"], recipe["ingredients"]
for recipe in recipes.to_dict("records"):
    ingredient_list = recipe["ingredients"].split(";")

    used_fridge = []     # the user's fridge items this recipe uses
    missing = []         # ingredients the user does NOT have

    for ingredient in ingredient_list:
        recipe_words = important_words(ingredient)
        found = False

        # 1) Does it match something in the fridge?  (single shared word counts)
        for item in usable_fridge:
            if share_a_word(item["words"], recipe_words):
                if item not in used_fridge:
                    used_fridge.append(item)
                found = True
                break

        # 2) If not, does it match a pantry item (canned goods / spices)?
        if not found:
            for words in pantry_words:
                if share_a_word(words, recipe_words):
                    found = True
                    break

        # 3) If not, is it a basic staple like salt or olive oil?
        if not found and ingredient in STAPLES:
            found = True

        if not found:
            missing.append(ingredient)

    # Keep the recipe only if it uses at least one fridge item
    # and the user is missing only a few ingredients.
    if len(used_fridge) > 0 and len(missing) <= max_missing:
        points = 0
        for item in used_fridge:
            points = points + urgency_points(item["days_left"])

        results.append({
            "name": recipe["name"],
            "minutes": recipe["minutes"],
            "urgency": points,
            "num_missing": len(missing),
            "uses": used_fridge,
            "missing": missing,
            "ingredients": ingredient_list,
            "steps": recipe["steps"],
        })

if len(results) == 0:
    st.write("No matching recipes. Try adding more ingredients or allowing more missing ones.")
else:
    # Sort: food expiring soonest first (highest urgency), then fewest
    # missing ingredients, then quickest to make.
    results_table = pd.DataFrame(results)
    results_table = results_table.sort_values(
        by=["urgency", "num_missing", "minutes"],
        ascending=[False, True, True],
    )
    best = results_table.head(NUM_RECIPES_TO_SHOW)

    st.write(f"Found {len(results)} matching recipes. Here are the top {len(best)}:")

    for recipe in best.to_dict("records"):
        uses_text = []
        for item in recipe["uses"]:
            uses_text.append(f"{item['name']} ({item['days_left']} days left)")

        title = (f"{recipe['name'].title()}  ·  "
                 f"{recipe['minutes']} min  ·  missing {recipe['num_missing']}")

        with st.expander(title):
            st.write("**Uses your:** " + ", ".join(uses_text))
            if recipe["num_missing"] > 0:
                st.write("**You still need:** " + ", ".join(recipe["missing"]))
            else:
                st.write("**You have everything!**")
            st.write("**All ingredients:** " + ", ".join(recipe["ingredients"]))

            st.write("**Steps:**")
            step_number = 1
            for step in str(recipe["steps"]).split("\n"):
                st.write(f"{step_number}. {step}")
                step_number = step_number + 1
