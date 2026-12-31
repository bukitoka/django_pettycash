(() => {
  const data = JSON.parse(document.getElementById("chart-data").textContent);
  const rupiah = (value) => `Rp ${value.toLocaleString("id-ID")}`;
  const draw = (selector, options) =>
    new ApexCharts(document.querySelector(selector), options).render();

  draw("#chart_bar", {
    chart: { type: "bar", height: 350 },
    series: [
      { name: "Income", data: data.monthly.income },
      { name: "Expense", data: data.monthly.expense },
    ],
    xaxis: { categories: data.monthly.labels },
    yaxis: { labels: { formatter: rupiah } },
    title: { text: "Income and Expense in 1 Year" },
    dataLabels: { enabled: false },
    grid: { show: true, xaxis: { lines: { show: false } } },
    colors: ["#008FFB", "#00E396"],
  });

  const donut = (selector, title, { labels, data: series }) =>
    draw(selector, {
      chart: { type: "donut", height: 200 },
      series,
      labels,
      title: { text: title },
      dataLabels: { enabled: false },
      tooltip: { y: { formatter: rupiah } },
      noData: { text: "No expense yet" },
    });

  donut("#chart_pie", "Expense per Account in 1 Year", data.by_account);
  donut("#chart_pie2", "Expense per Site in 1 Year", data.by_site);
})();
