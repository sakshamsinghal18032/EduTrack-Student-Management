/**
 * EduTrack — Chart.js Theme & Initialization Utilities
 */

const EduChartTheme = {
  navy: '#0f1b2d',
  navyLight: '#18283f',
  teal: '#00b4d8',
  tealLight: 'rgba(0, 180, 216, 0.2)',
  success: '#10b981',
  danger: '#ef4444',
  warning: '#f59e0b',
  fontFamily: "'Inter', sans-serif",
  gridColor: '#e2e8f0',
  textColor: '#475569',
};

// Global Chart.js defaults
if (typeof Chart !== 'undefined') {
  Chart.defaults.font.family = EduChartTheme.fontFamily;
  Chart.defaults.color = EduChartTheme.textColor;
}

/**
 * Initialize a Bar Chart
 */
function renderBarChart(canvasId, labels, data, datasetLabel = 'Count') {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;

  return new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: datasetLabel,
        data: data,
        backgroundColor: EduChartTheme.teal,
        hoverBackgroundColor: '#0096b7',
        borderRadius: 6,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false }
      },
      scales: {
        y: {
          beginAtZero: true,
          grid: { color: EduChartTheme.gridColor }
        },
        x: {
          grid: { display: false }
        }
      }
    }
  });
}

/**
 * Initialize a Line Chart (e.g. Attendance trend)
 */
function renderLineChart(canvasId, labels, data, datasetLabel = 'Attendance %') {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;

  return new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [{
        label: datasetLabel,
        data: data,
        borderColor: EduChartTheme.teal,
        backgroundColor: EduChartTheme.tealLight,
        fill: true,
        tension: 0.35,
        pointBackgroundColor: EduChartTheme.navy,
        pointBorderColor: '#fff',
        pointRadius: 4,
        pointHoverRadius: 6,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false }
      },
      scales: {
        y: {
          min: 0,
          max: 100,
          grid: { color: EduChartTheme.gridColor }
        },
        x: {
          grid: { display: false }
        }
      }
    }
  });
}

/**
 * Initialize a Doughnut Chart (e.g. Pass/Fail or Grade distribution)
 */
function renderDoughnutChart(canvasId, labels, data, backgroundColors = null) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;

  const colors = backgroundColors || [
    EduChartTheme.success,
    EduChartTheme.danger,
    EduChartTheme.teal,
    EduChartTheme.warning,
    EduChartTheme.navy,
    '#8b5cf6',
    '#ec4899',
  ];

  return new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: labels,
      datasets: [{
        data: data,
        backgroundColor: colors,
        borderWidth: 2,
        borderColor: '#fff',
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: { boxWidth: 14, padding: 12 }
        }
      },
      cutout: '68%'
    }
  });
}

/**
 * Initialize a Radar Chart (e.g. Student Subject-wise Performance)
 */
function renderRadarChart(canvasId, labels, data, datasetLabel = 'Performance %') {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;

  return new Chart(ctx, {
    type: 'radar',
    data: {
      labels: labels,
      datasets: [{
        label: datasetLabel,
        data: data,
        backgroundColor: EduChartTheme.tealLight,
        borderColor: EduChartTheme.teal,
        pointBackgroundColor: EduChartTheme.navy,
        pointBorderColor: '#fff',
        pointHoverBackgroundColor: '#fff',
        pointHoverBorderColor: EduChartTheme.teal,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        r: {
          min: 0,
          max: 100,
          ticks: { stepSize: 20 },
          grid: { color: EduChartTheme.gridColor }
        }
      }
    }
  });
}
