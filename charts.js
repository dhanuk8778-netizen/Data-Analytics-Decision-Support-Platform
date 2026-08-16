let channelChart = null;
let trendChart = null;

const CHANNEL_COLORS = [
    "#7c3aed", // purple  - Dine-in
    "#f97316", // orange  - Zomato
    "#ec4899", // pink    - Swiggy
    "#3b82f6", // blue    - Direct Online
    "#10b981", // teal
    "#eab308", // yellow
];

function renderChannelChart(data) {
    const ctx = document.getElementById("chart-channel").getContext("2d");

    if (channelChart) channelChart.destroy();

    const labels = data.map((d) => `${d.channel}: ₹${formatCompact(d.revenue)}`);
    const values = data.map((d) => d.revenue);

    channelChart = new Chart(ctx, {
        type: "pie",
        data: {
            labels,
            datasets: [
                {
                    data: values,
                    backgroundColor: CHANNEL_COLORS.slice(0, data.length),
                    borderWidth: 2,
                    borderColor: "#fff",
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            layout: {
                padding: { top: 0, bottom: 0 },
            },
            plugins: {
                legend: {
                    position: "right",
                    labels: {
                        padding: 10,
                        font: { size: 11, family: "Inter" },
                        usePointStyle: true,
                        pointStyleWidth: 8,
                        boxWidth: 8,
                    },
                },
                tooltip: {
                    callbacks: {
                        label: (ctx) => ` ₹${ctx.parsed.toLocaleString("en-IN")}`,
                    },
                },
            },
        },
    });
}

function renderTrendChart(data) {
    const ctx = document.getElementById("chart-trend").getContext("2d");

    if (trendChart) trendChart.destroy();

    trendChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: data.map((d) => d.month),
            datasets: [
                {
                    data: data.map((d) => d.revenue),
                    borderColor: "#7c3aed",
                    backgroundColor: "rgba(124,58,237,0.08)",
                    borderWidth: 2.5,
                    pointBackgroundColor: "#7c3aed",
                    pointRadius: 4,
                    tension: 0.3,
                    fill: true,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: (v) => v >= 1000 ? (v / 1000) + "K" : v,
                        font: { size: 12, family: "Inter" },
                    },
                    grid: { color: "#f3f4f6" },
                },
                x: {
                    ticks: { font: { size: 12, family: "Inter" } },
                    grid: { display: false },
                },
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (ctx) => `₹${ctx.parsed.y.toLocaleString("en-IN")}`,
                    },
                },
            },
        },
    });
}

function formatCompact(v) {
    if (v >= 100000) return (v / 100000).toFixed(1) + "L";
    if (v >= 1000) return (v / 1000).toFixed(1) + "K";
    return v.toFixed(0);
}
