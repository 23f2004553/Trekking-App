document.addEventListener('DOMContentLoaded', function () {
  const chartCanvas = document.getElementById('adminStatsChart');
  if (chartCanvas) {
    fetch('/api/stats')
      .then(response => response.json())
      .then(data => {
        const ctx = chartCanvas.getContext('2d');
        new Chart(ctx, {
          type: 'doughnut',
          data: {
            labels: ['Easy Treks', 'Moderate Treks', 'Hard Treks'],
            datasets: [{
              data: [
                data.difficulty_counts.Easy,
                data.difficulty_counts.Moderate,
                data.difficulty_counts.Hard
              ],
              backgroundColor: ['#2e7d32', '#ed6c02', '#d32f2f']
            }]
          },
          options: {
            responsive: true,
            plugins: {
              legend: {
                position: 'bottom'
              }
            }
          }
        });
      })
      .catch(err => console.error(err));
  }
});
