const API_BASE = "http://127.0.0.1:5001"; // Change this if your Spring Boot API uses another port.
const demoStudents = [
  { name: "Aditya Chaudhary", id: "22515500002", program: "B.Tech AIML", attendance: 92, average: 78.4, status: "On track" },
  { name: "Aarav Sharma", id: "22515500018", program: "B.Tech CSE", attendance: 88, average: 81.2, status: "On track" },
  { name: "Ananya Verma", id: "22515500024", program: "B.Tech AIML", attendance: 96, average: 89.5, status: "On track" },
  { name: "Rohan Gupta", id: "22515500031", program: "B.Tech CSE", attendance: 79, average: 64.8, status: "Needs review" },
  { name: "Ishita Singh", id: "22515500042", program: "B.Tech AIML", attendance: 91, average: 76.3, status: "On track" }
];
const subjects = [{ name: "Mathematics", score: 88 }, { name: "Data Structures", score: 82 }, { name: "Database Systems", score: 79 }, { name: "Python Programming", score: 74 }, { name: "Computer Networks", score: 69 }];
let currentRole = "student", currentUser = "Aditya Chaudhary", latestPrediction = null;
const $ = id => document.getElementById(id);
function toast(message) { const el = $("toast"); el.textContent = message; el.classList.add("show"); clearTimeout(toast.timer); toast.timer = setTimeout(() => el.classList.remove("show"), 2600) }
function initials(name) { return name.split(" ").map(x => x[0]).slice(0, 2).join("").toUpperCase() }
function setDate() { $("today-date").textContent = new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", year: "numeric" }).format(new Date()) }
function enterApp(role, email) {
  currentRole = role; currentUser = email?.split("@")[0] === "student" ? "Aditya Chaudhary" : (role === "teacher" ? "Faculty Administrator" : "Aditya Chaudhary");
  $("login-screen").classList.add("hidden"); $("app").classList.remove("hidden");
  $("profile-name").textContent = currentUser; $("profile-role").textContent = role === "teacher" ? "Teacher / Administrator" : "Student";
  $("avatar").textContent = initials(currentUser); $("welcome-name").textContent = currentUser.split(" ")[0];
  $("welcome-label").textContent = role === "teacher" ? "FACULTY WORKSPACE" : "STUDENT WORKSPACE";
  $("add-student").style.display =
    (role === "admin" || role === "teacher")
        ? "inline-flex"
        : "none";
  setDate(); renderSubjects(); renderStudents(demoStudents); drawAllCharts(); showPage("overview");
}
$("login-form").addEventListener("submit", async e => {
  e.preventDefault(); const email = $("email").value, password = $("password").value, role = $("role").value;
  // Demo login is available immediately. Replace with a real POST /auth/login flow when backend is ready.
  try {
    const response = await fetch(`${API_BASE}/auth/login`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }) });
    if (response.ok) { toast("Connected to backend"); enterApp(role, email); return }
  } catch (err) { }
  enterApp(role, email); toast("Signed in using demo mode");
});
$("logout").addEventListener("click", () => { $("app").classList.add("hidden"); $("login-screen").classList.remove("hidden"); $("sidebar").classList.remove("open") });
function showPage(page) {
  document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));

  $("page-" + page).classList.add("active");

  document.querySelectorAll(".nav-item[data-page]").forEach(b =>
    b.classList.toggle("active", b.dataset.page === page)
  );

  $("breadcrumb-page").textContent =
    page.charAt(0).toUpperCase() + page.slice(1);

  $("sidebar").classList.remove("open");

  if (page === "analytics") {
    drawLineChart("analytics-chart", [62, 68, 65, 73, 76, 78, 82]);
  }

  if (page === "model-performance") {
    loadModelMetrics();
  }
}
document.querySelectorAll(".nav-item[data-page]").forEach(b => b.addEventListener("click", () => showPage(b.dataset.page)));
document.querySelectorAll("[data-go]").forEach(b => b.addEventListener("click", () => showPage(b.dataset.go)));
$("mobile-menu").addEventListener("click", () => $("sidebar").classList.toggle("open"));
$("close-notice").addEventListener("click", () => document.querySelector(".notice").remove());

