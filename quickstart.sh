#!/bin/bash
set -e

echo "🥗 Nutrient Bot - Quick Start"
echo "=============================="
echo ""

# Check prerequisites
echo "Checking prerequisites..."
command -v python3 >/dev/null 2>&1 || { echo "❌ Python 3 is required but not installed."; exit 1; }
command -v pip3 >/dev/null 2>&1 || { echo "❌ pip3 is required but not installed."; exit 1; }
echo "✓ Python 3 found"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip3 install -q --break-system-packages -r requirements.txt 2>/dev/null || pip3 install -q -r requirements.txt
echo "✓ Dependencies installed"

# Test the webhook locally
echo ""
echo "Testing webhook locally..."
python3 -c "
import json
from app import app, NUTRIENTS
print(f'✓ Loaded {len(NUTRIENTS)} food entries')
with app.test_client() as client:
    resp = client.get('/')
    assert resp.status_code == 200
    print('✓ Health check passed')
    
    test_req = {'queryResult': {'parameters': {'food': 'apple'}}}
    resp = client.post('/webhook', data=json.dumps(test_req), content_type='application/json')
    assert resp.status_code == 200
    result = resp.get_json()
    print(f'✓ Webhook test passed')
    print(f'  Response: {result[\"fulfillmentText\"][:80]}...')
"

echo ""
echo "=============================="
echo "✅ Local tests passed!"
echo ""
echo "Next steps:"
echo "1. Push to GitHub:"
echo "   git remote add origin https://github.com/YOUR_USERNAME/nutrient-bot.git"
echo "   git push -u origin main"
echo ""
echo "2. Deploy to Render (see SETUP_GUIDE.md)"
echo ""
echo "3. Configure Dialogflow ES (see SETUP_GUIDE.md)"
echo ""
