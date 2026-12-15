import os
import sys
from datetime import datetime
from flask import Flask, render_template, request, jsonify

# Add workspace directory to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from utils.ml_utils import load_model, load_metrics, predict_message
from utils.database import (
    init_db,
    insert_prediction,
    get_history,
    get_recent_predictions,
    get_statistics,
    delete_record,
    clear_history
)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'diagnose-ai-cyber-secret-key-2026'

# Ensure database is ready and model is loaded
init_db()
pipeline = None

try:
    pipeline = load_model()
    print("DIAGNOSE AI ML Pipeline loaded successfully.")
except Exception as e:
    print(f"Warning: ML model not loaded on startup: {e}")


# ==========================================
# WEBSITE ROUTES (Jinja2 Templates)
# ==========================================

@app.route('/')
@app.route('/dashboard')
def dashboard():
    """Renders the AI Security Executive Dashboard."""
    stats = get_statistics()
    recent = get_recent_predictions(limit=5)
    metrics = load_metrics()
    return render_template(
        'dashboard.html',
        active_page='dashboard',
        stats=stats,
        recent=recent,
        metrics=metrics
    )


@app.route('/detection')
def detection():
    """Renders the interactive AI Message Analyzer page."""
    return render_template(
        'detection.html',
        active_page='detection'
    )


@app.route('/model-info')
def model_info():
    """Renders the educational ML information page."""
    metrics = load_metrics()
    return render_template(
        'model_info.html',
        active_page='model-info',
        metrics=metrics
    )


@app.route('/performance')
def performance():
    """Renders the ML Evaluation and Performance dashboard."""
    metrics = load_metrics()
    return render_template(
        'performance.html',
        active_page='performance',
        metrics=metrics
    )


@app.route('/history')
def history():
    """Renders the searchable detection history page."""
    stats = get_statistics()
    return render_template(
        'history.html',
        active_page='history',
        stats=stats
    )


@app.route('/settings')
def settings():
    """Renders system configuration and information page."""
    stats = get_statistics()
    metrics = load_metrics()
    return render_template(
        'settings.html',
        active_page='settings',
        stats=stats,
        metrics=metrics
    )


# ==========================================
# REST API ENDPOINTS
# ==========================================

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """
    Classifies an input message using the Multinomial Naive Bayes pipeline.
    Saves the prediction and probabilities to SQLite.
    """
    global pipeline
    if pipeline is None:
        try:
            pipeline = load_model()
        except Exception as e:
            return jsonify({
                "success": False,
                "error": "ML Model is not trained or available. Please run train_model.py."
            }), 503

    data = request.get_json(silent=True)
    if not data or 'message' not in data:
        return jsonify({
            "success": False,
            "error": "Missing 'message' field in JSON request payload."
        }), 400

    message_text = data.get('message', '')
    if not isinstance(message_text, str) or not message_text.strip():
        return jsonify({
            "success": False,
            "error": "Please enter a non-empty email or SMS message to analyze."
        }), 400

    if len(message_text) > 20000:
        return jsonify({
            "success": False,
            "error": "Message exceeds the maximum permitted length of 20,000 characters."
        }), 400

    try:
        # Run real inference
        prediction_result = predict_message(pipeline, message_text)

        # Store in SQLite
        record_id = insert_prediction(
            message=prediction_result['message'],
            prediction=prediction_result['predicted_class'],
            spam_probability=prediction_result['spam_probability'],
            ham_probability=prediction_result['ham_probability'],
            confidence=prediction_result['confidence']
        )

        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        return jsonify({
            "success": True,
            "predicted_class": prediction_result['predicted_class'],
            "is_spam": prediction_result['is_spam'],
            "spam_probability": prediction_result['spam_probability'],
            "ham_probability": prediction_result['ham_probability'],
            "confidence": prediction_result['confidence'],
            "message_id": record_id,
            "timestamp": now_str,
            "explanation": "DIAGNOSE AI analyzed the message using a trained Multinomial Naive Bayes model and classified it based on learned text patterns."
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Internal inference error: {str(e)}"
        }), 500


@app.route('/api/statistics', methods=['GET'])
def api_statistics():
    """Returns dynamic dashboard aggregate statistics from SQLite."""
    try:
        stats = get_statistics()
        recent = get_recent_predictions(limit=5)
        return jsonify({
            "success": True,
            "statistics": stats,
            "recent_predictions": recent
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Failed to retrieve statistics: {str(e)}"
        }), 500


@app.route('/api/history', methods=['GET'])
def api_history():
    """Returns paginated detection history with optional search and filter."""
    try:
        page = max(1, request.args.get('page', 1, type=int))
        limit = min(100, max(1, request.args.get('limit', 10, type=int)))
        search = request.args.get('search', None)
        filter_type = request.args.get('filter', None)
        sort_order = request.args.get('sort', 'DESC')

        offset = (page - 1) * limit
        records, total_count = get_history(
            limit=limit,
            offset=offset,
            search=search,
            filter_type=filter_type,
            sort_order=sort_order
        )

        total_pages = max(1, (total_count + limit - 1) // limit) if total_count > 0 else 1

        return jsonify({
            "success": True,
            "records": records,
            "total": total_count,
            "page": page,
            "limit": limit,
            "total_pages": total_pages
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Failed to retrieve history: {str(e)}"
        }), 500


@app.route('/api/history/<int:record_id>', methods=['DELETE'])
def api_delete_history(record_id):
    """Deletes an individual history record by ID."""
    try:
        deleted = delete_record(record_id)
        if deleted:
            return jsonify({
                "success": True,
                "message": f"Record #{record_id} was successfully removed."
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": f"Record #{record_id} not found."
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Failed to delete record: {str(e)}"
        }), 500


@app.route('/api/history', methods=['DELETE'])
def api_clear_history():
    """Clears all records from detection history."""
    try:
        clear_history()
        return jsonify({
            "success": True,
            "message": "All detection history records have been cleared."
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Failed to clear history: {str(e)}"
        }), 500


@app.route('/api/performance', methods=['GET'])
def api_performance():
    """Returns actual trained model evaluation metrics."""
    metrics = load_metrics()
    if metrics:
        return jsonify({
            "success": True,
            "metrics": metrics
        }), 200
    return jsonify({
        "success": False,
        "error": "Metrics not found. Please train the model."
    }), 404


# Health check
@app.route('/api/health', methods=['GET'])
def api_health():
    return jsonify({
        "status": "healthy",
        "app": "DIAGNOSE AI",
        "tagline": "Detect Spam. Stay Secure.",
        "model_loaded": pipeline is not None,
        "timestamp": datetime.now().isoformat()
    }), 200


if __name__ == '__main__':
    print("=" * 60)
    print("DIAGNOSE AI - Intelligent Spam Detection Web Server")
    print("URL: http://127.0.0.1:5000/")
    print("=" * 60)
    debug_mode = os.environ.get('FLASK_DEBUG', '0') == '1'
    app.run(host='127.0.0.1', port=5000, debug=debug_mode)