async function loadModelMetrics() {
  const status = $("metrics-status");
  status.textContent = "Loading model metrics...";

  try {
    const response = await fetch(`${API_BASE}/metrics`);

    if (!response.ok) {
      throw new Error(`HTTP error: ${response.status}`);
    }

    const data = await response.json();

    const best = data.evaluation_metrics.find(
      model => model.model_name === data.champion_model
    );

    if (!best) {
      throw new Error("Champion model metrics not found");
    }

    $("model-r2").textContent = (best.r2_score * 100).toFixed(2) + "%";
    $("model-mae").textContent = best.mae.toFixed(4);
    $("model-rmse").textContent = best.rmse.toFixed(4);

    $("training-samples").textContent = data.training_samples;
    $("testing-samples").textContent = data.test_samples;
    $("champion-model").textContent = data.champion_model;

    $("model-comparison-table").innerHTML =
      data.evaluation_metrics.map(model => `
        <tr>
          <td>${model.model_name}</td>
          <td>${model.mae.toFixed(4)}</td>
          <td>${model.rmse.toFixed(4)}</td>
          <td>${model.r2_score.toFixed(4)}</td>
        </tr>
      `).join("");

    $("feature-importance-list").innerHTML =
      Object.entries(data.top_features)
        .sort((a, b) => b[1] - a[1])
        .map(([name, value]) => `
          <div class="comparison-item">
            <div class="comparison-label">
              <strong>${name}</strong>
              <span>${(value * 100).toFixed(2)}%</span>
            </div>
            <div class="progress-track">
              <div style="width:${value * 100}%"></div>
            </div>
          </div>
        `).join("");

    status.textContent = "Model metrics loaded successfully.";

  } catch (error) {
    console.error("Metrics loading error:", error);
    status.textContent = "Unable to load model metrics: " + error.message;
  }
}

function renderSubjects() { const html = subjects.map(s => `<div class="subject-row"><span>${s.name}</span><div class="subject-bar"><i style="width:${s.score}%"></i></div><strong>${s.score}%</strong></div>`).join(""); $("subject-list").innerHTML = html; $("analytics-subjects").innerHTML = html; $("attendance-subjects").innerHTML = subjects.map((s, i) => `<div class="subject-row"><span>${s.name}</span><div class="subject-bar"><i style="width:${[94, 90, 88, 91, 97][i]}%"></i></div><strong>${[94, 90, 88, 91, 97][i]}%</strong></div>`).join("") }

function renderStudents(data) {
    $("students-table").innerHTML = data.map(s => `
        <tr>
            <td>
                <div class="student-cell">
                    <span class="student-mini">${initials(s.name)}</span>
                    <div>
                        <strong>${s.name}</strong>
                        <small>${s.name === "Aditya Chaudhary" ? "Student account" : "Student"}</small>
                    </div>
                </div>
            </td>
            <td>${s.id}</td>
            <td>${s.program}</td>
            <td>${s.attendance}%</td>
            <td><strong>${s.average}%</strong></td>
            <td>
                <span class="status-badge ${s.status === "Needs review" ? "review" : ""}">
                    ${s.status}
                </span>
            </td>
            <td>
    ${["teacher", "admin"].includes(String(currentRole).toLowerCase()) ? `
        <button class="btn-secondary" data-action="edit" data-id="${s.id}">Edit</button>
    ` : ""}

    ${String(currentRole).toLowerCase() === "admin" ? `
        <button class="btn-secondary" data-action="delete" data-id="${s.id}">Delete</button>
    ` : ""}
</td>

        </tr>
    `).join("");

    $("student-count").textContent = data.length;
}

function refreshStudents() {
    const q = $("student-search").value.toLowerCase();

    const filtered = demoStudents.filter(s =>
        (s.name + s.id + s.program).toLowerCase().includes(q)
    );

    renderStudents(filtered);
}

// Search students
$("student-search").addEventListener("input", refreshStudents);

// Add student
$("add-student").addEventListener("click", () => {
    const name = prompt("Enter student name:");
    if (!name || !name.trim()) return;

    const id = prompt("Enter student ID:");
    if (!id || !id.trim()) return;

    if (demoStudents.some(s => s.id === id.trim())) {
        alert("This student ID already exists.");
        return;
    }

    const program = prompt("Enter program:", "B.Tech AIML");
    if (!program || !program.trim()) return;

    const attendance = Number(prompt("Enter attendance percentage:", "90"));
    const average = Number(prompt("Enter average marks percentage:", "75"));

    if (
        !Number.isFinite(attendance) || attendance < 0 || attendance > 100 ||
        !Number.isFinite(average) || average < 0 || average > 100
    ) {
        alert("Attendance and average must be between 0 and 100.");
        return;
    }

    demoStudents.push({
        name: name.trim(),
        id: id.trim(),
        program: program.trim(),
        attendance,
        average,
        status: attendance < 75 || average < 65 ? "Needs review" : "On track"
    });

    refreshStudents();
    toast("Student added successfully");
});

