const passwordInput = document.getElementById("password");
const progressBar = document.getElementById("progress-bar");
const livePreview = document.getElementById("live-preview");
const resultDetails = document.getElementById("result-details");
const toggleBtn = document.getElementById("togglePass");

let debounceTimer;

function highlightCaesar(password, ranges) {
    if (!password) return "<em>empty</em>";
    if (!ranges.length) return password;

    let result = "";
    let last = 0;
    ranges.forEach(([start, end]) => {
        result += password.slice(last, start);
        result += `<span class="text-danger fw-bold">${password.slice(start, end)}</span>`;
        last = end;
    });
    result += password.slice(last);
    return result || password;
}

async function analyze() {
    const password = passwordInput.value;

    if (!password) {
        progressBar.style.width = "0%";
        progressBar.textContent = "0";
        progressBar.className = "progress-bar bg-secondary";
        livePreview.innerHTML = "";
        resultDetails.innerHTML = '<div class="col text-muted text-center">Enter a password to begin</div>';
        return;
    }

    const response = await fetch("/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password }),
    });

    const data = await response.json();

    // Progress bar
    progressBar.style.width = `${data.score}%`;
    progressBar.textContent = `${data.score} – ${data.label}`;
    progressBar.className = `progress-bar fw-bold bg-${
        data.score >= 80 ? "success" : data.score >= 50 ? "warning" : "danger"
    }`;

    // Highlight sequences
    const highlighted = highlightCaesar(password, data.highlighted);
    livePreview.innerHTML = `<p class="mb-0">Live: ${highlighted}</p>`;

    // Details pane
    resultDetails.innerHTML = `
        <div class="col-12">
            <strong>Length:</strong> ${data.length} (×6 = ${data.length * 6})<br>
            <strong>Character classes:</strong> ${data.char_variety}/4 (+${data.char_variety * 12})<br>
            <strong>Entropy:</strong> ${data.entropy} bits (+${Math.round(data.entropy * 5)})<br><br>
            <strong class="text-danger">Caesar sequence penalty:</strong> -${data.caesar_penalty * 2}<br>
            <strong class="text-warning">Common digram penalty:</strong> -${data.digram_penalty}<br><br>
            <strong>Final Score:</strong> <span class="text-${data.strength_class}">${data.score}</span> → ${data.label}
        </div>
    `;
}

passwordInput.addEventListener("input", () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(analyze, 250);
});

toggleBtn.addEventListener("click", () => {
    const type = passwordInput.type === "password" ? "text" : "password";
    passwordInput.type = type;
    toggleBtn.querySelector(".toggle-icon").textContent = type === "password" ? "👁️" : "🙈";
});

analyze();

