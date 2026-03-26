"""
Dialogflow ES Webhook for Nutrient Lookup
Uses static lookup from USDA Branded Food Data (jacktol/usda-branded-food-data)
"""

import json
import os
from flask import Flask, request, jsonify

app = Flask(__name__)

# Load nutrient data at startup
print("Loading nutrients.json...")
with open('nutrients.json', 'r') as f:
    NUTRIENTS = json.load(f)
print(f"Loaded {len(NUTRIENTS)} food entries")


def format_nutrient_response(food_name, data):
    """Format a human-readable nutrient response."""
    calories = data.get('calories')
    protein = data.get('protein_g')
    fat = data.get('fat_g')
    carbs = data.get('carbs_g')
    
    # Format values, showing "unknown" for None
    cal_str = f"{calories:.0f}" if calories is not None else "unknown"
    pro_str = f"{protein:.1f}" if protein is not None else "unknown"
    fat_str = f"{fat:.1f}" if fat is not None else "unknown"
    carb_str = f"{carbs:.1f}" if carbs is not None else "unknown"
    
    # Build response sentence
    response = (
        f"{food_name} has {cal_str} calories, {pro_str} g protein, "
        f"{fat_str} g fat, and {carb_str} g carbohydrates per 100g serving."
    )
    return response


@app.route('/')
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "foods_loaded": len(NUTRIENTS)
    })


@app.route('/webhook', methods=['POST'])
def webhook():
    """
    Dialogflow ES webhook endpoint.
    Expects Dialogflow request format with 'food' parameter.
    """
    req = request.get_json(silent=True, force=True)
    
    print(f"Received request: {json.dumps(req, indent=2)}")
    
    # Extract food parameter from Dialogflow request
    try:
        parameters = req.get('queryResult', {}).get('parameters', {})
        food = parameters.get('food', '')
    except (KeyError, AttributeError):
        return jsonify({
            "fulfillmentText": "I'm sorry, I didn't understand the food item."
        })
    
    if not food:
        return jsonify({
            "fulfillmentText": "Please tell me which food you'd like to know about."
        })
    
    # Normalize the food name for lookup
    food_normalized = food.lower().strip()
    
    # Look up in nutrients database
    if food_normalized in NUTRIENTS:
        data = NUTRIENTS[food_normalized]
        response_text = format_nutrient_response(food, data)
    else:
        # Try partial matching for better user experience
        # Look for foods containing the search term
        matches = []
        for key in NUTRIENTS.keys():
            if food_normalized in key:
                matches.append(key)
            if len(matches) >= 5:  # Limit matches
                break
        
        if matches:
            # Use the first match
            best_match = matches[0]
            data = NUTRIENTS[best_match]
            # Capitalize first letter of each word for display
            display_name = ' '.join(word.capitalize() for word in best_match.split())
            response_text = format_nutrient_response(display_name, data)
        else:
            response_text = f"I don't have nutrient information for {food}."
    
    # Return Dialogflow-compatible response
    return jsonify({
        "fulfillmentText": response_text
    })


if __name__ == '__main__':
    # Use PORT environment variable for deployment platforms
    port = int(os.environ.get('PORT', 5000))
    # Bind to 0.0.0.0 for external access
    app.run(host='0.0.0.0', port=port, debug=False)
