
const tabs = document.querySelectorAll(".mode-tab");
const individualMode = document.getElementById("individualMode");
const csvMode = document.getElementById("csvMode");

let latestCsvResults = [];

// Switch between analysis modes
tabs.forEach(tab => {
    tab.addEventListener("click", () => {
        tabs.forEach(item => item.classList.remove("active"));
        tab.classList.add("active");

        const isCsv = tab.dataset.mode === "csv";

        individualMode.classList.toggle("hidden", isCsv);
        csvMode.classList.toggle("hidden", !isCsv);

        individualMode.classList.toggle("active", !isCsv);
        csvMode.classList.toggle("active", isCsv);
    });
});


// INDIVIDUAL BUSINESS ANALYSIS
const businessForm = document.getElementById("businessForm");

businessForm.addEventListener("submit", async event => {
    event.preventDefault();

    const button = document.getElementById("submitButton");
    const error = document.getElementById("individualError");

    error.textContent = "";
    button.disabled = true;
    button.textContent = "Calculating...";

    const offering = document.querySelector(
        'input[name="product_service"]:checked'
    );

    const geography = document.querySelector(
        'input[name="geography_matched"]:checked'
    );

    const payload = {
        business_name: document.getElementById("business_name").value,
        industry_text: document.getElementById("industry_text").value,
        product_service: offering ? offering.value : "",
        location: document.getElementById("location").value,
        geography_matched: geography
            ? geography.value === "true"
            : false,
        contact: document.getElementById("contact").value
    };

    try {
        const response = await fetch("/api/score", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Unable to calculate score.");
        }

        showIndividualResult(result);

    } catch (err) {
        error.textContent = err.message;
    } finally {
        button.disabled = false;
        button.textContent = "Calculate Business Score →";
    }
});


function showIndividualResult(result) {
    const panel = document.getElementById("individualResult");

    document.getElementById("resultScore").textContent =
        `${result.score}/100`;

    const status = document.getElementById("resultAssessment");
    status.textContent = result.lead_assessment;
    status.style.background =
        result.lead_assessment === "PASS" ? "#173b2d" : "#4b2028";
    status.style.color =
        result.lead_assessment === "PASS" ? "#86efac" : "#fca5a5";

    document.getElementById("resultPriority").textContent =
        result.lead_priority;

    const details = document.getElementById("individualDetails");
    details.replaceChildren();

    const fields = [
        ["Business", result.business_name],
        ["Industry", result.industry],
        ["Offering", result.product_service],
        ["Location", result.location || "Not provided"]
    ];

    fields.forEach(([label, value]) => {
        const row = document.createElement("div");
        row.className = "result-detail";

        const name = document.createElement("span");
        name.textContent = label;

        const content = document.createElement("strong");
        content.textContent = value;

        row.append(name, content);
        details.appendChild(row);
    });

    const reasons = document.getElementById("individualReasons");
    reasons.replaceChildren();

    Object.entries(result.component_reasons).forEach(([key, item]) => {
        const row = document.createElement("div");
        row.className = "reason-row";

        const reason = document.createElement("span");
        reason.textContent = item.reason;

        const points = document.createElement("strong");
        points.textContent = `${item.points} points`;

        row.append(reason, points);
        reasons.appendChild(row);
    });

    panel.classList.remove("hidden");
    panel.scrollIntoView({behavior: "smooth"});
}


// CSV FILE SELECTION
const csvFile = document.getElementById("csvFile");

csvFile.addEventListener("change", () => {
    const file = csvFile.files[0];

    document.getElementById("uploadTitle").textContent =
        file ? file.name : "Choose your CSV file";

    document.getElementById("uploadDescription").textContent =
        file ? "File selected successfully" :
        "Click here to browse files from your computer";
});


// CSV BULK ANALYSIS
const csvForm = document.getElementById("csvForm");

