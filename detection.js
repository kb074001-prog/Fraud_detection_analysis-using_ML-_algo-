/**
 * DIAGNOSE AI - Message Analyzer & Threat Scanner
 * Handles text input, clipboard operations, 4-stage AI scanning animation,
 * asynchronous classification API calls, result rendering, and report downloads.
 */

document.addEventListener('DOMContentLoaded', () => {
  const messageInput = document.getElementById('messageInput');
  const charCount = document.getElementById('charCount');
  const wordCount = document.getElementById('wordCount');
  const btnAnalyze = document.getElementById('btnAnalyze');
  const btnClearInput = document.getElementById('btnClearInput');
  const btnPasteClipboard = document.getElementById('btnPasteClipboard');
  const btnSampleSpam = document.getElementById('btnSampleSpam');
  const btnSampleHam = document.getElementById('btnSampleHam');

  const scanningCard = document.getElementById('scanningCard');
  const scanningProgressFill = document.getElementById('scanningProgressFill');
  const scanningPercent = document.getElementById('scanningPercent');
  const resultCardContainer = document.getElementById('resultCardContainer');
  const resultCard = document.getElementById('resultCard');

  const btnCopyResult = document.getElementById('btnCopyResult');
  const btnDownloadReport = document.getElementById('btnDownloadReport');
  const btnAnalyzeAnother = document.getElementById('btnAnalyzeAnother');

  let currentAnalysisResult = null;

  // Textarea metrics update
  function updateCounters() {
    const text = messageInput.value;
    charCount.textContent = text.length;

    const trimmed = text.trim();
    const words = trimmed.length > 0 ? trimmed.split(/\s+/).length : 0;
    wordCount.textContent = words;
  }

  messageInput.addEventListener('input', updateCounters);

  // Clear button
  btnClearInput.addEventListener('click', () => {
    messageInput.value = '';
    updateCounters();
    resultCardContainer.style.display = 'none';
    messageInput.focus();
    showToast('Input cleared.', 'info');
  });

  // Paste from clipboard
  btnPasteClipboard.addEventListener('click', async () => {
    try {
      if (navigator.clipboard && navigator.clipboard.readText) {
        const text = await navigator.clipboard.readText();
        messageInput.value = text;
        updateCounters();
        showToast('Pasted from clipboard.', 'success');
      } else {
        showToast('Clipboard access not permitted by browser.', 'error');
      }
    } catch (err) {
      showToast('Clipboard access denied or empty.', 'error');
    }
  });

  // Sample Spam button
  btnSampleSpam.addEventListener('click', () => {
    messageInput.value = "Congratulations! You have won a free prize. Claim your reward now!";
    updateCounters();
    resultCardContainer.style.display = 'none';
    showToast('Inserted Spam sample message.', 'info');
  });

  // Sample Ham button
  btnSampleHam.addEventListener('click', () => {
    messageInput.value = "Hello, your meeting is scheduled for tomorrow at 10 AM. Please join on time.";
    updateCounters();
    resultCardContainer.style.display = 'none';
    showToast('Inserted Legitimate (Ham) sample message.', 'info');
  });

  // Analyze Message Button Click Handler
  btnAnalyze.addEventListener('click', async () => {
    const text = messageInput.value.trim();
    if (!text) {
      showToast('Please enter an email or SMS message to analyze.', 'error');
      messageInput.focus();
      return;
    }

    // Disable button & hide previous result
    btnAnalyze.disabled = true;
    resultCardContainer.style.display = 'none';
    scanningCard.style.display = 'block';

    // Start 4-stage scanning animation
    await runScanningAnimation();

    // Perform real classification
    try {
      const response = await fetch('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text })
      });

      const data = await response.json();

      if (!data.success) {
        scanningCard.style.display = 'none';
        btnAnalyze.disabled = false;
        showToast(data.error || 'Prediction failed.', 'error');
        return;
      }

      currentAnalysisResult = data;
      currentAnalysisResult.original_text = text;

      // Render Result Card
      renderResultCard(data);

      // Hide scanner, show result
      scanningCard.style.display = 'none';
      resultCardContainer.style.display = 'block';
      resultCardContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });

      showToast('AI analysis complete!', 'success');

    } catch (err) {
      scanningCard.style.display = 'none';
      showToast(`Network error: ${err.message}`, 'error');
    } finally {
      btnAnalyze.disabled = false;
    }
  });

  /**
   * Professional 4-Stage AI Scanning Animation
   */
  async function runScanningAnimation() {
    const stages = [
      { id: 'stageStep1', progress: 25, delay: 250 },
      { id: 'stageStep2', progress: 50, delay: 250 },
      { id: 'stageStep3', progress: 75, delay: 300 },
      { id: 'stageStep4', progress: 100, delay: 250 }
    ];

    // Reset all stages
    for (let i = 1; i <= 4; i++) {
      const el = document.getElementById(`stageStep${i}`);
      el.className = 'stage-step';
    }
    scanningProgressFill.style.width = '0%';
    scanningPercent.textContent = '0%';

    for (let i = 0; i < stages.length; i++) {
      const stage = stages[i];
      const el = document.getElementById(stage.id);

      el.classList.add('active');
      scanningProgressFill.style.width = `${stage.progress}%`;
      scanningPercent.textContent = `${stage.progress}%`;

      await new Promise(resolve => setTimeout(resolve, stage.delay));

      el.classList.remove('active');
      el.classList.add('completed');
    }
  }

  /**
   * Renders the Premium Prediction Result Card
   */
  function renderResultCard(data) {
    const isSpam = (data.predicted_class === 'SPAM');

    // Card styling
    resultCard.className = `glass-card result-card ${isSpam ? 'spam-card' : 'ham-card'}`;

    // Header badge & title
    const resultBadge = document.getElementById('resultBadge');
    const resultTitle = document.getElementById('resultTitle');

    if (isSpam) {
      resultBadge.innerHTML = `
        <span class="result-badge-large spam">
          <i data-lucide="shield-alert" style="width: 22px; height: 22px;"></i>
          <span>SPAM</span>
        </span>
      `;
      resultTitle.textContent = 'SPAM DETECTED';
      resultTitle.style.color = '#F87171';
    } else {
      resultBadge.innerHTML = `
        <span class="result-badge-large ham">
          <i data-lucide="shield-check" style="width: 22px; height: 22px;"></i>
          <span>NOT SPAM</span>
        </span>
      `;
      resultTitle.textContent = 'LEGITIMATE MESSAGE (NOT SPAM)';
      resultTitle.style.color = '#34D399';
    }

    // Record ID & Timestamp
    document.getElementById('resultMetaId').textContent = `Record ID: #${data.message_id || '--'}`;
    document.getElementById('resultTimestamp').textContent = `Analyzed: ${data.timestamp || 'Just now'}`;

    // Confidence badge
    document.getElementById('confidenceBadge').textContent = `Confidence: ${data.confidence}%`;

    // Probability Bars
    const spamPct = data.spam_probability;
    const hamPct = data.ham_probability;

    document.getElementById('spamProbText').textContent = `${spamPct}%`;
    document.getElementById('spamProbBar').style.width = `${spamPct}%`;

    document.getElementById('hamProbText').textContent = `${hamPct}%`;
    document.getElementById('hamProbBar').style.width = `${hamPct}%`;

    // Explanation
    document.getElementById('explanationText').textContent =
      data.explanation || "DIAGNOSE AI analyzed the message using a trained Multinomial Naive Bayes model and classified it based on learned text patterns.";

    if (window.lucide) {
      lucide.createIcons();
    }
  }

  // Copy Result Button
  btnCopyResult.addEventListener('click', () => {
    if (!currentAnalysisResult) return;
    const res = currentAnalysisResult;
    const summaryText = `[DIAGNOSE AI Threat Analysis Report]
Record ID: #${res.message_id || 'N/A'}
Classification: ${res.predicted_class}
Confidence: ${res.confidence}%
Spam Probability: ${res.spam_probability}%
Ham Probability: ${res.ham_probability}%
Timestamp: ${res.timestamp || new Date().toISOString()}

Message Text:
${res.original_text || messageInput.value}

Diagnostic Explanation:
${res.explanation}
`;
    copyTextToClipboard(summaryText);
  });

  // Download Report Button
  btnDownloadReport.addEventListener('click', () => {
    if (!currentAnalysisResult) return;
    const res = currentAnalysisResult;
    const reportContent = `=====================================================
DIAGNOSE AI - Intelligent Threat Analysis Report
Tagline: Detect Spam. Stay Secure.
=====================================================

RECORD METADATA
-----------------------------------------------------
Record ID:          #${res.message_id || 'N/A'}
Evaluation Engine:  Multinomial Naive Bayes + TF-IDF
Timestamp:          ${res.timestamp || new Date().toISOString()}

PREDICTION RESULT
-----------------------------------------------------
Final Class:        ${res.predicted_class}
Confidence Score:   ${res.confidence}%
Spam Probability:   ${res.spam_probability}%
Ham Probability:    ${res.ham_probability}%

DIAGNOSTIC EXPLANATION
-----------------------------------------------------
${res.explanation}

INPUT MESSAGE CONTENT
-----------------------------------------------------
${res.original_text || messageInput.value}

=====================================================
Generated by DIAGNOSE AI Platform (http://127.0.0.1:5000/)
=====================================================
`;

    const blob = new Blob([reportContent], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `DiagnoseAI_Report_${res.message_id || Date.now()}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    showToast('Analysis report downloaded successfully.', 'success');
  });

  // Analyze Another Message
  btnAnalyzeAnother.addEventListener('click', () => {
    messageInput.value = '';
    updateCounters();
    resultCardContainer.style.display = 'none';
    window.scrollTo({ top: 0, behavior: 'smooth' });
    messageInput.focus();
  });
});
