import os
import sys
import json
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)
import joblib

DATASET_DIR = os.path.join(os.path.dirname(__file__), 'dataset')
MODELS_DIR = os.path.join(os.path.dirname(__file__), 'models')
TSV_PATH = os.path.join(DATASET_DIR, 'sms.tsv')
CSV_PATH = os.path.join(DATASET_DIR, 'spam.csv')
MODEL_PATH = os.path.join(MODELS_DIR, 'spam_pipeline.pkl')
METRICS_PATH = os.path.join(MODELS_DIR, 'metrics.json')


def prepare_dataset():
    """Ensures spam.csv exists with standard 'label' and 'text' columns."""
    os.makedirs(DATASET_DIR, exist_ok=True)
    os.makedirs(MODELS_DIR, exist_ok=True)

    if not os.path.exists(CSV_PATH):
        if os.path.exists(TSV_PATH):
            print(f"Converting {TSV_PATH} to {CSV_PATH}...")
            df = pd.read_csv(TSV_PATH, sep='\t', names=['label', 'text'], encoding='utf-8')
            df.to_csv(CSV_PATH, index=False, encoding='utf-8')
            print(f"Created {CSV_PATH} with {len(df)} records.")
        else:
            raise FileNotFoundError(f"Neither {CSV_PATH} nor {TSV_PATH} was found.")

    # Load CSV
    try:
        df = pd.read_csv(CSV_PATH, encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(CSV_PATH, encoding='latin-1')

    # Normalize column names
    col_mapping = {}
    for col in df.columns:
        c_low = col.strip().lower()
        if c_low in ['v1', 'category', 'target', 'class']:
            col_mapping[col] = 'label'
        elif c_low in ['v2', 'message', 'sms', 'email', 'content']:
            col_mapping[col] = 'text'

    if col_mapping:
        df = df.rename(columns=col_mapping)

    # Ensure required columns
    if 'label' not in df.columns or 'text' not in df.columns:
        # Fallback to first two columns
        df = df.rename(columns={df.columns[0]: 'label', df.columns[1]: 'text'})

    # Keep only label and text
    df = df[['label', 'text']].copy()

    # Drop missing values
    initial_count = len(df)
    df.dropna(subset=['label', 'text'], inplace=True)

    # Normalize labels
    df['label'] = df['label'].astype(str).str.strip().str.lower()
    df = df[df['label'].isin(['ham', 'spam'])]

    # Clean text
    df['text'] = df['text'].astype(str).str.strip()
    df = df[df['text'].str.len() > 0]

    # Remove duplicates to prevent data leakage
    df.drop_duplicates(subset=['text'], inplace=True)
    dedup_count = len(df)

    print(f"Dataset loaded: {initial_count} initial records -> {dedup_count} clean unique records.")
    print(f"Class breakdown: Ham={sum(df['label'] == 'ham')}, Spam={sum(df['label'] == 'spam')}")

    # Map labels to binary: ham=0, spam=1
    df['target'] = df['label'].map({'ham': 0, 'spam': 1})
    
    # Save back clean CSV if needed
    df[['label', 'text']].to_csv(CSV_PATH, index=False, encoding='utf-8')
    return df


def train_and_evaluate():
    print("=" * 60)
    print("DIAGNOSE AI - Model Training & Evaluation Pipeline")
    print("=" * 60)

    df = prepare_dataset()
    X = df['text']
    y = df['target']

    # Stratified Train-Test Split (80% train, 20% test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print(f"\nTraining set size: {len(X_train)} samples")
    print(f"Testing set size:  {len(X_test)} samples (Stratified held-out)")

    # Build Pipeline: TF-IDF Vectorizer + Multinomial Naive Bayes
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(
            stop_words='english',
            lowercase=True,
            ngram_range=(1, 2),
            max_features=6000,
            sublinear_tf=True
        )),
        ('nb', MultinomialNB(alpha=0.15))
    ])

    print("\nFitting TF-IDF Vectorizer and Multinomial Naive Bayes on training data...")
    pipeline.fit(X_train, y_train)

    # Evaluate on held-out test data
    print("Evaluating model performance on held-out test dataset...")
    y_pred = pipeline.predict(X_test)
    y_pred_proba = pipeline.predict_proba(X_test)

    # Compute actual metrics
    acc = float(accuracy_score(y_test, y_pred))
    
    # Per-class metrics
    prec_spam = float(precision_score(y_test, y_pred, pos_label=1))
    rec_spam = float(recall_score(y_test, y_pred, pos_label=1))
    f1_spam = float(f1_score(y_test, y_pred, pos_label=1))
    support_spam = int(sum(y_test == 1))

    prec_ham = float(precision_score(y_test, y_pred, pos_label=0))
    rec_ham = float(recall_score(y_test, y_pred, pos_label=0))
    f1_ham = float(f1_score(y_test, y_pred, pos_label=0))
    support_ham = int(sum(y_test == 0))

    # Overall / macro / weighted
    macro_prec = float(precision_score(y_test, y_pred, average='macro'))
    macro_rec = float(recall_score(y_test, y_pred, average='macro'))
    macro_f1 = float(f1_score(y_test, y_pred, average='macro'))
    weighted_f1 = float(f1_score(y_test, y_pred, average='weighted'))

    # Confusion Matrix: [[TN, FP], [FN, TP]]
    # 0 = Ham, 1 = Spam
    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = [int(val) for val in cm.ravel()]

    clf_report = classification_report(y_test, y_pred, target_names=['Ham', 'Spam'], output_dict=True)

    tfidf_step = pipeline.named_steps['tfidf']
    vocab_size = len(tfidf_step.vocabulary_)

    metrics = {
        "accuracy": round(acc * 100, 2),
        "precision": round(macro_prec * 100, 2),
        "recall": round(macro_rec * 100, 2),
        "f1_score": round(macro_f1 * 100, 2),
        "weighted_f1": round(weighted_f1 * 100, 2),
        "vocab_size": vocab_size,
        "total_dataset_samples": len(df),
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "total_spam": int(sum(df['target'] == 1)),
        "total_ham": int(sum(df['target'] == 0)),
        "confusion_matrix": {
            "matrix": [[tn, fp], [fn, tp]],
            "true_negative": tn,
            "false_positive": fp,
            "false_negative": fn,
            "true_positive": tp,
            "tn_label": "Legitimate (Ham) classified as Ham",
            "fp_label": "Legitimate (Ham) classified as Spam (False Alarm)",
            "fn_label": "Spam classified as Ham (Missed Spam)",
            "tp_label": "Spam classified as Spam (Caught Spam)"
        },
        "classes": {
            "Spam": {
                "precision": round(prec_spam * 100, 2),
                "recall": round(rec_spam * 100, 2),
                "f1_score": round(f1_spam * 100, 2),
                "support": support_spam
            },
            "Ham": {
                "precision": round(prec_ham * 100, 2),
                "recall": round(rec_ham * 100, 2),
                "f1_score": round(f1_ham * 100, 2),
                "support": support_ham
            }
        },
        "model_parameters": {
            "algorithm": "Multinomial Naive Bayes",
            "alpha": 0.15,
            "vectorizer": "TF-IDF Vectorizer",
            "ngram_range": [1, 2],
            "max_features": 6000,
            "sublinear_tf": True
        }
    }

    # Save pipeline to disk
    joblib.dump(pipeline, MODEL_PATH)
    print(f"\nModel pipeline saved successfully to: {MODEL_PATH}")

    # Save metrics to disk
    with open(METRICS_PATH, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=4)
    print(f"Model metrics saved successfully to:  {METRICS_PATH}")

    # Print summary
    print("\n" + "=" * 60)
    print("EVALUATION RESULTS (HELD-OUT TEST SET)")
    print("=" * 60)
    print(f"Overall Accuracy:  {metrics['accuracy']}%")
    print(f"Macro Precision:   {metrics['precision']}%")
    print(f"Macro Recall:      {metrics['recall']}%")
    print(f"Macro F1-Score:    {metrics['f1_score']}%")
    print("-" * 60)
    print("Per-Class Breakdown:")
    print(f"  Spam -> Precision: {metrics['classes']['Spam']['precision']}%, Recall: {metrics['classes']['Spam']['recall']}%, F1: {metrics['classes']['Spam']['f1_score']}%, Support: {metrics['classes']['Spam']['support']}")
    print(f"  Ham  -> Precision: {metrics['classes']['Ham']['precision']}%, Recall: {metrics['classes']['Ham']['recall']}%, F1: {metrics['classes']['Ham']['f1_score']}%, Support: {metrics['classes']['Ham']['support']}")
    print("-" * 60)
    print("Confusion Matrix:")
    print(f"  True Negatives (Ham -> Ham):   {tn}")
    print(f"  False Positives (Ham -> Spam): {fp}")
    print(f"  False Negatives (Spam -> Ham): {fn}")
    print(f"  True Positives (Spam -> Spam): {tp}")
    print("=" * 60)

    # Test sample predictions
    sample_spam = "Congratulations! You have won a free prize. Claim your reward now!"
    sample_ham = "Hello, your meeting is scheduled for tomorrow at 10 AM. Please join on time."
    
    spam_res = pipeline.predict_proba([sample_spam])[0]
    ham_res = pipeline.predict_proba([sample_ham])[0]

    print("\nSample Sanity Check:")
    print(f"Sample SPAM: '{sample_spam}' -> Ham={spam_res[0]:.4f}, Spam={spam_res[1]:.4f} => {'SPAM' if spam_res[1] > 0.5 else 'HAM'}")
    print(f"Sample HAM:  '{sample_ham}' -> Ham={ham_res[0]:.4f}, Spam={ham_res[1]:.4f} => {'SPAM' if ham_res[1] > 0.5 else 'HAM'}")

    return metrics


if __name__ == '__main__':
    train_and_evaluate()