// Edit and Delete students
$("students-table").addEventListener("click", e => {
    const button = e.target.closest("button[data-action]");
    if (!button) return;

    const student = demoStudents.find(s => s.id === button.dataset.id);
    if (!student) return;

    if (button.dataset.action === "delete") {
        if (!confirm(`Delete ${student.name}?`)) return;

        const index = demoStudents.indexOf(student);
        demoStudents.splice(index, 1);

        refreshStudents();
        toast("Student deleted successfully");
    }

    if (button.dataset.action === "edit") {
        const name = prompt("Edit student name:", student.name);
        if (!name || !name.trim()) return;

        const program = prompt("Edit program:", student.program);
        if (!program || !program.trim()) return;

        const attendance = Number(prompt("Edit attendance percentage:", student.attendance));
        const average = Number(prompt("Edit average marks percentage:", student.average));

        if (
            !Number.isFinite(attendance) || attendance < 0 || attendance > 100 ||
            !Number.isFinite(average) || average < 0 || average > 100
        ) {
            alert("Attendance and average must be between 0 and 100.");
            return;
        }

        student.name = name.trim();
        student.program = program.trim();
        student.attendance = attendance;
        student.average = average;
        student.status = attendance < 75 || average < 65 ? "Needs review" : "On track";

        refreshStudents();
        toast("Student updated successfully");
    }
});

