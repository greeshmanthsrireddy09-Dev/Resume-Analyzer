const form = document.getElementById("analyze-form");
const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("results");
const scoreEl = document.getElementById("score");
const matchesEl = document.getElementById("matches");
const jdTextEl = form.querySelector("textarea[name='job_description_text']");
const apiBaseInput = document.getElementById("api-base");

const savedApiBase = localStorage.getItem("resume_api_base") || "";
apiBaseInput.value = savedApiBase;

const buildApiUrl = () => {
  const raw = (apiBaseInput.value || "").trim();
  localStorage.setItem("resume_api_base", raw);
  const base = raw.replace(/\/$/, "");
  return base ? `${base}/analyze` : "/analyze";
};

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  statusEl.textContent = "Running semantic analysis...";
  resultsEl.hidden = true;
  matchesEl.innerHTML = "";

  const formData = new FormData(form);
  const jdText = (jdTextEl.value || "").trim();

  if (jdText.length < 30) {
    statusEl.textContent = "Please paste a fuller job description (at least 30 characters).";
    return;
  }

  try {
    const response = await fetch(buildApiUrl(), {
      method: "POST",
      body: formData,
    });

    const payload = await response.json();

    if (!response.ok) {
      throw new Error(payload.detail || "Analysis failed");
    }

    scoreEl.textContent = `Overall fit score: ${payload.score}%`;

    for (const item of payload.top_matches) {
      const box = document.createElement("article");
      box.className = "match";
      box.innerHTML = `
        <strong>Matched requirement (${item.similarity}%)</strong>
        <p>${item.job_requirement}</p>
        <strong>Best supporting evidence from the resume</strong>
        <p>${item.resume_evidence}</p>
      `;
      matchesEl.appendChild(box);
    }

    resultsEl.hidden = false;
    statusEl.textContent = "Analysis complete.";
  } catch (error) {
    statusEl.textContent = error.message;
  }
});