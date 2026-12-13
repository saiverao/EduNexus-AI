// Reuse the same scoring functions as the student forms.
async function seedTour(student) {
  const career = "AI Engineer", skills = student.skills;
  student.preferred_career = career;
  async function add(tool, input) {
    const result = { ...await compute(tool, input), id: next() };
    student.history[tool] = [result];
    return result;
  }
  await add("admissions", {question:"Which documents do I need?", interests:"computer science", marks:84});
  await add("performance", {previous_marks:81, attendance:89, study_hours:3, assignments:85, internal:80, prior_performance:78});
  await add("careers", {skills, interests:"machine learning and AI applications"});
  const plan = await add("learning", {career, skills, level:"intermediate", hours:5});
  plan.tasks.slice(0, 6).forEach(t => t.done = true);
  const practice = await add("interviews", {career, type:"technical", difficulty:"beginner"});
  practice.answers.push(grade(practice.questions[0], {index:0, answer:"I would use Python to clean the training data, test the model on unseen examples and compare its accuracy with a simple baseline."}));
  practice.score = practice.answers[0].score;
  const sample = new jspdf.jsPDF();
  sample.text(["Aarav Patel | aarav@example.test","Education: Computer Science","Skills: Python, SQL and communication","Projects: Built a dashboard for four courses."], 15, 20);
  const form = new FormData();
  form.set("file", sample.output("blob"), "sample.pdf");
  form.set("career", career);
  form.set("job", "");
  await add("resume", form);
}

function successPanel() {
  const latest = k => me.history[k]?.[0];
  const tasks = latest("learning")?.tasks;
  const rows = [
    ["performance","Prediction",latest("performance")?.marks,"Review the factors behind your estimate"],
    ["resume","Resume",latest("resume")?.score,"Check which skills your resume demonstrates"],
    ["careers","Top match",latest("careers")?.careers[0]?.score,"Compare your skills with your top role"],
    ["learning","Roadmap",tasks?.length ? 100 * tasks.filter(t=>t.done).length / tasks.length : null,
      tasks?.find(t=>!t.done)?.title || "Build a new learning plan"],
    ["interviews","Interview",me.history.interviews?.find(r=>r.answers.length)?.score,"Practice an answer with a measurable result"]
  ];
  const scored = rows.filter(r=>Number.isFinite(r[2])).sort((a,b)=>a[2]-b[2]);
  const mean = scored.length ? Math.round(scored.reduce((sum,r)=>sum+r[2],0)/scored.length) : "—";
  const nextStep = scored.find(r=>r[2]<100) || rows.find(r=>r[2]==null);
  return `<section class="panel success"><span class="badge">STUDENT SUCCESS INTELLIGENCE</span>
    <h2>Readiness · ${mean} / 100</h2>
    <div class="signals">${rows.map(([key,title,value])=>`<a href="?page=${key}">${title} ↗
      <strong>${value == null ? "Start" : Math.round(value)+"%"}</strong>
      <progress aria-label="${title}" max="100" value="${value||0}"></progress></a>`).join("")}</div>
    ${nextStep ? `<a class="report-link" href="?page=${nextStep[0]}">Next step · ${esc(nextStep[3])} ↗</a>` : "All milestones complete."}
    <details><summary>How this works · ${scored.length} of 5 signals</summary>
    Equal average of available latest scores, including the best career match, completed task percentage and most recent scored interview. Missing scores are excluded. The lowest score guides your next step. This is a planning aid, not a probability of success.</details>
    <a class="report-link" href="?page=students">Academic records ↗</a> · <a class="report-link" href="?page=admissions">Admission guidance ↗</a></section>`;
}

function explain(r) {
  const {metrics, weights, bias, medians} = dbData.model;
  const base = weights.reduce((n,w,i)=>n+w*medians[i],bias);
  const effects = metrics.features.map((key,i)=>({
    label:key.replaceAll("_"," "), delta:weights[i]*(r.factors[key]-medians[i])
  })).sort((a,b)=>Math.abs(b.delta)-Math.abs(a.delta));
  return `<div class="insight"><strong>What shaped this estimate?</strong>
    <p>Starting at ${base.toFixed(2)} marks with all inputs at training medians</p>
    ${effects.map(e=>`<div class="effect"><span>${e.label}</span><b>${e.delta>=0?"+":""}${e.delta.toFixed(2)}</b></div>`).join("")}
    <small>Points = coefficient × difference from median. Totals are rounded and limited to 0–100. These are associations, not causes.</small></div>`;
}

function gapPanel(r) {
  if (!r.required) return "";
  const hit = r.required.filter(x=>!r.missing.includes(x));
  return `<div class="insight"><strong>${esc(r.target)} · skill gap</strong>
    ${r.required.length ? `<p>${hit.length} of ${r.required.length} keywords found · ${esc(hit.join(", ") || "No matches")}</p>
    <progress aria-label="Skill coverage" max="${r.required.length}" value="${hit.length}"></progress>
    <p>${r.missing.length ? "Build a project demonstrating "+esc(r.missing.join(", "))+" and report the outcome." : "All keywords found. Add measurable evidence for each."}</p>
    <a class="report-link" href="?page=learning&resume=${r.id}">Plan practice for this target ↗</a>` : "<p>No supported keywords found. Try a more detailed job description.</p>"}</div>`;
}

function weekMap(r) {
  return `<nav class="weeks" aria-label="Jump to week">${Array.from({length:r.weeks},(_,i)=>
    `<a href="#week-${i+1}">Week ${i+1} <b>${r.tasks.slice(i*5,i*5+5).filter(t=>t.done).length}/5</b></a>`).join("")}</nav>`;
}
