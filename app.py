# app.py
from flask import Flask, render_template, request, jsonify
from datetime import datetime
from main_agent import FakeNewsDetectionAgent

app = Flask(__name__)
app.secret_key = 'dev-secret-key'
app.config['JSON_SORT_KEYS'] = False

# Initialize the agent
agent = FakeNewsDetectionAgent()

@app.route('/')
def home():
    """Render the main interface"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_news():
    """API endpoint to analyze news claim"""
    try:
        data = request.get_json()
        
        if not data or 'claim' not in data:
            return jsonify({
                'error': 'No claim provided',
                'success': False
            }), 400
        
        claim = data['claim'].strip()
        
        if len(claim) < 10:
            return jsonify({
                'error': 'Claim must be at least 10 characters long',
                'success': False
            }), 400
        
        # Analyze the claim
        print(f"🔍 Analyzing claim: {claim[:100]}...")
        result = agent.analyze_news_claim(claim)
        
        # Add timestamp and claim to result
        result['timestamp'] = datetime.now().isoformat()
        result['original_claim'] = claim
        result['success'] = True
        
        return jsonify(result)
        
    except Exception as e:
        print(f"❌ Error analyzing claim: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'success': False,
            'message': str(e)
        }), 500

@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'service': 'Fake News Detection Agent',
        'timestamp': datetime.now().isoformat(),
        'apis_used': ['NewsAPI', 'Guardian API']
    })

if __name__ == '__main__':
    print("🚀 Starting Fake News Detection Web Interface...")
    print("🔑 Using APIs: NewsAPI + Guardian API")
    print("🌐 Access at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)