# Weekly-Food-Planner
MCEN 1030 Final Project – A Python-based weekly food planner designed to reduce food waste.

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
