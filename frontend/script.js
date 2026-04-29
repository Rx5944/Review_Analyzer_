const analyzeForm = document.getElementById("analyzeForm");
const reviewsInput = document.getElementById("reviewsInput");
const analyzeButton = document.getElementById("analyzeButton");
const loadingSpinner = document.getElementById("loadingSpinner");
const errorMessage = document.getElementById("errorMessage");
const summaryText = document.getElementById("summaryText");
const totalCount = document.getElementById("totalCount");
const positiveCount = document.getElementById("positiveCount");
const neutralCount = document.getElementById("neutralCount");
const negativeCount = document.getElementById("negativeCount");
const scoreValue = document.getElementById("scoreValue");
const reviewsTable = document.getElementById("reviewsTable");
const pieCanvas = document.getElementById("pieChart");
const barCanvas = document.getElementById("barChart");

let pieChart = null;
let barChart = null;

function setLoading(isLoading) {
  analyzeButton.disabled = isLoading;
  loadingSpinner.classList.toggle("hidden", !isLoading);
}

function showError(message) {
  errorMessage.textContent = message;
  errorMessage.classList.remove("hidden");
}

function hideError() {
  errorMessage.classList.add("hidden");
  errorMessage.textContent = "";
}

function buildReviewList(text) {
  return text
    .split(/\n{2,}|\r\n{2,}|\r{2,}/)
    .map((block) => block.trim())
    .filter((block) => block.length > 0);
}

function formatTimestamp(timestamp) {
  const date = new Date(timestamp);
  return date.toLocaleString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function initCharts() {
  pieChart = new Chart(pieCanvas, {
    type: "pie",
    data: {
      labels: ["Positive", "Neutral", "Negative"],
      datasets: [
        {
          label: "Sentiment",
          data: [0, 0, 0],
          backgroundColor: ["#2dd4bf", "#94a3b8", "#fb7185"],
          borderColor: "rgba(255,255,255,0.08)",
          borderWidth: 1,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: {
        legend: {
          labels: { color: "#cbd5e1" },
        },
      },
    },
  });

  barChart = new Chart(barCanvas, {
    type: "bar",
    data: {
      labels: [],
      datasets: [
        {
          label: "Reviews",
          data: [],
          backgroundColor: "rgba(34, 211, 238, 0.85)",
          borderRadius: 6,
        },
      ],
    },
    options: {
      responsive: true,
      scales: {
        x: {
          ticks: { color: "#cbd5e1" },
          grid: { color: "rgba(148,163,184,0.15)" },
        },
        y: {
          beginAtZero: true,
          ticks: { color: "#cbd5e1", precision: 0 },
          grid: { color: "rgba(148,163,184,0.15)" },
        },
      },
      plugins: {
        legend: { display: false },
      },
    },
  });
}

function updateCharts(counts, reviews) {
  pieChart.data.datasets[0].data = [counts.positive, counts.neutral, counts.negative];
  pieChart.update();

  const grouped = reviews.reduce((acc, review) => {
    const day = new Date(review.timestamp).toLocaleDateString();
    acc[day] = (acc[day] || 0) + 1;
    return acc;
  }, {});

  const dates = Object.keys(grouped).sort((a, b) => new Date(a) - new Date(b));
  barChart.data.labels = dates;
  barChart.data.datasets[0].data = dates.map((date) => grouped[date]);
  barChart.update();
}

function updateTable(reviews) {
  reviewsTable.innerHTML = "";

  if (!reviews.length) {
    reviewsTable.innerHTML = `
      <tr><td colspan="4" class="px-4 py-6 text-slate-500">No reviews recorded yet.</td></tr>
    `;
    return;
  }

  reviews.forEach((review) => {
    const row = document.createElement("tr");
    row.className = "border-t border-slate-800";

    row.innerHTML = `
      <td class="px-4 py-4 align-top text-slate-200"><div class="max-w-xl whitespace-pre-wrap">${review.text}</div></td>
      <td class="px-4 py-4 align-top font-semibold ${
        review.sentiment === "positive"
          ? "text-emerald-400"
          : review.sentiment === "negative"
          ? "text-rose-400"
          : "text-slate-300"
      }">${review.sentiment}</td>
      <td class="px-4 py-4 align-top text-slate-400"><div class="max-w-sm whitespace-pre-wrap">${review.reason}</div></td>
      <td class="px-4 py-4 align-top text-slate-500">${formatTimestamp(review.timestamp)}</td>
    `;

    reviewsTable.appendChild(row);
  });
}

function updateDashboard(data) {
  totalCount.textContent = data.total_reviews;
  positiveCount.textContent = data.counts.positive;
  neutralCount.textContent = data.counts.neutral;
  negativeCount.textContent = data.counts.negative;
  scoreValue.textContent = `${data.overall_score}%`;
  summaryText.textContent = data.summary || "Submit reviews to see a short AI summary.";

  updateCharts(data.counts, data.reviews);
  updateTable(data.reviews);
}

async function fetchExistingReviews() {
  try {
    const response = await fetch("/reviews");
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || "Unable to load existing reviews.");
    }
    const data = await response.json();
    updateDashboard({ ...data, summary: summaryText.textContent });
  } catch (err) {
    showError(err.message);
  }
}

analyzeForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  hideError();

  const rawText = reviewsInput.value.trim();
  const reviews = buildReviewList(rawText);
  if (!reviews.length) {
    showError("Please paste at least one review before analyzing.");
    return;
  }

  setLoading(true);
  try {
    const response = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ reviews }),
    });

    if (!response.ok) {
      const errorBody = await response.json();
      throw new Error(errorBody.error || "Analysis request failed.");
    }

    const result = await response.json();
    updateDashboard(result);
    reviewsInput.value = "";
  } catch (err) {
    showError(err.message);
  } finally {
    setLoading(false);
  }
});

window.addEventListener("load", () => {
  initCharts();
  fetchExistingReviews();
});