function canvasSetup(id, height) { const c = $(id); if (!c) return null; const rect = c.getBoundingClientRect(); const w = Math.max(rect.width, 280), h = height || c.clientHeight || 220; const dpr = window.devicePixelRatio || 1; c.width = w * dpr; c.height = h * dpr; c.style.height = h + "px"; const ctx = c.getContext("2d"); ctx.scale(dpr, dpr); return { ctx, w, h } }
function drawLineChart(id, values = [58, 64, 61, 72, 69, 79, 84]) { const o = canvasSetup(id, id === "analytics-chart" ? 280 : 225); if (!o) return; const { ctx, w, h } = o; const pad = { l: 30, r: 12, t: 16, b: 30 }; const cw = w - pad.l - pad.r, ch = h - pad.t - pad.b; ctx.clearRect(0, 0, w, h); ctx.font = "10px DM Sans"; ctx.fillStyle = "#a3a4b2"; ctx.strokeStyle = "#f0f0f5"; ctx.lineWidth = 1;[0, 25, 50, 75, 100].forEach(v => { const y = pad.t + ch - (v / 100) * ch; ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(w - pad.r, y); ctx.stroke(); ctx.fillText(v + "%", 2, y + 3) }); const labels = ["Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar"]; const pts = values.map((v, i) => ({ x: pad.l + (i / (values.length - 1)) * cw, y: pad.t + ch - (v / 100) * ch })); ctx.beginPath(); pts.forEach((p, i) => i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y)); ctx.strokeStyle = "#796ce2"; ctx.lineWidth = 2.5; ctx.stroke(); const grad = ctx.createLinearGradient(0, pad.t, 0, h); grad.addColorStop(0, "rgba(121,108,226,.20)"); grad.addColorStop(1, "rgba(121,108,226,0)"); ctx.lineTo(pts[pts.length - 1].x, pad.t + ch); ctx.lineTo(pts[0].x, pad.t + ch); ctx.closePath(); ctx.fillStyle = grad; ctx.fill(); pts.forEach((p, i) => { ctx.beginPath(); ctx.arc(p.x, p.y, 3.5, 0, Math.PI * 2); ctx.fillStyle = "#fff"; ctx.fill(); ctx.strokeStyle = "#796ce2"; ctx.lineWidth = 2; ctx.stroke(); ctx.fillStyle = "#a3a4b2"; ctx.font = "9px DM Sans"; ctx.textAlign = "center"; ctx.fillText(labels[i], p.x, h - 8) }) }
function drawDonut() { const o = canvasSetup("attendance-chart", 190); if (!o) return; const { ctx } = o; const cx = 95, cy = 95, r = 72; ctx.lineWidth = 13; ctx.lineCap = "round"; ctx.beginPath(); ctx.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * .92); ctx.strokeStyle = "#7568df"; ctx.stroke(); ctx.beginPath(); ctx.arc(cx, cy, r, -Math.PI / 2 + Math.PI * 2 * .92, -Math.PI / 2 + Math.PI * 2); ctx.strokeStyle = "#e9e8f2"; ctx.stroke() }
function drawAllCharts() { drawLineChart("performance-chart"); drawDonut() }
window.addEventListener("resize", () => { if (!$("app").classList.contains("hidden")) drawAllCharts() });
$("performance-range").addEventListener("change", e => { drawLineChart("performance-chart", e.target.value === "Last semester" ? [52, 57, 61, 58, 66, 70, 72] : [58, 64, 61, 72, 69, 79, 84]) });
$("prediction-form").addEventListener("submit", async e => {
  e.preventDefault(); const ids = [
    "g1", "g2", "studytime", "failures", "absences", "age",
    "medu", "fedu", "traveltime", "famrel", "freetime",
    "goout", "dalc", "walc", "health"
  ];
  const keys = ["G1", "G2", "studytime", "failures", "absences", "age", "Medu", "Fedu", "traveltime", "famrel", "freetime", "goout", "Dalc", "Walc", "health"];
  const payload = {};
  const missing = [];

  ids.forEach((id, i) => {
    const element = $(id);

    if (!element) {
      missing.push(id);
    } else {
      payload[keys[i]] = Number(element.value);
    }
  });

  if (missing.length > 0) {
    console.error("Missing HTML inputs:", missing);
    $("prediction-status").textContent = "Missing inputs: " + missing.join(", ");
    return;
  }
  let score = null, source = "Demo estimate";
  $("prediction-status").textContent = "Connecting to prediction service…";
  try { const r = await fetch(`${API_BASE}/prediction`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }); if (r.ok) { const data = await r.json(); console.log("ML API response:", data); score = Number(data.predicted_g3); if (Number.isFinite(score)) source = "Python ML service" } }
  catch (err) { }
  if (score === null) { // visual demo only; not a trained-model result
    score = Math.max(0, Math.min(20, Number(payload.G2) * .65 + Number(payload.G1) * .25 + Math.min(1.2, payload.studytime * .18) - payload.failures * .45 - payload.absences * .025));
  }
  latestPrediction = score; $("prediction-value").innerHTML = `${score.toFixed(1)}<small>/20</small>`; $("prediction-heading").textContent = score >= 15 ? "Promising academic outlook" : score >= 10 ? "Room to build on your progress" : "Review your academic support needs"; $("prediction-description").textContent = `Estimated final G3 score based on the submitted indicators. Source: ${source}.`; $("result-scale-fill").style.width = (score / 20 * 100) + "%"; $("prediction-status").textContent = source === "Demo estimate" ? "Demo estimate only · API not connected" : "Prediction received from Python ML service"; toast(source === "Demo estimate" ? "Demo estimate generated" : "ML prediction received");
});

function downloadText(filename, text) {
  const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);

  const link = document.createElement("a");
  link.href = url;
  link.download = filename;

  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);

  URL.revokeObjectURL(url);
}

function summaryText() {
  const displayedPrediction = $("prediction-value")?.textContent
    ?.replace("/20", "")
    .trim();

  const prediction = displayedPrediction &&
    Number.isFinite(Number(displayedPrediction))
    ? Number(displayedPrediction).toFixed(1) + "/20"
    : latestPrediction !== null
      ? latestPrediction.toFixed(1) + "/20"
      : "Not generated";

  return `SMART STUDENT PERFORMANCE & ANALYTICS SYSTEM
Academic Summary
Generated: ${new Date().toLocaleString()}

Student: ${currentUser}
Overall average: 78.4%
Attendance: 92%
Assignments completed: 18/20
Predicted G3: ${prediction}

Subject performance:
${subjects.map(s => s.name + ": " + s.score + "%").join("\n")}

Note: Any score prediction is an estimate, not a guaranteed outcome.`;
}
