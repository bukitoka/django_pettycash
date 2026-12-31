(() => {
  const data = JSON.parse(document.getElementById("chart-data").textContent);
  const rupiah = (value) => `Rp ${value.toLocaleString("id-ID")}`;
  const palette = ["#6d4bd8", "#e8527f", "#1f9d8a", "#e5a11a", "#3d7fe0", "#8a8f9c"];
  let charts = [];

  function draw() {
    charts.forEach((chart) => chart.destroy());
    const styles = getComputedStyle(document.documentElement);
    Chart.defaults.color = styles.getPropertyValue("--bs-secondary-color").trim();
    Chart.defaults.borderColor = styles.getPropertyValue("--bs-border-color").trim();

    const money = { callbacks: { label: (c) => `${c.dataset.label || c.label}: ${rupiah(c.raw)}` } };
    const doughnut = (id, { labels, data: values }) =>
      new Chart(document.getElementById(id), {
        type: "doughnut",
        data: { labels, datasets: [{ data: values, backgroundColor: palette, borderWidth: 0 }] },
        options: {
          maintainAspectRatio: false,
          plugins: { tooltip: money, legend: { position: "right" } },
        },
      });

    charts = [
      new Chart(document.getElementById("chart-monthly"), {
        type: "bar",
        data: {
          labels: data.monthly.labels,
          datasets: [
            { label: "Income", data: data.monthly.income, backgroundColor: "#1f9d8a" },
            { label: "Expense", data: data.monthly.expense, backgroundColor: "#e8527f" },
          ],
        },
        options: {
          maintainAspectRatio: false,
          scales: { x: { grid: { display: false } }, y: { ticks: { callback: rupiah } } },
          plugins: { tooltip: money },
        },
      }),
      doughnut("chart-account", data.by_account),
      doughnut("chart-site", data.by_site),
    ];
  }

  document.addEventListener("theme:changed", draw);
  draw();
})();