csvForm.addEventListener("submit", async event => {
    event.preventDefault();

    const error = document.getElementById("csvError");
    const button = document.getElementById("csvSubmitButton");
    const file = csvFile.files[0];

    error.textContent = "";

    if (!file) {
        error.textContent = "Please select a CSV file first.";
        return;
    }

    if (!file.name.toLowerCase().endsWith(".csv")) {
        error.textContent = "Please select a CSV file.";
        return;
    }

    if (file.size > 5 * 1024 * 1024) {
        error.textContent = "Maximum file size is 5 MB.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    button.disabled = true;
    button.textContent = "Analysing businesses...";

    try {
        const response = await fetch("/api/score-csv", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "CSV analysis failed.");
        }

        latestCsvResults = result.results;

        displayCsvSummary(result.summary);
        displayCsvTable(result.results);
        displayIndustryStatistics(result.results);

        document.getElementById("csvResults").classList.remove("hidden");
        document.getElementById("csvResults").scrollIntoView({
            behavior: "smooth"
        });

    } catch (err) {
        error.textContent = err.message;
    } finally {
        button.disabled = false;
        button.textContent = "Analyse CSV File →";
    }
});


// DISPLAY CSV SUMMARY
function displayCsvSummary(summary) {
    document.getElementById("totalBusinesses").textContent =
        summary.total_businesses;

    document.getElementById("passedBusinesses").textContent =
        summary.passed;

    document.getElementById("failedBusinesses").textContent =
        summary.failed;

    document.getElementById("averageScore").textContent =
        summary.average_score;
}


// DISPLAY BUSINESS TABLE
function displayCsvTable(results) {
    const tbody = document.getElementById("csvTableBody");
    tbody.replaceChildren();

    results.forEach(item => {
        const row = document.createElement("tr");

        const values = [
            item.business_name,
            item.industry,
            item.product_service,
            `${item.score}/100`,
            item.lead_assessment,
            item.lead_priority
        ];

        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        tbody.appendChild(row);
    });
}


// INDUSTRY-WISE STATISTICS
function displayIndustryStatistics(results) {
    const groups = {};

    results.forEach(item => {
        const industry = item.industry || "Unknown";

        if (!groups[industry]) {
            groups[industry] = {
                count: 0,
                total: 0,
                highest: 0,
                lowest: 100
            };
        }

        const group = groups[industry];

        group.count++;
        group.total += item.score;
        group.highest = Math.max(group.highest, item.score);
        group.lowest = Math.min(group.lowest, item.score);
    });

    const tbody = document.getElementById("industryTableBody");
    tbody.replaceChildren();

    Object.entries(groups).forEach(([industry, group]) => {
        const row = document.createElement("tr");

        const values = [
            industry,
            group.count,
            (group.total / group.count).toFixed(2),
            group.highest,
            group.lowest
        ];

        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        tbody.appendChild(row);
    });
}


// DOWNLOAD ANALYSED RESULTS
document.getElementById("downloadResults").addEventListener("click", () => {
    if (!latestCsvResults.length) {
        return;
    }

    const headers = [
        "business_name",
        "industry",
        "product_service",
        "location",
        "score",
        "lead_assessment",
        "lead_priority",
        "industry_points",
        "product_points",
        "geography_points",
        "contact_points"
    ];

    const rows = latestCsvResults.map(item => {
        const reasons = item.component_reasons;

        return [
            item.business_name,
            item.industry,
            item.product_service,
            item.location,
            item.score,
            item.lead_assessment,
            item.lead_priority,
            reasons.industry.points,
            reasons.product.points,
            reasons.geography.points,
            reasons.contact.points
        ];
    });

    function escapeCsv(value) {
        let text = String(value ?? "");

        // Prevent spreadsheet formula execution in downloaded CSV.
        if (/^[\s]*[=+\-@]/.test(text)) {
            text = "'" + text;
        }

        return '"' + text.replace(/"/g, '""') + '"';
    }

    const csvContent = [
        headers.map(escapeCsv).join(","),
        ...rows.map(row => row.map(escapeCsv).join(","))
    ].join("\r\n");

    const blob = new Blob(["\uFEFF" + csvContent], {
        type: "text/csv;charset=utf-8;"
    });

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "leadlens_scoring_results.csv";
    link.click();

    URL.revokeObjectURL(url);
});
