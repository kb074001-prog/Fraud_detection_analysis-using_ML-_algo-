/**
 * DIAGNOSE AI - Model Performance Charts
 * Renders precision/recall comparisons and evaluation radar from actual test metrics.
 */

document.addEventListener('DOMContentLoaded', () => {
  initPerformanceCharts();
});

async function initPerformanceCharts() {
  let metrics = window.DIAGNOSE_METRICS;

  if (!metrics) {
    try {
      const res = await fetch('/api/performance');
      const data = await res.json();
      if (data.success) {
        metrics = data.metrics;
      }
    } catch (e) {
      console.error('Failed to load performance metrics:', e);
      return;
    }
  }

  if (!metrics) return;

  renderPrecisionRecallChart(metrics);
  renderPerformanceRadarChart(metrics);
}

/**
 * 1. Precision & Recall Comparison Bar Chart
 */
function renderPrecisionRecallChart(metrics) {
  const ctx = document.getElementById('precisionRecallChart');
  if (!ctx) return;

  const spam = metrics.classes.Spam;
  const ham = metrics.classes.Ham;

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Precision', 'Recall', 'F1-Score'],
      datasets: [
        {
          label: 'Spam Class',
          data: [spam.precision, spam.recall, spam.f1_score],
          backgroundColor: 'rgba(239, 68, 68, 0.75)',
          borderColor: '#EF4444',
          borderWidth: 1.5,
          borderRadius: 6
        },
        {
          label: 'Ham (Legitimate)',
          data: [ham.precision, ham.recall, ham.f1_score],
          backgroundColor: 'rgba(16, 185, 129, 0.75)',
          borderColor: '#10B981',
          borderWidth: 1.5,
          borderRadius: 6
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: true,
          position: 'top',
          labels: {
            color: '#94A3B8',
            font: { family: 'Inter', size: 12 },
            usePointStyle: true,
            boxWidth: 8
          }
        },
        tooltip: {
          backgroundColor: 'rgba(23, 32, 51, 0.95)',
          titleColor: '#FFFFFF',
          bodyColor: '#94A3B8',
          borderColor: '#334155',
          borderWidth: 1,
          padding: 12,
          callbacks: {
            label: function(context) {
              return ` ${context.dataset.label}: ${context.raw}%`;
            }
          }
        }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { color: '#94A3B8', font: { family: 'Inter', size: 12, weight: 600 } }
        },
        y: {
          min: 80,
          max: 100,
          grid: { color: 'rgba(51, 65, 85, 0.3)' },
          ticks: {
            color: '#64748B',
            font: { family: 'Inter', size: 11 },
            callback: value => value + '%'
          }
        }
      }
    }
  });
}

/**
 * 2. Model Performance Radar Chart
 */
function renderPerformanceRadarChart(metrics) {
  const ctx = document.getElementById('performanceRadarChart');
  if (!ctx) return;

  new Chart(ctx, {
    type: 'radar',
    data: {
      labels: ['Accuracy', 'Precision', 'Recall', 'F1-Score', 'Ham Recall', 'Spam Prec'],
      datasets: [{
        label: 'Trained Model Parity (%)',
        data: [
          metrics.accuracy,
          metrics.precision,
          metrics.recall,
          metrics.f1_score,
          metrics.classes.Ham.recall,
          metrics.classes.Spam.precision
        ],
        fill: true,
        backgroundColor: 'rgba(99, 102, 241, 0.25)',
        borderColor: '#6366F1',
        pointBackgroundColor: '#06B6D4',
        pointBorderColor: '#FFFFFF',
        pointHoverBackgroundColor: '#FFFFFF',
        pointHoverBorderColor: '#06B6D4',
        borderWidth: 2,
        pointRadius: 4
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: 'rgba(23, 32, 51, 0.95)',
          titleColor: '#FFFFFF',
          bodyColor: '#94A3B8',
          borderColor: '#334155',
          borderWidth: 1,
          padding: 12,
          callbacks: {
            label: function(context) {
              return ` Metric Score: ${context.raw}%`;
            }
          }
        }
      },
      scales: {
        r: {
          min: 80,
          max: 100,
          angleLines: { color: 'rgba(51, 65, 85, 0.4)' },
          grid: { color: 'rgba(51, 65, 85, 0.4)' },
          pointLabels: {
            color: '#CBD5E1',
            font: { family: 'Inter', size: 11, weight: 600 }
          },
          ticks: {
            display: false,
            stepSize: 5
          }
        }
      }
    }
  });
}
