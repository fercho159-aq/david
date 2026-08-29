/* =============================================
   FITPRO - CHART.JS CONFIGURATIONS
   charts.js — Dark theme chart factory
   ============================================= */

// ─── Global Chart.js defaults ───────────────────────────
function initChartDefaults() {
  if (typeof Chart === 'undefined') return;

  Chart.defaults.color = '#999999';
  Chart.defaults.borderColor = 'rgba(255,255,255,0.06)';
  Chart.defaults.font.family = "'Inter', sans-serif";
  Chart.defaults.font.size = 12;

  Chart.defaults.plugins.legend.labels.color = '#e0e0e0';
  Chart.defaults.plugins.legend.labels.padding = 16;
  Chart.defaults.plugins.legend.labels.usePointStyle = true;
  Chart.defaults.plugins.legend.labels.pointStyleWidth = 8;

  Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(17,17,17,0.95)';
  Chart.defaults.plugins.tooltip.borderColor = 'rgba(201,168,76,0.3)';
  Chart.defaults.plugins.tooltip.borderWidth = 1;
  Chart.defaults.plugins.tooltip.titleColor = '#c9a84c';
  Chart.defaults.plugins.tooltip.bodyColor = '#e0e0e0';
  Chart.defaults.plugins.tooltip.padding = 10;
  Chart.defaults.plugins.tooltip.cornerRadius = 8;
  Chart.defaults.plugins.tooltip.displayColors = true;
}

// ─── Color palette ──────────────────────────────────────
const CHART_COLORS = {
  gold:       'rgba(201, 168, 76, 1)',
  goldAlpha:  'rgba(201, 168, 76, 0.25)',
  goldLight:  'rgba(240, 192, 64, 1)',
  goldFill:   'rgba(201, 168, 76, 0.15)',
  success:    'rgba(68, 255, 136, 1)',
  error:      'rgba(255, 68, 68, 1)',
  info:       'rgba(68, 136, 255, 1)',
  purple:     'rgba(160, 80, 255, 1)',
  teal:       'rgba(64, 210, 200, 1)',
  orange:     'rgba(255, 140, 50, 1)',
  multiAlpha: [
    'rgba(201,168,76,0.85)',
    'rgba(68,255,136,0.85)',
    'rgba(68,136,255,0.85)',
    'rgba(255,68,68,0.85)',
    'rgba(160,80,255,0.85)',
    'rgba(255,140,50,0.85)',
  ],
};

// ─── Radar Chart ─────────────────────────────────────────
function createRadarChart(canvasId, labels, data, dataLabel = 'Tu composición') {
  const ctx = document.getElementById(canvasId);
  if (!ctx || typeof Chart === 'undefined') return null;

  if (ctx._chart) ctx._chart.destroy();

  const chart = new Chart(ctx, {
    type: 'radar',
    data: {
      labels,
      datasets: [{
        label: dataLabel,
        data,
        backgroundColor: CHART_COLORS.goldFill,
        borderColor: CHART_COLORS.gold,
        borderWidth: 2,
        pointBackgroundColor: CHART_COLORS.gold,
        pointBorderColor: '#fff',
        pointBorderWidth: 1.5,
        pointRadius: 5,
        pointHoverRadius: 7,
        pointHoverBackgroundColor: CHART_COLORS.goldLight,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: { display: true, position: 'top' },
      },
      scales: {
        r: {
          angleLines:  { color: 'rgba(255,255,255,0.06)' },
          grid:        { color: 'rgba(255,255,255,0.06)' },
          pointLabels: { color: '#c9a84c', font: { size: 11, weight: '600' } },
          ticks: {
            backdropColor: 'transparent',
            color: '#666',
            font: { size: 9 },
            stepSize: 20,
          },
          min: 0,
          max: 100,
        },
      },
    },
  });

  ctx._chart = chart;
  return chart;
}

// ─── Line Chart ──────────────────────────────────────────
function createLineChart(canvasId, labels, datasets) {
  const ctx = document.getElementById(canvasId);
  if (!ctx || typeof Chart === 'undefined') return null;

  if (ctx._chart) ctx._chart.destroy();

  const defaultDataset = {
    borderColor: CHART_COLORS.gold,
    backgroundColor: CHART_COLORS.goldFill,
    borderWidth: 2.5,
    tension: 0.4,
    fill: true,
    pointBackgroundColor: CHART_COLORS.gold,
    pointBorderColor: '#fff',
    pointBorderWidth: 1.5,
    pointRadius: 5,
    pointHoverRadius: 7,
  };

  const chart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: datasets.map((ds, i) => ({
        ...defaultDataset,
        borderColor: i === 0 ? CHART_COLORS.gold : CHART_COLORS.multiAlpha[i],
        backgroundColor: i === 0
          ? CHART_COLORS.goldFill
          : CHART_COLORS.multiAlpha[i].replace('0.85', '0.12'),
        ...ds,
      })),
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: { display: datasets.length > 1 },
      },
      scales: {
        x: {
          grid:  { color: 'rgba(255,255,255,0.04)' },
          ticks: { color: '#777', font: { size: 11 } },
        },
        y: {
          grid:  { color: 'rgba(255,255,255,0.04)' },
          ticks: { color: '#777', font: { size: 11 } },
        },
      },
      interaction: { mode: 'index', intersect: false },
    },
  });

  ctx._chart = chart;
  return chart;
}

