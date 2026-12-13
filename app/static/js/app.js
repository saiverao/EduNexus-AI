"use strict";
const $ = (s, root = document) => root.querySelector(s);
const $$ = (s, root = document) => [...root.querySelectorAll(s)];
const esc = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const csrf = () => $('meta[name="csrf-token"]').content;
const moduleName = document.body.dataset.module ? new URLSearchParams(location.search).get('page') || 'dashboard' : '';
let catalog = [],
  profile = {},
  interview = null;
function toast(message) {
  const el = $("#toast");
  el.textContent = message;
  el.classList.add("visible");
  setTimeout(() => el.classList.remove("visible"), 4500);
}
function values(form) {
  return Object.fromEntries(new FormData(form));
}
function field(label, name, value = "", type = "text", extra = "") {
  return `<label>${esc(label)}<input name="${name}" type="${type}" value="${esc(value)}" ${extra}></label>`;
}
function area(label, name, value = "", extra = "") {
  return `<label>${esc(label)}<textarea name="${name}" ${extra}>${esc(value)}</textarea></label>`;
}
function select(label, name, options, selected = "") {
  return `<label>${esc(label)}<select name="${name}">${options
    .map((o) => {
      const v = Array.isArray(o) ? o[0] : o;
      const t = Array.isArray(o) ? o[1] : o;
      return `<option value="${esc(v)}" ${String(v) === String(selected) ? "selected" : ""}>${esc(t)}</option>`;
    })
    .join("")}</select></label>`;
}
function careerSelect() {
  return select(
    "Target career",
    "career",
    catalog.map((c) => c.title),
    profile.preferred_career,
  );
}
function button(label = "Save changes") {
  return `<button class="button" type="submit">${label} <span>↗</span></button><p class="form-error" role="alert"></p>`;
}
function reportLink(module, id) {
  return `<a class="report-link" href="#api/reports/${module}/${id}">Download PDF ↓</a>`;
}
function chips(items) {
  return `<div class="chips">${items.map((x) => `<span>${esc(x)}</span>`).join("")}</div>`;
}
function empty(text = "Your results will appear here.") {
  return `<div class="empty-state">${text}</div>`;
}
function panel(title, body) {
  return `<section class="panel"><h2>${title}</h2>${body}</section>`;
}
function bindForm(selector, handler) {
  const form = $(selector);
  if (!form) return;
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const submit = $('button[type="submit"]', form);
    const error = $(".form-error", form);
    if (error) error.textContent = "";
    if (submit) submit.disabled = true;
    try {
      await handler(values(form), form);
    } catch (e) {
      if (error) error.textContent = e.message;
      toast(e.message);
    } finally {
      if (submit) submit.disabled = false;
    }
  });
}
function chart(id, labels, data, type = "bar") {
  if (!window.Chart) return;
  new Chart($("#" + id), {
    type,
    data: {
      labels,
      datasets: [
        {
          label: "Marks",
          data,
          backgroundColor:
            type === "line"
              ? "#5555df15"
              : ["#6563e8", "#8f8df1", "#36b8c9", "#a6d9dc"],
          borderColor: "#6563e8",
          borderWidth: type === "line" ? 2 : 0,
          borderRadius: 5,
          fill: true,
          tension: 0.35,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: {
          min: 0,
          max: 100,
          grid: { color: "#e9edf433" },
          ticks: { font: { size: 10 } },
        },
        x: { grid: { display: false }, ticks: { font: { size: 10 } } },
      },
    },
  });
}
function historyDelete(module, id) {
  return `<button class="plain delete-history" data-kind="${module}" data-id="${id}">Delete saved result</button>`;
}
async function loadDashboard() {
  const data = await api("/api/dashboard");
  const role = document.body.dataset.role;
  const name = esc(profile.name?.split(" ")[0] || "there");
  $("#page-subtitle").textContent =
    "Every small step is part of a bigger story. Here is where you stand.";
  const stats = [
    ["Academic average", data.average + "%", "Across recorded subjects", "↗"],
    [
      "Learning progress",
      data.completed_tasks + "/" + data.total_tasks,
      "Tasks completed",
      "◇",
    ],
    [
      "Students",
      data.students,
      role === "student"
        ? "Your academic profile"
        : "Within your assigned scope",
      "▤",
    ],
    ["Support signals", data.support, "Students with marks below 50", "◎"],
  ];
  $("#module-content").innerHTML =
    `<section class="dashboard-banner"><div><span class="eyebrow">YOUR JOURNEY, YOUR PACE</span><h2>${role === "student" ? `Good to have you here, ${name}.` : "A clearer view of student progress."}</h2><p>${role === "student" ? "You don’t need to have it all figured out. Start with one skill, one insight, one next step." : "Review academic records, share feedback and help every student find their next step."}</p></div><a class="button" href="workspace.html?page=${role === "student" ? "careers" : "students"}">${role === "student" ? "Explore your career matches" : "Open student workspace"} ↗</a></section><div class="stats">${stats.map((s) => `<div class="stat"><small>${s[0]}</small><i>${s[3]}</i><strong>${s[1]}</strong><span>${s[2]}</span></div>`).join("")}</div><div class="grid-two"><section class="panel"><div class="panel-title"><h2>Academic snapshot</h2><a href="workspace.html?page=students">View records ↗</a></div>${data.records.length ? '<div class="chart-wrap"><canvas id="academic-chart" aria-label="Subject marks chart" role="img"></canvas></div>' : empty("Add academic records to see your progress.")}</section><section class="panel"><div class="panel-title"><h2>Your next move</h2><span class="badge">EXPLORE</span></div><div class="quick-grid">${[
      ["resume", "▧", "Strengthen your resume"],
      ["careers", "◎", "Discover career matches"],
      ["learning", "◇", "Build your roadmap"],
      ["interviews", "✦", "Practice an interview"],
    ]
      .map(
        (x) =>
          `<a class="quick-link" href="workspace.html?page=${x[0]}"><span class="mini-icon">${x[1]}</span>${x[2]}<b>↗</b></a>`,
      )
      .join(
        "",
      )}</div><div class="note">The best plan starts with you. Keep your <a href="workspace.html?page=profile">profile</a> up to date for more relevant guidance.</div></section></div><div class="grid-equal"><section class="panel"><div class="panel-title"><h2>Recent activity</h2><span class="badge">YOUR JOURNEY</span></div>${data.activities.length ? data.activities.map((a) => `<div class="activity"><span></span><div>${esc(a.action)}<small>${new Date(a.date + "Z").toLocaleDateString()}</small></div></div>`).join("") : empty("Your first step is waiting. Explore a tool to get started.")}</section><section class="panel"><h2>A moment for your future</h2><p>Focus on the actions you can take today.</p>${data.notifications.map((n) => `<div class="note">${esc(n.message)}</div>`).join("")}<div class="result-card"><span class="badge success">A GOOD PLACE TO START</span><h3>Build something you can show.</h3><p>Choose a small project connected to your interests. Document the problem, your approach and what you learned.</p><a class="text-link" href="workspace.html?page=learning">Create a learning plan ↗</a></div></section></div>`;
  if (data.records.length)
    chart(
      "academic-chart",
      data.records.map((r) => r.subject),
      data.records.map((r) => r.marks),
      moduleName === "analytics" ? "line" : "bar",
    );
}
async function loadProfile() {
  const student = !!profile.student_code;
  $("#module-content").innerHTML =
    panel(
      "A profile that grows with you",
      `<p>Your interests and skills help you explore relevant paths.</p><form method="post" id="profile-form"><div class="form-grid">${field("Full name", "name", profile.name, "text", 'required maxlength="100"')}${student ? field("Course", "course", profile.course) + field("Semester", "semester", profile.semester, "number", 'min="1" max="12"') + field("Skills, separated by commas", "skills", profile.skills) + field("Interests", "interests", profile.interests) + field("Academic background", "background", profile.background) + field("Preferred industry", "industry", profile.industry) + field("Career goals", "goals", profile.goals) + area("Completed projects", "projects", profile.projects) : `<p>${esc(profile.email)} · ${esc(profile.role)}</p>`}</div>${student ? button() : ""}</form>`,
    ) +
    panel(
      "Your data, your choice",
      `<p>Deleting your account permanently removes its profile, academic records and private module history.</p><form method="post" id="delete-account">${field("Confirm your password", "password", "", "password", "required")}${button("Delete my account")}</form>`,
    );
  bindForm("#profile-form", async (data) => {
    await api("/api/students/" + profile.id, "PUT", data);
    toast("Profile saved.");
  });
  bindForm("#delete-account", async (data) => {
    if (!confirm("Permanently delete your account and all private data?"))
      return;
    const r = await api("/api/profile", "DELETE", data);
    location.href = r.redirect;
  });
}
async function loadAdmissions() {
  const courses = await api("/api/courses");
  $("#page-subtitle").textContent =
    "Explore possibilities, understand requirements and plan your next step.";
  $("#module-content").innerHTML =
    `<div class="note">Demonstration catalog: all colleges, course thresholds and procedures below are sample records. Verify actual admissions with the official institution.</div><div class="grid-two"><section class="panel"><div class="panel-title"><h2>Your admission assistant</h2><span class="badge">GUIDANCE</span></div><div id="chat-log"></div><form method="post" id="admission-form"><div class="form-grid">${field("Qualification marks (%)", "marks", 75, "number", 'min="0" max="100" required')}${field("Your interests", "interests", "technology")}</div>${area("What would you like to know?", "question", "Which courses fit my interests and what documents do I need?", 'required maxlength="2000"')}<p>Local knowledge matching</p>${button("Ask assistant")}</form><details><summary>Frequently asked questions</summary><p>How do I apply? Follow the official prospectus and institutional application process.</p><p>Are scholarships guaranteed? No. Check the official provider’s criteria and deadlines.</p><p>Is meeting the sample threshold an admission offer? No. Real admission may include prerequisites, entrance tests and other selection criteria.</p></details></section><section class="panel"><h2>Explore sample courses</h2><div class="toolbar"><input id="course-search" aria-label="Search courses" placeholder="Search courses or colleges"><select id="course-filter" aria-label="Filter courses"><option value="">All fields</option><option>technology</option><option>data</option><option>design</option><option>mechanical</option></select></div><div id="course-list"></div></section></div>`;
  const renderCourses = () => {
    $("#course-list").innerHTML =
      courses.courses
        .filter(
          (c) =>
            (c.name + " " + c.college + " " + c.description)
              .toLowerCase()
              .includes($("#course-search").value.toLowerCase()) &&
            c.field.includes($("#course-filter").value),
        )
        .map(
          (c) =>
            `<div class="result-card"><span class="badge warning">SAMPLE RECORD</span><h3>${esc(c.name)}</h3><p>${esc(c.college)}</p><p>${esc(c.description)}</p><small>Sample minimum: ${c.minimum_marks}%</small><details><summary>Procedure, documents and scholarships</summary><p>${esc(c.procedure)}</p><p>${esc(c.documents)}</p><p>${esc(c.scholarship)}</p></details></div>`,
        )
        .join("") || empty("No courses match your search.");
  };
  renderCourses();
  $("#course-search").oninput = renderCourses;
  $("#course-filter").onchange = renderCourses;
  const renderChat = (r) =>
    `<div class="chat-bubble user">${esc(r.question)}</div><div class="chat-bubble"><span class="badge">${esc(r.method)}</span><p>${esc(r.answer)}</p>${historyDelete("admissions", r.id)}</div>`;
  const history = await api("/api/history/admissions");
  $("#chat-log").innerHTML = history.history
    .slice(0, 5)
    .reverse()
    .map(renderChat)
    .join("");
  bindForm("#admission-form", async (data, form) => {

    const result = await api("/api/admissions", "POST", data);
    $("#chat-log").insertAdjacentHTML("beforeend", renderChat(result));
    toast("Guidance ready.");
  });
}
async function loadStudents() {
  const result = await api("/api/students");
  let students = result.students;
  $("#module-content").innerHTML = panel(
    "Academic workspace",
    `<p>Student-entered records are self-reported. Teachers can review assigned students and add feedback.</p><div class="toolbar"><input id="student-search" placeholder="Search name, ID or course" aria-label="Search students"><select id="student-sort" aria-label="Sort students"><option value="name">Sort by name</option><option value="course">Sort by course</option><option value="semester">Sort by semester</option></select></div><div id="student-list"></div><div id="records-area"></div>`,
  );
  const render = () => {
    const q = $("#student-search").value.toLowerCase(),
      sort = $("#student-sort").value;
    const rows = students
      .filter((s) =>
        (s.name + s.student_code + s.course).toLowerCase().includes(q),
      )
      .sort((a, b) =>
        String(a[sort]).localeCompare(String(b[sort]), undefined, {
          numeric: true,
        }),
      );
    $("#student-list").innerHTML = rows.length
      ? `<div class="table-wrap"><table><thead><tr><th>STUDENT</th><th>ID</th><th>COURSE</th><th>SEMESTER</th><th></th></tr></thead><tbody>${rows.map((s) => `<tr><td>${esc(s.name)}</td><td>${esc(s.student_code)}</td><td>${esc(s.course)}</td><td>${s.semester}</td><td><button class="button secondary small open-student" data-id="${s.id}">Open records</button></td></tr>`).join("")}</tbody></table></div>`
      : empty("No students in your assigned scope.");
    $$(".open-student").forEach(
      (b) =>
        (b.onclick = () =>
          openRecords(students.find((s) => s.id === Number(b.dataset.id)))),
    );
  };
  render();
  $("#student-search").oninput = render;
  $("#student-sort").onchange = render;
  if (students.length === 1) await openRecords(students[0]);
}
async function openRecords(student) {
  const result = await api(`/api/students/${student.id}/records`);
  const recordForm = (r) =>
    `<div class="form-grid">${field("Subject", "subject", r?.subject || "", "text", 'required maxlength="100"')}${field("Semester", "semester", r?.semester || student.semester, "number", 'min="1" max="12" required')}${["marks", "internal", "attendance", "assignments"].map((k) => field({ marks: "Examination marks (%)", internal: "Internal marks (%)", attendance: "Attendance (%)", assignments: "Assignment completion (%)" }[k], k, r?.[k] ?? 80, "number", 'min="0" max="100" step="0.1" required')).join("")}${area("Teacher feedback / academic notes", "feedback", r?.feedback || "")}</div>${button(r ? "Update record" : "Add academic record")}`;
  $("#records-area").innerHTML =
    `<div class="section-label">${esc(student.name)} / ${esc(student.student_code)}</div><div class="toolbar"><a class="button secondary small" href="#api/students/${student.id}/export">Export CSV ↓</a>${reportLink("academic", student.id)}</div><div class="table-wrap"><table><thead><tr><th>SUBJECT</th><th>SEM</th><th>MARKS</th><th>ATTENDANCE</th><th>ASSIGNMENTS</th><th>FEEDBACK</th><th>ACTIONS</th></tr></thead><tbody>${result.records.map((r) => `<tr><td>${esc(r.subject)}</td><td>${r.semester}</td><td><span class="badge ${r.marks >= 50 ? "success" : "warning"}">${r.marks}%</span></td><td>${r.attendance}%</td><td>${r.assignments}%</td><td>${esc(r.feedback)}</td><td><button class="plain edit-record" data-id="${r.id}">Edit</button><button class="plain delete-record" data-id="${r.id}">Delete</button></td></tr>`).join("")}</tbody></table></div><details id="record-editor"><summary>Add or edit academic record</summary><form method="post" id="record-form">${recordForm()}</form></details><details><summary>Import academic CSV</summary><p class="notice">Headers: subject,semester,marks,internal,attendance,assignments,feedback. Imports are atomic; maximum 500 rows.</p><form method="post" id="import-form">${field("CSV file", "file", "", "file", 'accept=".csv" required')}${button("Import CSV")}</form></details><details><summary>Update student profile${document.body.dataset.role === "admin" ? " and assign teacher" : ""}</summary><form method="post" id="student-edit"><div class="form-grid">${field("Name", "name", student.name)}${field("Course", "course", student.course)}${field("Semester", "semester", student.semester, "number", 'min="1" max="12"')}${document.body.dataset.role === "admin" ? field("Teacher account ID", "teacher_id", student.teacher_id || "", "number", 'min="1"') : ""}</div>${button()}</form></details>`;
  let editing = null;
  bindForm("#record-form", async (data) => {
    await api(
      editing
        ? "/api/records/" + editing
        : `/api/students/${student.id}/records`,
      editing ? "PUT" : "POST",
      data,
    );
    toast("Academic record saved.");
    await openRecords(student);
  });
  $$(".edit-record").forEach(
    (b) =>
      (b.onclick = () => {
        editing = Number(b.dataset.id);
        $("#record-form").innerHTML = recordForm(
          result.records.find((r) => r.id === editing),
        );
        $("#record-editor").open = true;
        $("#record-editor").scrollIntoView({
          behavior: "smooth",
          block: "center",
        });
      }),
  );
  $$(".delete-record").forEach(
    (b) =>
      (b.onclick = async () => {
        if (!confirm("Delete this academic record?")) return;
        try {
          await api("/api/records/" + b.dataset.id, "DELETE");
          await openRecords(student);
        } catch (e) {
          toast(e.message);
        }
      }),
  );
  bindForm("#import-form", async (d, f) => {
    const r = await api(
      `/api/students/${student.id}/import`,
      "POST",
      new FormData(f),
    );
    toast(r.message);
    await openRecords(student);
  });
  bindForm("#student-edit", async (data) => {
    if (data.teacher_id === "") delete data.teacher_id;
    await api("/api/students/" + student.id, "PUT", data);
    toast("Student updated.");
    await loadStudents();
  });
}
function renderPrediction(r) {
  return `<div class="result-card"><span class="badge">${esc(r.method)}</span><h3>Estimated academic performance</h3><div class="score">${r.marks}<small> / 100</small></div>${explain(r)}<p>${esc(r.disclaimer)}</p><ul>${r.recommendations.map((x) => `<li>${esc(x)}</li>`).join("")}</ul><small>Model: ${esc(r.model)} · Synthetic holdout MAE: ${r.evaluation.MAE}</small><div class="chips">${Object.entries(
    r.factors,
  )
    .map(([k, v]) => `<span>${esc(k.replaceAll("_", " "))}: ${v}</span>`)
    .join(
      "",
    )}</div><div class="actions">${reportLink("performance", r.id)}${historyDelete("performance", r.id)}</div></div>`;
}
async function loadPerformance() {
  $("#module-content").innerHTML = `<div class="grid-equal">${panel(
    "Your academic inputs",
    `<p>Use percentages for marks, attendance and assignment completion.</p><form method="post" id="prediction-form"><div class="form-grid">${[
      ["previous_marks", "Previous examination marks", 78],
      ["attendance", "Attendance", 89],
      ["study_hours", "Daily study hours", 3],
      ["assignments", "Assignment completion", 85],
      ["internal", "Internal assessment marks", 80],
      ["prior_performance", "Earlier academic average", 76],
    ]
      .map(([k, label, value]) =>
        field(
          label,
          k,
          value,
          "number",
          `min="0" max="${k === "study_hours" ? 12 : 100}" step="0.1" required`,
        ),
      )
      .join(
        "",
      )}</div>${button("Generate estimate")}</form><div class="note">The model is trained on a reproducible synthetic dataset. Predictions are educational demonstrations and should support conversations with a teacher.</div>`,
  )}<section class="panel"><h2>Your performance outlook</h2><div id="prediction-result">${empty()}</div><div class="chart-wrap"><canvas id="prediction-chart" aria-label="Prediction input comparison" role="img"></canvas></div></section></div>`;
  let predictionChart;
  const show = (r) => {
    $("#prediction-result").innerHTML = renderPrediction(r);
    if (predictionChart) predictionChart.destroy();
    if (window.Chart)
      predictionChart = new Chart($("#prediction-chart"), {
        type: "bar",
        data: {
          labels: [
            "Previous",
            "Attendance",
            "Assignments",
            "Internal",
            "Earlier avg",
            "Estimate",
          ],
          datasets: [
            {
              label: "Percentage",
              data: [
                r.factors.previous_marks,
                r.factors.attendance,
                r.factors.assignments,
                r.factors.internal,
                r.factors.prior_performance,
                r.marks,
              ],
              backgroundColor: [
                "#aaa9ed",
                "#aaa9ed",
                "#aaa9ed",
                "#aaa9ed",
                "#aaa9ed",
                "#36b8c9",
              ],
              borderRadius: 5,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: { y: { min: 0, max: 100 } },
        },
      });
  };
  const history = await api("/api/history/performance");
  if (history.history.length) show(history.history[0]);
  bindForm("#prediction-form", async (data) => {
    show(await api("/api/performance", "POST", data));
    toast("Estimate ready.");
  });
}
function renderResume(r) {
  return `<div class="result-card"><span class="badge">RESUME READINESS</span><h3>Your resume, at a glance</h3><div class="score">${r.score}<small> / 100</small></div><p>${esc(r.method)}</p>${gapPanel(r)}<div class="note">${esc(r.formula)}</div><h3>Identified skills</h3>${chips(r.skills)}<h3>Skills to demonstrate</h3>${chips(r.missing)}<h3>Completeness</h3>${chips(Object.entries(r.sections).map(([k, v]) => (v ? "✓ " : "○ ") + k))}${Object.entries(
    r.excerpts,
  )
    .map(
      ([k, v]) =>
        `<details><summary>${esc(k)} extraction</summary><p>${esc(v.join(" · ") || "No matching lines found.")}</p></details>`,
    )
    .join(
      "",
    )}<ul>${r.suggestions.map((x) => `<li>${esc(x)}</li>`).join("")}</ul><p>${esc(r.privacy)}</p><div class="actions">${reportLink("resume", r.id)}${historyDelete("resume", r.id)}</div></div>`;
}
async function loadResume() {
  $("#module-content").innerHTML =
    `<div class="grid-equal">${panel("Give your experience a stronger voice", `<p>Compare your resume with a target role or a job description.</p><form method="post" id="resume-form">${field("Resume PDF or DOCX (maximum 5 MB)", "file", "", "file", 'accept=".pdf,.docx" required')}${careerSelect()}${area("Job description (optional; overrides the selected role)", "job", "", 'maxlength="10000"')}${button("Analyze my resume")}</form><div class="note">Your file stays private. It is processed in memory and discarded; only your analysis is saved. Resume content is never sent to an external AI service.</div>`)}<section class="panel"><h2>Your analysis</h2><div id="resume-result">${empty("Upload a text-based resume to discover opportunities to improve.")}</div></section></div>`;
  const history = await api("/api/history/resume");
  if (history.history.length)
    $("#resume-result").innerHTML = renderResume(history.history[0]);
  bindForm("#resume-form", async (d, f) => {
    $("#resume-result").innerHTML = renderResume(
      await api("/api/resume", "POST", new FormData(f)),
    );
    toast("Resume analysis ready.");
  });
}
function renderCareers(r) {
  return `<p class="notice">${esc(r.method)}</p>${r.careers.map((c, i) => `<div class="result-card"><span class="badge">MATCH ${String(i + 1).padStart(2, "0")}</span><h3>${esc(c.title)}</h3><div class="score">${c.score}<small> / 100 compatibility</small></div><p>${esc(c.description)}</p><p>${esc(c.reason)}</p><strong>Skills you bring</strong>${chips(c.existing)}<strong>Skills to build</strong>${chips(c.missing)}<details><summary>All required skills and roadmap</summary>${chips(c.required)}<p>${esc(c.roadmap)}</p></details><div class="actions"><button class="button secondary save-career" data-career="${esc(c.title)}">Save career</button><a class="report-link" href="${esc(c.resource)}" target="_blank" rel="noopener">Explore learning resource ↗</a><a class="report-link" href="workspace.html?page=learning&role=${encodeURIComponent(c.title)}">Build roadmap ↗</a></div></div>`).join("")}<div class="actions">${reportLink("careers", r.id)}${historyDelete("careers", r.id)}</div>`;
}
async function loadCareers() {
  $("#module-content").innerHTML =
    `<div class="grid-equal">${panel("What makes you, you?", `<p>Include technical and soft skills. Your results are starting points to explore.</p><form method="post" id="career-form">${field("Interests", "interests", profile.interests || "")}${field("Current skills, separated by commas", "skills", profile.skills || "")}${field("Academic background", "background", profile.background || "")}${field("Preferred industry", "industry", profile.industry || "")}${field("Career goals", "goals", profile.goals || "")}${area("Completed projects", "projects", profile.projects || "")}${button("Discover my matches")}</form>`)}<section class="panel"><h2>Five paths worth exploring</h2><div id="career-result">${empty()}</div></section></div>`;
  const history = await api("/api/history/careers");
  if (history.history.length)
    $("#career-result").innerHTML = renderCareers(history.history[0]);
  bindForm("#career-form", async (data) => {
    $("#career-result").innerHTML = renderCareers(
      await api("/api/careers", "POST", data),
    );
    toast("Your career matches are ready.");
  });
}
function renderPath(r) {
  return `<div class="result-card"><span class="badge">${esc(r.level.toUpperCase())} ROADMAP</span><h3>${esc(r.career)}</h3><p>${r.weeks} weeks · ${r.hours} hours/week · about ${r.daily_hours} hours on each of 5 study days</p><p>${esc(r.focus || r.method)}</p>${weekMap(r)}<progress max="${r.tasks.length || 1}" value="${r.tasks.filter((t) => t.done).length}" aria-label="Learning progress"></progress><small>${r.tasks.filter((t) => t.done).length} / ${r.tasks.length} tasks complete</small><p class="note">Milestone: ${esc(r.milestone)}</p><a class="report-link" href="${esc(r.resource)}" target="_blank" rel="noopener">Recommended free learning resource ↗</a>${r.tasks.map((t) => `<label class="task" ${t.day===1 ? 'id="week-'+t.week+'"' : ""}><input type="checkbox" class="learning-task" data-id="${t.id}" ${t.done ? "checked" : ""}><span>${esc(t.title)}</span><small>W${t.week} · D${t.day}</small></label>`).join("")}<div class="actions">${reportLink("learning", r.id)}${historyDelete("learning", r.id)}</div></div>`;
}
async function loadLearning() {
  $("#module-content").innerHTML =
    `<div class="grid-equal">${panel("A plan that fits your life", `<p>Set your direction and a realistic weekly commitment. Regenerating creates a new plan and preserves previous progress in history.</p><form method="post" id="learning-form">${careerSelect()}${field("Skills you already have", "skills", profile.skills || "")}${select("Experience level", "level", ["beginner", "intermediate", "advanced"])}${field("Available hours per week", "hours", 6, "number", 'min="1" max="40" required')}${button("Generate learning roadmap")}</form><details><summary>Saved roadmaps</summary><div id="path-history"></div></details>`)}<section class="panel"><h2>Your next steps</h2><div id="learning-result">${empty("Choose a career and start building momentum.")}</div></section></div>`;
  const query = new URLSearchParams(location.search);
  const resume = me.history.resume?.find(r => r.id === Number(query.get("resume")));
  const target = resume?.career || query.get("role");
  if (catalog.some(c=>c.title===target)) {
    const form = $("#learning-form");
    form.elements.career.value = target;
    if (resume) {
      form.elements.skills.value = resume.skills.join(", ");
      form.insertAdjacentHTML("afterbegin", '<p class="notice">Practice gaps from '+esc(resume.target)+'. Changing career switches to role skills.</p>');
    }
  }
  const history = await api("/api/history/learning");
  if (history.history.length)
    $("#learning-result").innerHTML = renderPath(history.history[0]);
  $("#path-history").innerHTML =
    history.history
      .map(
        (r) =>
          `<button class="plain open-path" data-id="${r.id}">${esc(r.career)} · Plan ${r.id}</button><br>`,
      )
      .join("") || empty();
  $$(".open-path").forEach(
    (b) =>
      (b.onclick = () =>
        ($("#learning-result").innerHTML = renderPath(
          history.history.find((r) => r.id === Number(b.dataset.id)),
        ))),
  );
  bindForm("#learning-form", async (data) => {
    if (resume && data.career === resume.career) data.resume = resume.id;
    $("#learning-result").innerHTML = renderPath(
      await api("/api/learning", "POST", data),
    );
    toast("Your roadmap is ready.");
  });
}
function showInterview(r) {
  interview = r;
  $("#interview-result").innerHTML =
    `<span class="badge">${esc(r.type)} · ${esc(r.difficulty)}</span><h3>${esc(r.career)}</h3>${r.questions.map((q, i) => `<div class="result-card"><small>QUESTION ${i + 1} OF ${r.questions.length}</small><p class="question">${esc(q.question)}</p><form method="post" id="answer-${i}">${area("Your answer", "answer", r.answers?.find((a) => a.index === i)?.answer || "", 'required maxlength="10000"')}${button("Evaluate answer")}</form><div id="feedback-${i}"></div></div>`).join("")}<div class="actions">${reportLink("interviews", r.id)}<button id="retry-interview" class="button secondary">Retry interview</button>${historyDelete("interviews", r.id)}</div><p class="notice" id="session-score">${r.answers?.length ? "Session average: " + r.score + "/100 across " + r.answers.length + " answered questions." : "Answer a question to begin your practice score."}</p>`;
  r.questions.forEach((q, i) => {
    bindForm("#answer-" + i, async (data) => {
      const e = await api(`/api/interviews/${r.id}/answers`, "POST", {
        ...data,
        index: i,
      });
      $("#feedback-" + i).innerHTML =
        `<div class="score">${e.score}<small> / 100</small></div>${chips(Object.entries(e.rubric).map(([k, v]) => k.replaceAll("_", " ") + ": " + v + "/25"))}<p>${esc(e.method)}</p><ul>${e.improvements.map((x) => `<li>${esc(x)}</li>`).join("")}</ul><details open><summary>Suggested answer structure</summary><p>${esc(e.suggested)}</p></details>`;
      const h = await api("/api/history/interviews");
      const session = h.history.find((x) => x.id === r.id);
      $("#session-score").textContent =
        `Session average: ${session.score}/100 across ${session.answers.length} answered questions.`;
      toast("Feedback ready.");
    });
  });
  $("#retry-interview").onclick = async () => {
    try {
      showInterview(
        await api("/api/interviews", "POST", {
          career: r.career,
          type: r.type,
          difficulty: r.difficulty,
        }),
      );
    } catch (e) {
      toast(e.message);
    }
  };
}
async function loadInterviews() {
  $("#module-content").innerHTML =
    `<div class="grid-equal">${panel("A safe place to practice", `<p>Prepare your thinking, refine your examples and build confidence.</p><form method="post" id="interview-form">${careerSelect()}${select("Interview type", "type", ["technical", "HR"])}${select("Difficulty", "difficulty", ["beginner", "intermediate", "advanced"])}${button("Start practice session")}</form><div class="note">Offline feedback uses a transparent rubric. Keywords and answer length are proxies, not a factual correctness assessment. Use teacher feedback for deeper review.</div><details><summary>Previous practice sessions</summary><div id="interview-history"></div></details>`)}<section class="panel"><h2>Your practice room</h2><div id="interview-result">${empty("Your next interview starts with a little practice.")}</div></section></div>`;
  const history = await api("/api/history/interviews");
  $("#interview-history").innerHTML =
    history.history
      .map(
        (r) =>
          `<button class="plain open-interview" data-id="${r.id}">${esc(r.career)} · ${esc(r.type)} · ${r.score}/100</button><br>`,
      )
      .join("") || empty();
  $$(".open-interview").forEach(
    (b) =>
      (b.onclick = () =>
        showInterview(
          history.history.find((r) => r.id === Number(b.dataset.id)),
        )),
  );
  if (history.history.length) showInterview(history.history[0]);
  bindForm("#interview-form", async (data) => {
    showInterview(await api("/api/interviews", "POST", data));
    toast("Your practice session is ready.");
  });
}
async function loadAdmin() {
  const [users, activity, courses] = await Promise.all([
    api("/api/admin/users"),
    api("/api/admin/activity"),
    api("/api/courses"),
  ]);
  $("#module-content").innerHTML =
    `<div class="stats"><div class="stat"><small>Platform accounts</small><strong>${users.users.length}</strong><span>Students, teachers and administrators</span></div><div class="stat"><small>Career profiles</small><strong>${catalog.length}</strong><span>Editable skill requirements</span></div><div class="stat"><small>Sample courses</small><strong>${courses.courses.length}</strong><span>Demonstration admission catalog</span></div><div class="stat"><small>Recent activity</small><strong>${activity.activities.length}</strong><span>Latest audit events</span></div></div>${panel("Account management", `<div class="table-wrap"><table><thead><tr><th>ID</th><th>NAME</th><th>EMAIL</th><th>ROLE</th><th>STATUS</th><th>ACTIONS</th></tr></thead><tbody>${users.users.map((u) => `<tr><td>${u.id}</td><td>${esc(u.name)}</td><td>${esc(u.email)}</td><td>${esc(u.role)}</td><td>${u.active ? "Active" : "Disabled"}</td><td><button class="plain toggle-user" data-id="${u.id}" data-active="${u.active}">${u.active ? "Disable" : "Enable"}</button><button class="plain rename-user" data-id="${u.id}" data-name="${esc(u.name)}">Rename</button><button class="plain delete-user" data-id="${u.id}">Delete</button></td></tr>`).join("")}</tbody></table></div><details><summary>Create student, teacher or administrator</summary><form method="post" id="create-user"><div class="form-grid">${field("Name", "name", "", "text", "required")}${field("Email", "email", "", "email", "required")}${field("Initial password", "password", "", "password", 'minlength="10" required')}${select("Role", "role", ["student", "teacher", "admin"])}</div>${button("Create account")}</form></details>`)}<div class="grid-equal">${panel("Admission catalog", `<p>Entries are always marked as samples until an official verification workflow is added.</p><div id="admin-courses">${courses.courses.map((c) => `<div class="activity"><div><strong>${esc(c.name)}</strong><small>${esc(c.college)}</small><button class="plain edit-course" data-id="${c.id}">Edit</button> · <button class="plain delete-course" data-id="${c.id}">Delete</button></div></div>`).join("")}</div><details id="course-editor"><summary>Add or edit sample course</summary><form method="post" id="course-form"></form></details>`)}${panel("Career and learning catalog", `<p>Update skill requirements and descriptions used by career matching and roadmap generation. Maintain curated HTTPS learning links used in career recommendations and roadmaps.</p>${catalog.map((c) => `<details><summary>${esc(c.title)}</summary><form method="post" class="career-edit" data-id="${c.id}">${field("Skills (comma separated)", "skills", c.skills, "text", "required")}${area("Description", "description", c.description, "required")}${field("Learning resource URL", "resource", c.resource, "url", "required")}${button()}</form></details>`).join("")}`)} </div>${panel("Application activity", activity.activities.map((a) => `<div class="activity"><span></span><div>${esc(a.action)}<small>User ${a.user_id} · ${esc(a.date)}</small></div></div>`).join("") || empty())}`;
  bindForm("#create-user", async (data) => {
    await api("/api/admin/users", "POST", data);
    toast("Account created.");
    await loadAdmin();
  });
  $$(".toggle-user").forEach(
    (b) =>
      (b.onclick = async () => {
        try {
          await api("/api/admin/users/" + b.dataset.id, "PUT", {
            active: b.dataset.active !== "true",
          });
          await loadAdmin();
        } catch (e) {
          toast(e.message);
        }
      }),
  );
  $$(".rename-user").forEach(
    (b) =>
      (b.onclick = async () => {
        const name = prompt("New name", b.dataset.name);
        if (!name) return;
        try {
          await api("/api/admin/users/" + b.dataset.id, "PUT", { name });
          await loadAdmin();
        } catch (e) {
          toast(e.message);
        }
      }),
  );
  $$(".delete-user").forEach(
    (b) =>
      (b.onclick = async () => {
        if (!confirm("Permanently delete this account and all private data?"))
          return;
        try {
          await api("/api/admin/users/" + b.dataset.id, "DELETE");
          await loadAdmin();
        } catch (e) {
          toast(e.message);
        }
      }),
  );
  let courseId = null;
  function courseFields(c = {}) {
    $("#course-form").innerHTML =
      `${field("Course name", "name", c.name || "", "text", "required")}${field("Sample college", "college", c.college || "", "text", "required")}${field("Field", "field", c.field || "", "text", "required")}${field("Minimum marks", "minimum_marks", c.minimum_marks || 50, "number", 'min="0" max="100" required')}${area("Description", "description", c.description || "")}${area("Procedure", "procedure", c.procedure || "Verify the official prospectus.", "required")}${area("Documents", "documents", c.documents || "Confirm the official document checklist.", "required")}${area("Scholarships", "scholarship", c.scholarship || "Verify eligibility with the provider.", "required")}${button("Save sample course")}`;
  }
  courseFields();
  bindForm("#course-form", async (data) => {
    await api(
      "/api/admin/courses" + (courseId ? "/" + courseId : ""),
      courseId ? "PUT" : "POST",
      data,
    );
    toast("Course saved.");
    await loadAdmin();
  });
  $$(".edit-course").forEach(
    (b) =>
      (b.onclick = () => {
        courseId = Number(b.dataset.id);
        courseFields(courses.courses.find((c) => c.id === courseId));
        $("#course-editor").open = true;
      }),
  );
  $$(".delete-course").forEach(
    (b) =>
      (b.onclick = async () => {
        if (!confirm("Delete this sample course?")) return;
        try {
          await api("/api/admin/courses/" + b.dataset.id, "DELETE");
          await loadAdmin();
        } catch (e) {
          toast(e.message);
        }
      }),
  );
  $$(".career-edit").forEach((f, i) => {
    f.id = "career-edit-" + i;
    bindForm("#" + f.id, async (data) => {
      await api("/api/admin/careers/" + f.dataset.id, "PUT", data);
      toast("Career requirements saved.");
    });
  });
}
document.addEventListener("click", async (event) => {
  const del = event.target.closest(".delete-history");
  if (del) {
    if (!confirm("Delete this saved result?")) return;
    try {
      await api(`/api/history/${del.dataset.kind}/${del.dataset.id}`, "DELETE");
      toast("Saved result deleted.");
      await loaders[moduleName]();
      if (moduleName === "admin") storagePanel();
      if (moduleName === "dashboard" && me.role === "student")
        $(".stats").insertAdjacentHTML("beforebegin", successPanel());
    } catch (e) {
      toast(e.message);
    }
  }
  const save = event.target.closest(".save-career");
  if (save) {
    if (!profile.id) {
      toast("Saving a preferred career requires a student profile.");
      return;
    }
    try {
      await api("/api/students/" + profile.id, "PUT", {
        preferred_career: save.dataset.career,
      });
      profile.preferred_career = save.dataset.career;
      toast("Preferred career saved.");
    } catch (e) {
      toast(e.message);
    }
  }
});
document.addEventListener("change", async (event) => {
  if (event.target.matches(".learning-task")) {
    const box = event.target;
    try {
      await api("/api/learning/tasks/" + box.dataset.id, "PUT", {
        done: box.checked,
      });
      const card = box.closest(".result-card");
      const progress = $("progress", card);
      progress.value = $$(".learning-task:checked", card).length;
      progress.nextElementSibling.textContent = `${progress.value} / ${progress.max} tasks complete`;
      const week = Math.floor($$(".learning-task",card).indexOf(box)/5);
      const count = $$(".learning-task",card).slice(week*5,week*5+5).filter(t=>t.checked).length;
      $$(".weeks b",card)[week].textContent = count + "/5";
      toast("Progress saved.");
    } catch (e) {
      box.checked = !box.checked;
      toast(e.message);
    }
  }
});
const loaders = {
  dashboard: loadDashboard,
  analytics: loadDashboard,
  profile: loadProfile,
  admissions: loadAdmissions,
  students: loadStudents,
  performance: loadPerformance,
  resume: loadResume,
  careers: loadCareers,
  learning: loadLearning,
  interviews: loadInterviews,
  admin: loadAdmin,
};
async function initialize() {
  try {
    if (localStorage.getItem("edunexus-theme") === "dark")
      document.body.classList.add("dark");
  } catch {}
  if ($("#theme-toggle"))
    $("#theme-toggle").onclick = () => {
      document.body.classList.toggle("dark");
      try {
        localStorage.setItem(
          "edunexus-theme",
          document.body.classList.contains("dark") ? "dark" : "light",
        );
      } catch {}
    };
  if ($("#menu-toggle"))
    $("#menu-toggle").onclick = () => $(".sidebar").classList.toggle("open");
  if ($("#logout"))
    $("#logout").onclick = async () => {
      try {
        const r = await api("/api/auth/logout", "POST", {});
        location.href = r.redirect;
      } catch (e) {
        toast(e.message);
      }
    };
  const auth = $("[data-auth]");
  if (auth) {
    auth.id = "auth-form";
    bindForm("#auth-form", async (data) => {
      const r = await api("/api/auth/" + auth.dataset.auth, "POST", data);
      location.href = r.redirect;
    });
  }
  if (moduleName) {
    try {
      const results = await Promise.all([
        api("/api/profile"),
        api("/api/career-catalog"),
      ]);
      profile = results[0].profile;
      catalog = results[1].careers;
      await loaders[moduleName]();
      if (moduleName === "admin") storagePanel();
      if (moduleName === "dashboard" && me.role === "student")
        $(".stats").insertAdjacentHTML("beforebegin", successPanel());
    } catch (e) {
      $("#module-content").innerHTML =
        `<div class="error-panel">${esc(e.message)} Refresh the page to retry.</div>`;
    }
  }
}
boot().then(initialize).catch(e=>toast(e.message));
