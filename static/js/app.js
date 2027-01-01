document.addEventListener('DOMContentLoaded', () => {
  // URL detector loading state (keeps original IDs/behavior untouched)
  const urlForm = document.getElementById('urlForm');
  if (urlForm) {
    urlForm.addEventListener('submit', () => {
      const button = document.getElementById('analyzeButton');
      const loading = document.getElementById('loading');
      if (button) button.disabled = true;
      if (loading) loading.classList.add('show');
    });
  }

  // Audio detector dropzone + filename preview + loading state
  const audioForm = document.getElementById('audioForm');
  const audioInput = document.getElementById('id_audio');
  const dropzone = document.getElementById('audioDropzone');
  const filePicked = document.getElementById('filePicked');

  const updateFileLabel = (file) => {
    if (!filePicked) return;
    if (file) {
      const sizeMb = (file.size / (1024 * 1024)).toFixed(2);
      filePicked.textContent = `${file.name} · ${sizeMb} MB`;
      filePicked.style.display = 'inline-flex';
    } else {
      filePicked.style.display = 'none';
    }
  };

  if (audioInput) {
    audioInput.addEventListener('change', () => {
      updateFileLabel(audioInput.files && audioInput.files[0]);
    });
  }

  if (dropzone && audioInput) {
    ['dragenter', 'dragover'].forEach((evt) => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.add('dragover');
      });
    });
    ['dragleave', 'drop'].forEach((evt) => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.remove('dragover');
      });
    });
    dropzone.addEventListener('drop', (e) => {
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) {
        audioInput.files = e.dataTransfer.files;
        updateFileLabel(audioInput.files[0]);
      }
    });
  }

  if (audioForm) {
    audioForm.addEventListener('submit', () => {
      const btn = document.getElementById('audioAnalyzeBtn');
      const loading = document.getElementById('audioLoading');
      if (btn) btn.disabled = true;
      if (loading) loading.classList.add('show');
    });
  }

  // Dashboard charts (exact same window.riskData / window.activityData contract)
  const riskColors = ['#2f8f63', '#2f5fa7', '#c98617', '#b4263d'];
  if (window.riskData && document.getElementById('riskChart')) {
    new Chart(document.getElementById('riskChart'), {
      type: 'doughnut',
      data: {
        labels: window.riskData.labels,
        datasets: [{
          data: window.riskData.values,
          backgroundColor: riskColors,
          borderColor: '#f4f6f9',
          borderWidth: 3,
          hoverOffset: 5
        }]
      },
      options: {
        cutout: '62%',
        plugins: {
          legend: {
            position: 'bottom',
            labels: { color: '#2f4358', padding: 14, font: { family: 'Manrope', size: 12, weight: '600' } }
          }
        },
        maintainAspectRatio: false
      }
    });
  }

  if (window.activityData && document.getElementById('activityChart')) {
    const ctx = document.getElementById('activityChart').getContext('2d');
    const grad = ctx.createLinearGradient(0, 0, 0, 220);
    grad.addColorStop(0, 'rgba(29, 111, 138, 0.24)');
    grad.addColorStop(1, 'rgba(29, 111, 138, 0.02)');
    new Chart(ctx, {
      type: 'line',
      data: {
        labels: window.activityData.labels,
        datasets: [{
          data: window.activityData.values,
          borderColor: '#1d6f8a',
          borderWidth: 2.5,
          pointBackgroundColor: '#f4f6f9',
          pointBorderColor: '#1d6f8a',
          pointBorderWidth: 2,
          pointRadius: 4,
          backgroundColor: grad,
          fill: true,
          tension: 0.34
        }]
      },
      options: {
        plugins: { legend: { display: false } },
        scales: {
          x: { ticks: { color: '#4c6278' }, grid: { color: 'rgba(28,43,58,0.08)' } },
          y: { ticks: { color: '#4c6278', precision: 0 }, grid: { color: 'rgba(28,43,58,0.10)' }, beginAtZero: true }
        },
        maintainAspectRatio: false
      }
    });
  }
});
