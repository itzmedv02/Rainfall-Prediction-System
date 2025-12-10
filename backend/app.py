"""
Flask REST API for Rainfall Prediction
Serves the ML model via HTTP endpoints.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from core.model import RainfallPredictor
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Configure CORS to allow requests from React frontend
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:8080", "http://localhost:5173"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type"]
    }
})

# Initialize the prediction model
try:
    predictor = RainfallPredictor()
    logger.info("✓ Rainfall prediction model initialized successfully")
except Exception as e:
    logger.error(f"✗ Failed to initialize model: {str(e)}")
    predictor = None

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    if predictor is None:
        return jsonify({
            'status': 'unhealthy',
            'message': 'Model not initialized'
        }), 503
    
    return jsonify({
        'status': 'healthy',
        'message': 'Rainfall Prediction API is running',
        'version': '1.0.0'
    }), 200

@app.route('/api/subdivisions', methods=['GET'])
def get_subdivisions():
    """Get list of available subdivisions."""
    try:
        if predictor is None:
            return jsonify({'error': 'Model not initialized'}), 503
        
        subdivisions = predictor.get_subdivisions()
        return jsonify({
            'subdivisions': subdivisions,
            'count': len(subdivisions)
        }), 200
    
    except Exception as e:
        logger.error(f"Error getting subdivisions: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict', methods=['POST', 'OPTIONS'])
def predict_rainfall():
    """
    Predict rainfall for a given subdivision and year.
    
    Expected JSON body:
    {
        "state": "STATE_NAME",  # Optional, for compatibility
        "subdivision": "SUBDIVISION_NAME",
        "year": 2024
    }
    """
    # Handle preflight OPTIONS request
    if request.method == 'OPTIONS':
        return '', 204
    
    try:
        # Check if model is initialized
        if predictor is None:
            return jsonify({'error': 'Model not initialized'}), 503
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        # Extract parameters
        subdivision = data.get('subdivision')
        year = data.get('year')
        
        # Validate required parameters
        if not subdivision:
            return jsonify({'error': 'subdivision is required'}), 400
        
        if not year:
            return jsonify({'error': 'year is required'}), 400
        
        # Convert year to integer
        try:
            year = int(year)
        except (ValueError, TypeError):
            return jsonify({'error': 'year must be a valid integer'}), 400
        
        # Validate input
        is_valid, error_msg = predictor.validate_input(subdivision, year)
        if not is_valid:
            return jsonify({'error': error_msg}), 400
        
        # Make prediction
        logger.info(f"Making prediction for {subdivision}, year {year}")
        prediction = predictor.predict(subdivision, year)
        
        logger.info(f"✓ Prediction successful: {prediction['predictedAnnual']}mm annual")
        
        return jsonify(prediction), 200
    
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        return jsonify({'error': str(e)}), 400
    
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🌧️  Rainfall Prediction API Server")
    print("="*60)
    print("📍 Server running on: http://localhost:5000")
    print("📊 API Endpoints:")
    print("   - GET  /api/health       - Health check")
    print("   - GET  /api/subdivisions - List subdivisions")
    print("   - POST /api/predict      - Make prediction")
    print("="*60 + "\n")
    
    # Run the Flask app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=True
    )
