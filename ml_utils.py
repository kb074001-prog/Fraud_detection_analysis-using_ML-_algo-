import os
import json
import joblib

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'spam_pipeline.pkl')
METRICS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'metrics.json')

_cached_model = None
_cached_metrics = None


def load_model(path=None):
    """Loads and caches the trained scikit-learn pipeline."""
    global _cached_model
    target_path = path or MODEL_PATH
    if _cached_model is not None and path is None:
        return _cached_model

    if not os.path.exists(target_path):
        raise FileNotFoundError(f"Model file not found at {target_path}. Please run train_model.py first.")

    _cached_model = joblib.load(target_path)
    return _cached_model


def load_metrics(path=None):
    """Loads the evaluation metrics computed on the actual test dataset."""
    global _cached_metrics
    target_path = path or METRICS_PATH
    if _cached_metrics is not None and path is None:
        return _cached_metrics

    if not os.path.exists(target_path):
        return None

    with open(target_path, 'r', encoding='utf-8') as f:
        _cached_metrics = json.load(f)
    return _cached_metrics


def predict_message(pipeline, message_text):
    """
    Classifies a raw text message using the trained pipeline.
    Returns prediction, probabilities, and confidence score.
    """
    if not message_text or not isinstance(message_text, str) or not message_text.strip():
        raise ValueError("Invalid input: message text must be a non-empty string.")

    cleaned_text = message_text.strip()
    probabilities = pipeline.predict_proba([cleaned_text])[0]
    
    # Class 0: Ham (Not Spam), Class 1: Spam
    prob_ham = float(probabilities[0])
    prob_spam = float(probabilities[1])

    is_spam = prob_spam >= 0.5
    predicted_class = "SPAM" if is_spam else "NOT SPAM"
    confidence = prob_spam if is_spam else prob_ham

    return {
        "predicted_class": predicted_class,
        "is_spam": is_spam,
        "spam_probability": round(prob_spam * 100, 2),
        "ham_probability": round(prob_ham * 100, 2),
        "confidence": round(confidence * 100, 2),
        "message": cleaned_text
    }
