# Nutrient Bot - Complete Setup Guide

This guide walks you through deploying the Nutrient Bot from scratch.

## Prerequisites

- GitHub account
- [Render](https://render.com) account (free tier)
- [Dialogflow ES](https://console.dialogflow.com) account (free tier)

## Step 1: Push to GitHub

```bash
# Create a new repository on GitHub (don't initialize with README)
# Then push this code:

git remote add origin https://github.com/YOUR_USERNAME/nutrient-bot.git
git branch -m main
git push -u origin main
```

## Step 2: Deploy to Render

### Option A: Deploy via Render Dashboard

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click **New** → **Web Service**
3. Connect your GitHub repository
4. Configure:
   - **Name**: `nutrient-bot`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn --bind 0.0.0.0:$PORT app:app`
   - **Plan**: Free
5. Click **Create Web Service**
6. Wait for deployment (2-3 minutes)
7. Note the HTTPS URL (e.g., `https://nutrient-bot-xxx.onrender.com`)

### Option B: Deploy via render.yaml (Blueprint)

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click **New** → **Blueprint**
3. Connect your GitHub repository
4. Render will auto-detect `render.yaml` and configure the service

## Step 3: Test the Webhook

Once deployed, test your webhook:

```bash
# Health check
curl https://your-app.onrender.com/

# Test webhook
curl -X POST https://your-app.onrender.com/webhook \
  -H "Content-Type: application/json" \
  -d '{"queryResult":{"parameters":{"food":"apple"}}}'
```

## Step 4: Import Dialogflow Agent

### Method A: Import via ZIP Export

1. Zip the `dialogflow-agent` folder:
   ```bash
   cd dialogflow-agent && zip -r ../nutrient-bot-agent.zip .
   ```

2. Go to [Dialogflow ES Console](https://console.dialogflow.com)
3. Create new agent:
   - **Agent name**: `NutrientBot`
   - **Default language**: `en`
   - **Default timezone**: `America/New_York`
4. Go to **Settings** (gear icon) → **Export and Import**
5. Click **Import from ZIP**
6. Upload `nutrient-bot-agent.zip`
7. Type "IMPORT" to confirm

### Method B: Manual Configuration

If import fails, configure manually:

#### 1. Create @food Entity
1. Go to **Entities** → **Create entity**
2. **Entity name**: `food`
3. Check **Allow automated expansion**
4. Save (no entries needed)

#### 2. Edit Default Welcome Intent
1. Go to **Intents** → **Default Welcome Intent**
2. Add training phrases: `Hello`, `Hi`, `Hey there`
3. Responses:
   - "Hello! I'm your nutrient assistant. Ask me about calories, protein, fat, or carbs in any food!"

#### 3. Create AskNutrients Intent
1. Go to **Intents** → **Create Intent**
2. **Intent name**: `AskNutrients`
3. Add these 12+ training phrases:
   - `How many calories in a {food}?`
   - `Tell me the protein in {food}`
   - `What nutrients does {food} have?`
   - `How much fat is in {food}?`
   - `Calories in {food}`
   - `Protein content of {food}`
   - `Fat in {food}`
   - `Carbs in {food}`
   - `Nutrition info for {food}`
   - `What are the calories in {food}?`
   - `How many carbs does {food} have?`
   - `Show me nutrients for {food}`
4. **Action and parameters**:
   - Click **Add Parameters**
   - **Parameter name**: `food`
   - **Entity**: `@food`
   - **Value**: `$food`
   - Check **Required**
   - **Prompts**: "Which food would you like to know about?"
5. Check **Enable webhook call for this intent**
6. Save

#### 4. Edit Default Fallback Intent
1. Go to **Intents** → **Default Fallback Intent**
2. Responses:
   - "I'm sorry, I didn't understand. Try asking about a food like 'How many calories in an apple?'"

## Step 5: Configure Webhook Fulfillment

1. Go to **Fulfillment** (left sidebar)
2. Toggle **Webhook** to **Enabled**
3. **URL**: Paste your Render URL + `/webhook`
   - Example: `https://nutrient-bot-xxx.onrender.com/webhook`
4. Click **Save**

## Step 6: Test in Dialogflow Simulator

Use the simulator on the right side:

1. Type: `Hello` → Should get welcome message
2. Type: `How many calories in an apple?` → Should get nutrient info
3. Type: `Tell me the protein in chicken` → Should get nutrient info
4. Type: `What nutrients does a banana have?` → Should get nutrient info
5. Type: `xyz123unknown` → Should get "I don't have nutrient information..."

## Step 7: Enable Chat Widget (Optional)

### Option A: Dialogflow Messenger

1. Go to **Integrations** → **Dialogflow Messenger**
2. Click **Try it now** to test
3. Click **Settings** to get the embed code
4. Copy the `agent-id` from the code
5. Edit `docs/index.html` and replace `YOUR_AGENT_ID_HERE` with your agent ID
6. Enable GitHub Pages for the `docs` folder

### Option B: Deploy to GitHub Pages

1. Go to your GitHub repository
2. **Settings** → **Pages**
3. **Source**: Deploy from a branch
4. **Branch**: `main` / `docs` folder
5. Save and wait for deployment
6. Your chat widget will be at: `https://YOUR_USERNAME.github.io/nutrient-bot/`

## Troubleshooting

### Webhook Errors

**Error**: "Webhook call failed"
- Verify your webhook URL is correct and ends with `/webhook`
- Check Render logs for errors
- Ensure the webhook is publicly accessible (not localhost)

### "I don't have nutrient information for X"

The dataset contains branded food names. Try:
- Generic terms may not match (e.g., "apple" might not work, but "kellogg apple jacks" will)
- Use brand names for better results
- The dataset has 324k foods but not every possible name

### Dialogflow Not Detecting Food Parameter

- Ensure `@food` entity has **Automated Expansion** enabled
- Check that training phrases have the `{food}` parameter annotated

## Success Criteria Checklist

- [ ] GitHub repository created with all files
- [ ] Webhook deployed to Render (HTTPS URL working)
- [ ] Dialogflow ES agent created
- [ ] `@food` entity with automated expansion
- [ ] Default Welcome Intent configured
- [ ] AskNutrients Intent with 12+ training phrases
- [ ] Webhook fulfillment enabled with correct URL
- [ ] Default Fallback Intent configured
- [ ] Bot responds correctly in simulator for known foods
- [ ] Bot returns polite "I don't have nutrient information for X" for unknown foods

## Files Delivered

```
nutrient-bot/
├── app.py                    # Flask webhook server
├── nutrients.json            # 324,580 food entries (2MB compressed)
├── make_lookup.py            # Data preparation script
├── requirements.txt          # Python dependencies
├── Dockerfile                # Container config
├── render.yaml               # Render deployment config
├── LICENSE                   # MIT License
├── README.md                 # Main documentation
├── SETUP_GUIDE.md            # This file
├── .gitignore
├── dialogflow-agent/         # Importable agent export
│   ├── agent.json
│   ├── package.json
│   ├── entities/
│   │   └── food.json
│   └── intents/
│       ├── AskNutrients.json
│       ├── AskNutrients_usersays_en.json
│       ├── Default_Welcome_Intent.json
│       ├── Default_Welcome_Intent_usersays_en.json
│       ├── Default_Fallback_Intent.json
│       └── ...
└── docs/
    └── index.html            # Chat widget for GitHub Pages
```

## Next Steps

1. **Share your bot**: Give others your Dialogflow Messenger link
2. **Customize responses**: Edit `app.py` to change response formatting
3. **Add more foods**: Run `make_lookup.py` to regenerate with updated data
4. **Add more nutrients**: Extend the data columns in `make_lookup.py`

## Support

- Dataset: [jacktol/usda-branded-food-data](https://huggingface.co/datasets/jacktol/usda-branded-food-data)
- Dialogflow Docs: [cloud.google.com/dialogflow/es](https://cloud.google.com/dialogflow/es/docs)
- Render Docs: [render.com/docs](https://render.com/docs)