// ─── Bar Chart ───────────────────────────────────────────
function createBarChart(canvasId, labels, datasets) {
  const ctx = document.getElementById(canvasId);
  if (!ctx || typeof Chart === 'undefined') return null;

  if (ctx._chart) ctx._chart.destroy();

  const chart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: datasets.map((ds, i) => ({
        backgroundColor: CHART_COLORS.multiAlpha[i] || CHART_COLORS.gold,
        borderColor: 'transparent',
        borderRadius: 6,
        borderSkipped: false,
        ...ds,
      })),
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: { display: datasets.length > 1 },
      },
      scales: {
        x: {
          grid:  { display: false },
          ticks: { color: '#777', font: { size: 11 } },
        },
        y: {
          grid:  { color: 'rgba(255,255,255,0.04)' },
          ticks: { color: '#777', font: { size: 11 } },
          beginAtZero: true,
        },
      },
    },
  });

  ctx._chart = chart;
  return chart;
}

// ─── Horizontal Bar Chart ────────────────────────────────
function createHorizontalBarChart(canvasId, labels, datasets) {
  const ctx = document.getElementById(canvasId);
  if (!ctx || typeof Chart === 'undefined') return null;

  if (ctx._chart) ctx._chart.destroy();

  const chart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: datasets.map((ds, i) => ({
        backgroundColor: CHART_COLORS.multiAlpha[i] || CHART_COLORS.gold,
        borderColor: 'transparent',
        borderRadius: 4,
        ...ds,
      })),
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: { display: false },
      },
      scales: {
        x: {
          grid:  { color: 'rgba(255,255,255,0.04)' },
          ticks: { color: '#777', font: { size: 11 } },
          beginAtZero: true,
        },
        y: {
          grid:  { display: false },
          ticks: { color: '#c9a84c', font: { size: 11, weight: '600' } },
        },
      },
    },
  });

  ctx._chart = chart;
  return chart;
}

// ─── Doughnut Chart ──────────────────────────────────────
function createDoughnutChart(canvasId, labels, data, centerLabel = '') {
  const ctx = document.getElementById(canvasId);
  if (!ctx || typeof Chart === 'undefined') return null;

  if (ctx._chart) ctx._chart.destroy();

  const chart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{
        data,
        backgroundColor: CHART_COLORS.multiAlpha,
        borderColor: 'rgba(10,10,10,0.8)',
        borderWidth: 3,
        hoverBorderWidth: 2,
        hoverBorderColor: '#fff',
        hoverOffset: 6,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      cutout: '68%',
      plugins: {
        legend: {
          display: true,
          position: 'bottom',
          labels: { padding: 12, font: { size: 11 } },
        },
      },
    },
    plugins: centerLabel ? [{
      id: 'centerLabel',
      beforeDraw(chart) {
        const { ctx: c, chartArea: { width, height, left, top } } = chart;
        c.save();
        c.font = `bold 14px 'Montserrat', sans-serif`;
        c.fillStyle = '#c9a84c';
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.fillText(centerLabel, left + width / 2, top + height / 2);
        c.restore();
      },
    }] : [],
  });

  ctx._chart = chart;
  return chart;
}

// ─── Macros Pie / Bar Chart ──────────────────────────────
function createMacrosChart(canvasId, protein, carbs, fats) {
  const ctx = document.getElementById(canvasId);
  if (!ctx || typeof Chart === 'undefined') return null;

  if (ctx._chart) ctx._chart.destroy();

  const chart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Proteínas', 'Carbohidratos', 'Grasas'],
      datasets: [{
        label: 'Gramos',
        data: [protein, carbs, fats],
        backgroundColor: [
          'rgba(68, 255, 136, 0.75)',
          'rgba(201, 168, 76, 0.75)',
          'rgba(255, 68, 68, 0.75)',
        ],
        borderColor: [
          'rgba(68, 255, 136, 1)',
          'rgba(201, 168, 76, 1)',
          'rgba(255, 68, 68, 1)',
        ],
        borderWidth: 1.5,
        borderRadius: 8,
        borderSkipped: false,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => ` ${ctx.parsed.y}g`,
          },
        },
      },
      scales: {
        x: { grid: { display: false }, ticks: { color: '#c9a84c', font: { size: 12, weight: '600' } } },
        y: { grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { color: '#777', font: { size: 11 } }, beginAtZero: true },
      },
    },
  });

  ctx._chart = chart;
  return chart;
}

// ─── Initialize defaults on load ────────────────────────
if (typeof Chart !== 'undefined') {
  initChartDefaults();
} else {
  document.addEventListener('DOMContentLoaded', () => {
    if (typeof Chart !== 'undefined') initChartDefaults();
  });
}

// ─── Export globally ─────────────────────────────────────
window.createRadarChart          = createRadarChart;
window.createLineChart           = createLineChart;
window.createBarChart            = createBarChart;
window.createHorizontalBarChart  = createHorizontalBarChart;
window.createDoughnutChart       = createDoughnutChart;
window.createMacrosChart         = createMacrosChart;
window.CHART_COLORS              = CHART_COLORS;
