document.addEventListener("DOMContentLoaded", () => {
    const fileInput = document.getElementById("file-input");
    const fileNameEl = document.getElementById("file-name");
    const uploadBtn = document.getElementById("upload-btn");
    const uploadError = document.getElementById("upload-error");
    const uploadLoader = document.getElementById("upload-loader");
    const uploadSection = document.getElementById("upload-section");
    const dashboardSection = document.getElementById("dashboard-section");

    let selectedFile = null;

    // File selection
    fileInput.addEventListener("change", (e) => {
        selectedFile = e.target.files[0] || null;
        if (selectedFile) {
            fileNameEl.textContent = selectedFile.name;
            uploadBtn.disabled = false;
            uploadError.textContent = "";
        } else {
            fileNameEl.textContent = "";
            uploadBtn.disabled = true;
        }
    });

    // Upload & generate
    uploadBtn.addEventListener("click", async () => {
        if (!selectedFile) return;

        uploadError.textContent = "";
        uploadBtn.disabled = true;
        uploadLoader.style.display = "flex";

        try {
            const data = await uploadFile(selectedFile);
            renderDashboard(data);
            uploadSection.style.display = "none";
            dashboardSection.style.display = "flex";
        } catch (err) {
            uploadError.textContent = err.message;
            uploadBtn.disabled = false;
        } finally {
            uploadLoader.style.display = "none";
        }
    });

    // Tab switching
    document.querySelectorAll(".tabs__btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            // If no dashboard loaded yet, only allow staying on upload
            if (dashboardSection.style.display === "none") {
                return;
            }

            document.querySelectorAll(".tabs__btn").forEach((b) => b.classList.remove("tabs__btn--active"));
            btn.classList.add("tabs__btn--active");

            document.querySelectorAll(".tab-content").forEach((t) => t.classList.remove("tab-content--active"));
            const target = document.getElementById("tab-" + btn.dataset.tab);
            if (target) target.classList.add("tab-content--active");
        });
    });
});

function renderDashboard(data) {
    const k = data.kpi;

    // Row 1
    setText("kpi-total-revenue", "₹" + formatCompact(k.total_revenue));
    setText("kpi-revenue-growth", formatGrowth(k.revenue_growth));
    setGrowthClass("kpi-revenue-growth", k.revenue_growth);

    setText("kpi-net-revenue", "₹" + formatCompact(k.net_revenue));

    setText("kpi-total-orders", k.total_orders.toLocaleString("en-IN"));
    setText("kpi-orders-growth", formatGrowth(k.orders_growth));
    setGrowthClass("kpi-orders-growth", k.orders_growth);

    setText("kpi-aov", "₹" + Math.round(k.avg_order_value).toLocaleString("en-IN"));
    setText("kpi-aov-growth", formatGrowth(k.aov_growth));
    setGrowthClass("kpi-aov-growth", k.aov_growth);

    // Row 2
    setText("kpi-gpm", k.gross_profit_margin + "%");
    setText("kpi-food-cost", k.food_cost_percent + "%");
    setText("kpi-revpash", "₹" + Math.round(k.revpash).toLocaleString("en-IN"));
    setText("kpi-break-even", k.break_even_orders.toLocaleString("en-IN") + " orders");
    setText("kpi-break-even-rev", "₹" + formatCompact(k.break_even_revenue) + " revenue");

    // Row 3
    setText("kpi-commission", "₹" + formatCompact(k.platform_commission));
    setText("kpi-daily-avg", "₹" + formatCompact(k.daily_avg_revenue));
    setText("kpi-best-cat", k.best_category);
    setText("kpi-best-cat-rev", "₹" + formatCompact(k.best_category_revenue) + " revenue");
    setText("kpi-dine-split", k.dine_in_percent + "% / " + k.online_percent + "%");
    setText("kpi-repeat", k.repeat_customer_rate + "%");

    // Charts
    renderChannelChart(data.revenue_by_channel);
    renderTrendChart(data.sales_trend);
}

function setText(id, text) {
    const el = document.getElementById(id);
    if (el) el.textContent = text;
}

function formatGrowth(v) {
    const sign = v >= 0 ? "↗ +" : "↘ ";
    return sign + v + "%";
}

function setGrowthClass(id, v) {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.remove("positive", "negative");
    el.classList.add(v >= 0 ? "positive" : "negative");
}
