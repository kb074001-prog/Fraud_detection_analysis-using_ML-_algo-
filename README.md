# DIAGNOSE AI
### Detect Spam. Stay Secure.

**AI-Powered Spam & Legitimate Message Detection System**

![DIAGNOSE AI](https://img.shields.io/badge/DIAGNOSE%20AI-v2.4.0-6366F1?style=for-the-badge&logo=shield&logoColor=white)
![Model](https://img.shields.io/badge/Model-Multinomial%20Naive%20Bayes-06B6D4?style=for-the-badge)
![Accuracy](https://img.shields.io/badge/Test%20Accuracy-98.35%25-10B981?style=for-the-badge)
![Architecture](https://img.shields.io/badge/Architecture-TF--IDF%20%2B%20Laplace%20Smoothing-8B5CF6?style=for-the-badge)

---

## 1. Project Introduction

**DIAGNOSE AI** is an enterprise-grade cybersecurity SaaS web application that provides real-time intelligent classification of email and SMS messages into **SPAM** and **NOT SPAM (HAM)**. 

Built using **Python, Flask, Scikit-learn, and SQLite**, DIAGNOSE AI replaces static prototypes with a production-ready system where every prediction, confidence score, dashboard statistic, and evaluation metric is computed directly from genuine machine learning inferences and database records.

---

## 2. Core Features

- **Live AI Threat Analyzer**: Full-featured message scanner with character/word counting, sample injections, and one-click clipboard paste.
- **4-Stage AI Scanning Animation**: Multi-stage visual scanner simulating feature extraction, vectorization, and inference before revealing results.
- **Calibrated Probabilities**: Displays exact `predict_proba()` confidence percentages with animated dual-progress indicators for both Spam and Ham classes.
- **Executive Security Dashboard**: Real-time KPI statistics cards, interactive Chart.js visualizations (timeline line chart, proportional doughnut chart, volume bar chart), and recent detection logs.
- **Searchable Audit History**: Full SQLite-backed audit trail featuring keyword search, category filtering (Spam vs. Ham), date sorting, individual deletions, and history wipe controls.
- **Educational Model Theory**: Deep-dive walkthrough of Bayes' Theorem, prior/likelihood/posterior probability formulations, Laplace smoothing, and interactive pipeline diagrams.
- **Transparent Performance Evaluation**: Held-out test set benchmark reporting 98.35% accuracy, interactive confusion matrix heatmap, and per-class precision/recall metrics.
- **RESTful API v1**: Complete set of JSON endpoints for external integration (`/api/predict`, `/api/statistics`, `/api/history`, `/api/performance`).
- **Cybersecurity SaaS Design System**: 40% Modern SaaS Dashboard, 25% Glassmorphism, 20% Bento Grid, 15% Cyber UI with midnight navy, electric indigo, and neon cyan accents.

---

## 3. Technology Stack

### Backend
- **Python 3.10+ / 3.14**
- **Flask**: Micro web framework with Jinja2 templating
- **SQLite3**: ACID-compliant relational persistence with indexed history records

### Machine Learning & Data Science
- **Scikit-learn**:
  - `TfidfVectorizer`: Sublinear term-frequency scaling, unigram + bigram feature extraction, 6,000 maximum vocabulary
  - `MultinomialNB`: Laplace additive smoothing ($\alpha = 0.15$)
  - `Pipeline`: Encapsulated preprocessing and classifier pipeline
  - Stratified 80/20 train-test split with zero data leakage
- **Pandas & NumPy**: Data ingestion, normalization, and evaluation matrices
- **Joblib**: Model serialization and persistence (`models/spam_pipeline.pkl`)

### Frontend
- **HTML5 & Modern CSS3** (Vanilla CSS Variables, Backdrop Filter Glassmorphism, Bento Grid layout)
- **Vanilla JavaScript (ES6+)**: Asynchronous fetch API, clipboard integration, animated progress
- **Chart.js**: Responsive canvas-based charts
- **Lucide Icons**: Futuristic SVG cybersecurity iconography
- **Google Fonts**: *Space Grotesk* (Headings), *Inter* (Body), *Plus Jakarta Sans* (Dashboard)

---

## 4. Project Structure

```text
spam_emails/
│
├── app.py                      # Flask backend entrypoint & REST API
├── train_model.py              # ML training, evaluation & metrics generation script
├── requirements.txt            # Python dependencies
├── README.md                   # Comprehensive platform documentation
│
├── dataset/
│   ├── sms.tsv                 # Raw UCI SMS Spam Collection source
│   └── spam.csv                # Normalized, deduplicated dataset
│
├── models/
│   ├── spam_pipeline.pkl       # Serialized Scikit-learn TF-IDF + MultinomialNB pipeline
│   └── metrics.json            # Exact held-out test evaluation scores
│
├── database/
│   └── spam_history.db         # SQLite persistent detection history database
│
├── templates/
│   ├── base.html               # Master layout with sidebar & top navbar
│   ├── dashboard.html          # Executive KPI security dashboard
│   ├── detection.html          # AI Message Analyzer & 4-stage scanner
│   ├── model_info.html         # Educational ML theory & Bayes' theorem
│   ├── performance.html        # Held-out benchmark metrics & confusion matrix
│   ├── history.html            # Searchable detection audit log
│   └── settings.html           # System configuration & API documentation
│
├── static/
│   ├── css/
│   │   └── style.css           # Premium cyber design system & glassmorphism
│   ├── js/
│   │   ├── script.js           # Global navigation, toast & modal engine
│   │   ├── dashboard.js        # Chart.js line, doughnut & bar renderers
│   │   ├── detection.js        # Scanner animation & prediction workflow
│   │   └── charts.js           # Precision/recall & evaluation radar charts
│   └── images/
│
└── utils/
    ├── __init__.py
    ├── database.py             # SQLite helper functions & parameterized queries
    └── ml_utils.py             # Model loading, validation & inference utilities
```

---

## 5. Dataset Information

The model is trained on the canonical **SMS Spam Collection Dataset** (UCI Machine Learning Repository):
- **Initial Records**: 5,572 messages
- **Clean Unique Records (after deduplication)**: 5,158 messages
- **Legitimate (Ham) Count**: 4,516 messages (87.55%)
- **Spam Count**: 642 messages (12.45%)
- **Train / Test Split**: 80% Training (4,126 messages) / 20% Held-Out Testing (1,032 messages) stratified by class.

---

## 6. Machine Learning Workflow & Evaluation

```
Raw Message 
    → Text Cleaning & Accent Normalization 
    → Tokenization (Unigrams & Bigrams) 
    → TF-IDF Sparse Vectorization (Max 6,000 features, Sublinear TF) 
    → Multinomial Naive Bayes (α = 0.15) 
    → Calibrated Posterior Probability [P(Spam), P(Ham)] 
    → Final Binary Classification [SPAM / NOT SPAM]
```

### Official Evaluation Results (Held-Out Test Set: N = 1,032)

| Metric | Score | Notes |
|---|---|---|
| **Overall Accuracy** | **98.35%** | Correctly classified test instances |
| **Macro Precision** | **97.95%** | Average precision across both classes |
| **Macro Recall** | **94.37%** | Average recall across both classes |
| **Macro F1-Score** | **96.06%** | Harmonic mean of precision and recall |
| **Spam Precision** | **97.44%** | Extremely low false positive rate |
| **Spam Recall** | **89.06%** | High capture rate of actual spam threats |
| **Spam F1-Score** | **93.06%** | Comprehensive threat defense metric |
| **Ham Precision** | **98.47%** | Legitimate email delivery safety |
| **Ham Recall** | **99.67%** | Minimal false alarms (only 3 in 904 test hams) |

### Confusion Matrix

```
                 PREDICTED HAM    PREDICTED SPAM
ACTUAL HAM            901                3       (False Positives = 3)
ACTUAL SPAM            14              114       (True Positives  = 114)
```

---

## 7. Installation & Setup Instructions

### Step 1: Create a Virtual Environment

```bash
# Windows (PowerShell)
python -m venv venv

# macOS / Linux
python3 -m venv venv
```

### Step 2: Activate the Virtual Environment

```bash
# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Windows (Command Prompt)
.\venv\Scripts\activate.bat

# macOS / Linux
source venv/bin/activate
```

### Step 3: Install Required Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Verify or Download the Dataset

The dataset is included inside `dataset/spam.csv` and `dataset/sms.tsv`. If rebuilding from scratch:
```bash
# PowerShell
curl.exe -sL -o dataset/sms.tsv https://raw.githubusercontent.com/justmarkham/pycon-2016-tutorial/master/data/sms.tsv
```

### Step 5: Train the Model

```bash
python train_model.py
```
*This fits the TF-IDF vectorizer and Multinomial Naive Bayes model on training data, evaluates on the held-out test set, saves `models/spam_pipeline.pkl`, and exports exact metrics to `models/metrics.json`.*

### Step 6: Run the Flask Web Application

```bash
python app.py
```

Open your browser and navigate to:
**http://127.0.0.1:5000/**

---

## 8. REST API Documentation

### 1. Predict Message
- **Endpoint**: `POST /api/predict`
- **Request Body**:
  ```json
  {
    "message": "Congratulations! You have won a $1,000 Walmart gift card. Claim here now."
  }
  ```
- **Response**:
  ```json
  {
    "confidence": 99.98,
    "explanation": "DIAGNOSE AI analyzed the message using a trained Multinomial Naive Bayes model and classified it based on learned text patterns.",
    "ham_probability": 0.02,
    "is_spam": true,
    "message_id": 13,
    "predicted_class": "SPAM",
    "spam_probability": 99.98,
    "success": true,
    "timestamp": "2026-11-24 13:30:00"
  }
  ```

### 2. Dashboard Statistics
- **Endpoint**: `GET /api/statistics`
- **Response**:
  ```json
  {
    "recent_predictions": [...],
    "statistics": {
      "activity": [...],
      "spam_rate": 50.0,
      "total_ham": 6,
      "total_messages": 12,
      "total_spam": 6
    },
    "success": true
  }
  ```

### 3. Detection History
- **Endpoint**: `GET /api/history?page=1&limit=10&filter=all&sort=DESC`
- **Response**:
  ```json
  {
    "limit": 10,
    "page": 1,
    "records": [...],
    "success": true,
    "total": 12,
    "total_pages": 2
  }
  ```

### 4. Delete Single Record
- **Endpoint**: `DELETE /api/history/<record_id>`
- **Response**: `{"success": true, "message": "Record #X was successfully removed."}`

### 5. Clear All History
- **Endpoint**: `DELETE /api/history`
- **Response**: `{"success": true, "message": "All detection history records have been cleared."}`

---

## 9. Design System Palette

| Element | Color Name | Hex Code |
|---|---|---|
| Main Background | Midnight Navy | `#0B1120` |
| Secondary Background | Deep Navy | `#111827` |
| Card Background | Dark Slate | `#172033` |
| Primary Accent | Electric Indigo | `#6366F1` |
| Secondary Accent | Neon Cyan | `#06B6D4` |
| Purple Accent | Violet | `#8B5CF6` |
| Spam Indicator | Neon Red | `#EF4444` |
| Ham Indicator | Emerald Green | `#10B981` |
| Main Text | White | `#F8FAFC` |
| Secondary Text | Slate Gray | `#94A3B8` |
| Border | Slate | `#334155` |

---

## 10. Future Improvements

1. **Transformer Ensembles**: Experimenting with distilled lightweight BERT/RoBERTa embeddings alongside Naive Bayes for hybrid low-latency inference.
2. **Multi-Language Support**: Expanding multilingual tokenization for Spanish, German, French, and Hindi spam corpora.
3. **Phishing URL Scanner**: Integrating VirusTotal or Google Safe Browsing API hooks to inspect embedded hyperlink destinations.
4. **Browser Extension**: Manifest V3 extension to highlight suspicious emails directly in Gmail and Outlook Web.
