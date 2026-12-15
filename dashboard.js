/**
 * DIAGNOSE AI - Dashboard Charts & Live Statistics
 * Uses Chart.js to render real-time interactive visualizations from actual SQLite data.
 */

let activityChartInstance = null;
let ratioChartInstance = null;
let volumeChartInstance = null;

document.addEventListener('DOMContentLoaded', () => {
  initDashboardCharts();
});

async function initDashboardCharts() {
  try {
    const res = await fetch('/api/statistics');
    const data = await res.json();

    if (!data.success) {
      console.error('Failed to load dashboard statistics:', data.error);
      return;
    }

    const stats = data.statistics;
    renderActivityLineChart(stats.activity || []);
    renderRatioDoughnutChart(stats.total_ham || 0, stats.total_spam || 0);
    renderVolumeBarChart(stats.total_ham || 0, stats.total_spam || 0);

  } catch (err) {
    console.error('Error fetching dashboard statistics:', err);
  }
}

/**
 * 1. Detection Activity Line Chart
 */
function renderActivityLineChart(activityData) {
  const ctx = document.getElementById('activityLineChart');
  if (!ctx) return;

  // Prepare dates and series
  let labels = [];
  let totalData = [];
  let spamData = [];
  let hamData = [];

  if (activityData && activityData.length > 0) {
    activityData.forEach(row => {
      labels.push(row.activity_date);
      totalData.push(row.total_count);
      spamData.push(row.spam_count);
      hamData.push(row.ham_count);
    });
  } else {
    labels = ['No Data Yet'];
    totalData = [0];
    spamData = [0];
    hamData = [0];
  }

  if (activityChartInstance) {
    activityChartInstance.destroy();
  }

  // Gradients for line fill
  const chartContext = ctx.getContext('2d');
  const gradIndigo = chartContext.createLinearGradient(0, 0, 0, 260);
  gradIndigo.addColorStop(0, 'rgba(99, 102, 241, 0.4)');
  gradIndigo.addColorStop(1, 'rgba(99, 102, 241, 0.0)');

  const gradCyan = chartContext.createLinearGradient(0, 0, 0, 260);
  gradCyan.addColorStop(0, 'rgba(6, 182, 212, 0.35)');
  gradCyan.addColorStop(1, 'rgba(6, 182, 212, 0.0)');

  activityChartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Total Scans',
          data: totalData,
          borderColor: '#6366F1',
          backgroundColor: gradIndigo,
          borderWidth: 3,
          fill: true,
          tension: 0.35,
          pointBackgroundColor: '#6366F1',
          pointBorderColor: '#FFFFFF',
          pointBorderWidth: 2,
          pointRadius: 4,
          pointHoverRadius: 6
        },
        {
          label: 'Spam Detected',
          data: spamData,
          borderColor: '#EF4444',
          backgroundColor: 'transparent',
          borderWidth: 2,
          borderDash: [5, 5],
          tension: 0.35,
          pointBackgroundColor: '#EF4444',
          pointRadius: 3
        },
        {
          label: 'Legitimate (Ham)',
          data: hamData,
          borderColor: '#10B981',
          backgroundColor: 'transparent',
          borderWidth: 2,
          tension: 0.35,
          pointBackgroundColor: '#10B981',
          pointRadius: 3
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
          cornerRadius: 8
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(51, 65, 85, 0.3)' },
          ticks: { color: '#64748B', font: { family: 'Inter', size: 11 } }
        },
        y: {
          grid: { color: 'rgba(51, 65, 85, 0.3)' },
          ticks: { color: '#64748B', font: { family: 'Inter', size: 11 }, precision: 0 },
          beginAtZero: true
        }
      }
    }
  });
}

/**
 * 2. Spam vs Ham Doughnut Chart
 */
function renderRatioDoughnutChart(hamCount, spamCount) {
  const ctx = document.getElementById('ratioDoughnutChart');
  if (!ctx) return;

  if (ratioChartInstance) {
    ratioChartInstance.destroy();
  }

  const total = hamCount + spamCount;
  const centerVal = document.getElementById('doughnutCenterVal');
  if (centerVal) {
    centerVal.textContent = total;
  }

  ratioChartInstance = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Legitimate (Ham)', 'Spam'],
      datasets: [{
        data: total > 0 ? [hamCount, spamCount] : [1, 0],
        backgroundColor: [
          '#10B981', // Emerald Green
          '#EF4444'  // Neon Red
        ],
        hoverBackgroundColor: [
          '#34D399',
          '#F87171'
        ],
        borderColor: '#172033',
        borderWidth: 3,
        hoverOffset: 6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '76%',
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
              const count = context.raw || 0;
              const pct = total > 0 ? ((count / total) * 100).toFixed(1) : 0;
              return ` ${context.label}: ${count} (${pct}%)`;
            }
          }
        }
      }
    }
  });
}

/**
 * 3. Classification Distribution Bar Chart
 */
function renderVolumeBarChart(hamCount, spamCount) {
  const ctx = document.getElementById('volumeBarChart');
  if (!ctx) return;

  if (volumeChartInstance) {
    volumeChartInstance.destroy();
  }

  volumeChartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Legitimate (Ham)', 'Spam'],
      datasets: [{
        label: 'Message Volume',
        data: [hamCount, spamCount],
        backgroundColor: [
          'rgba(16, 185, 129, 0.75)',
          'rgba(239, 68, 68, 0.75)'
        ],
        borderColor: [
          '#10B981',
          '#EF4444'
        ],
        borderWidth: 1.5,
        borderRadius: 8,
        barThickness: 36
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
          padding: 12
        }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { color: '#94A3B8', font: { family: 'Inter', size: 12, weight: 600 } }
        },
        y: {
          grid: { color: 'rgba(51, 65, 85, 0.3)' },
          ticks: { color: '#64748B', precision: 0 },
          beginAtZero: true
        }
      }
    }
  });
}
