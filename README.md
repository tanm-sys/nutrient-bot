![Nutrient Chatbot · Nutrition lookup with Dialogflow and Flask](./docs/assets/readme-masthead.svg)

A chatbot that looks up nutrient information using the USDA Branded Food Dataset.

---

# Nutrient Chatbot

A fully functional chatbot that answers questions about nutrient content (calories, protein, fat, carbohydrates) using Dialogflow ES and a static lookup from the USDA Branded Food Dataset.

## Overview

- **Data Source**: [jacktol/usda-branded-food-data](https://huggingface.co/datasets/jacktol/usda-branded-food-data) (MIT License)
- **Platform**: Dialogflow ES (free tier)
- **Webhook**: Python Flask application
- **Hosting**: Render/Railway/Fly.io (free tier)

## Features

- Answers queries about calories, protein, fat, and carbohydrates
- 324,580 branded food items from USDA FoodData Central
- Static lookup - no LLM reasoning or external APIs
- Free tier only - no paid services required

## Repository Structure

```
.
├── app.py                 # Flask webhook server
├── nutrients.json         # Pre-built nutrient lookup (324k foods)
├── make_lookup.py         # Script to regenerate nutrients.json
├── requirements.txt       # Python dependencies
├── Dockerfile             # Container configuration
└── README.md             # This file
```

## Local Testing

### Prerequisites

- Python 3.11+
- pip

### Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
python app.py
```

The server will start on `http://localhost:5000`

### Test the Webhook

```bash
# Health check
curl http://localhost:5000/

# Test webhook with Dialogflow format
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "queryResult": {
      "parameters": {
        "food": "apple"
      }
    }
  }'
```

Expected response:
```json
{
  "fulfillmentText": "Apple has 52 calories, 0.3 g protein, 0.2 g fat, and 14.0 g carbohydrates per 100g serving."
}
```

## Deployment

### Option 1: Render (Recommended)

1. Push this repo to GitHub
2. Create a new Web Service on [Render](https://render.com)
3. Connect your GitHub repository
4. Set build command: `pip install -r requirements.txt`
5. Set start command: `gunicorn --bind 0.0.0.0:$PORT app:app`
6. Deploy and note the HTTPS URL

### Option 2: Railway

1. Push this repo to GitHub
2. Create a new project on [Railway](https://railway.app)
3. Deploy from GitHub repo
4. Railway will auto-detect the Dockerfile or use start command

### Option 3: Docker

```bash
# Build
docker build -t nutrient-bot .

# Run
docker run -p 5000:5000 nutrient-bot
```

## Dialogflow ES Setup

### 1. Create Agent

1. Go to [Dialogflow ES Console](https://console.dialogflow.com)
2. Create new agent (standard/free tier)
3. Select timezone and default language (en)

### 2. Create @food Entity

1. Go to **Entities** → **Create entity**
2. Name: `food`
3. Enable **Allow automated expansion**
4. Save (no entries needed - automated expansion handles it)

### 3. Configure Default Welcome Intent

1. Go to **Intents** → **Default Welcome Intent**
2. Add training phrases:
   - "Hi"
   - "Hello"
   - "Hey there"
3. Add response:
   - "Hello! I'm your nutrient assistant. Ask me about calories, protein, fat, or carbs in any food!"

### 4. Create AskNutrients Intent

1. Go to **Intents** → **Create Intent**
2. Name: `AskNutrients`
3. Add training phrases (12+ variations):
   - "How many calories in a {food}?"
   - "Tell me the protein in {food}"
   - "What nutrients does {food} have?"
   - "How much fat is in {food}?"
   - "Calories in {food}"
   - "Protein content of {food}"
   - "Fat in {food}"
   - "Carbs in {food}"
   - "Nutrition info for {food}"
   - "What are the calories in {food}?"
   - "How many carbs does {food} have?"
   - "Show me nutrients for {food}"
4. Add parameter:
   - Name: `food`
   - Entity: `@food`
   - Value: `$food`
   - Check **Required**
   - Prompt: "Which food would you like to know about?"
5. Enable **Enable webhook call for this intent**
6. Save

### 5. Configure Default Fallback Intent

1. Go to **Intents** → **Default Fallback Intent**
2. Add response:
   - "I'm sorry, I didn't understand. Try asking about a food like 'How many calories in an apple?'"

### 6. Enable Webhook Fulfillment

1. Go to **Fulfillment** → Enable **Webhook**
2. Paste your deployed HTTPS URL: `https://your-app.onrender.com/webhook`
3. Save

### 7. Test

Use the Dialogflow simulator to test:
- "How many calories in an apple?"
- "Tell me the protein in a banana"
- "What nutrients does an egg have?"

## Data Source Attribution

This project uses the [USDA Branded Food Dataset](https://huggingface.co/datasets/jacktol/usda-branded-food-data) by jacktol, licensed under MIT.

Original data from [USDA FoodData Central](https://fdc.nal.usda.gov/).

## Regenerating nutrients.json

To update the nutrient data with the latest dataset:

```bash
# Install data processing dependencies
pip install pandas pyarrow

# Run the lookup script
python make_lookup.py
```

This will download the latest Parquet files and regenerate `nutrients.json`.

## License

MIT License - See LICENSE file for details.

## Troubleshooting

### "I don't have nutrient information for X"

The lookup uses normalized food names. Try different spellings or simpler terms. The dataset contains branded food names which may differ from generic terms.

### Webhook errors

- Verify the webhook URL is HTTPS
- Check the server logs for errors
- Ensure the `/webhook` endpoint is accessible

### Dialogflow not calling webhook

- Verify webhook is enabled in Fulfillment settings
- Check "Enable webhook call for this intent" is checked on AskNutrients intent
- Ensure the URL is correct and publicly accessible
