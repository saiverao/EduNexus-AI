function matches(s, list) {
  return list.filter((x) =>
    new RegExp(
      "(?:^|\\W)" + x.trim().replace(/[^\w ]/g, "\\$&") + "(?=\\W|$)",
      "i",
    ).test(s),
  );
}
function similarity(texts) {
  const docs = texts.map((s) => s.toLowerCase().match(/\w+/g) || []),
    terms = [...new Set(docs.flat())];
  const weights = terms.map(
    (t) =>
      1 +
      Math.log(
        (1 + docs.length) / (1 + docs.filter((d) => d.includes(t)).length),
      ),
  );
  const vectors = docs.map((d) => {
    const freq = new Map();
    for (const t of d) freq.set(t, (freq.get(t) || 0) + 1);
    const v = terms.map((t, i) => (freq.get(t) || 0) * weights[i]);
    const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0)) || 1;
    return v.map((x) => x / norm);
  });
  return vectors
    .slice(1)
    .map((v) => v.reduce((s, x, i) => s + x * vectors[0][i], 0));
}
function grade(q, d) {
  const found = matches(d.answer, q.keywords),
    n = d.answer.trim().split(/\s+/).length;
  const rubric = {
    relevance: Math.round((25 * found.length) / q.keywords.length),
    technical_proxy: Math.min(25, found.length * 5),
    clarity: n > 250 ? 15 : Math.min(25, Math.round(n / 3)),
    completeness: Math.min(25, Math.round(n / 4)),
  };
  return {
    ...d,
    rubric,
    score: Object.values(rubric).reduce((a, b) => a + b),
    method: "Keyword and length proxies cannot verify factual correctness.",
    suggested: q.suggested,
    improvements: [
      "Include a measurable outcome.",
      ...q.keywords
        .filter((x) => !found.includes(x))
        .map((x) => "Discuss " + x),
    ],
  };
}
async function compute(k, d) {
  const role = state.careers.find(
    (c) => c.title === (d instanceof FormData ? d.get("career") : d.career),
  );
  if (k === "admissions") {
    const q = d.question.toLowerCase(),
      words = (d.interests + " " + q).toLowerCase().match(/\w{3,}/g) || [],
      rank = (c) =>
        words.filter((w) =>
          (c.name + " " + c.description + " " + c.field)
            .toLowerCase()
            .includes(w),
        ).length;
    const courses = state.courses
      .filter((c) => c.minimum_marks <= num(d.marks))
      .sort((a, b) => rank(b) - rank(a));
    const c = courses[0] || state.courses[0] || {};
    return {
      question: d.question,
      courses,
      method: "Local knowledge matching",
      answer:
        "Based on sample admission records, eligible options in order of interest match: " +
        (courses.map((c) => c.name).join(", ") || "none") +
        ". " +
        [
          c.procedure,
          q.includes("document") && c.documents,
          q.includes("scholar") && c.scholarship,
        ]
          .filter(Boolean)
          .join(" ") +
        " Confirm prerequisites with the college.",
    };
  }
  if (k === "performance") {
    const { metrics, weights, bias } = dbData.model;
    const marks = metrics.features.reduce(
      (s, f, i) => s + weights[i] * num(d[f], f === "study_hours" ? 12 : 100),
      bias,
    );
    const recommendations = ["Review your weakest subject with a teacher."];
    if (d.attendance < 75)
      recommendations.push("Create an attendance recovery plan.");
    if (d.assignments < 70)
      recommendations.push("Reserve a daily assignment block.");
    if (d.study_hours < 2)
      recommendations.push("Start with two short study sessions per day.");
    return {
      marks: +Math.max(0, Math.min(100, marks)).toFixed(1),
      recommendations,
      factors: d,
      model: metrics.selected_model,
      evaluation: metrics.test[metrics.selected_model],
      method: "Trained ML · Linear regression",
      disclaimer:
        "Synthetic training data. Use this estimate alongside teacher guidance.",
    };
  }
  if (k === "careers") {
    const query = Object.values(d).join(" ");
    if (!query.trim()) fail("Enter skills or interests.");
    const sims = similarity([
      query,
      ...state.careers.map(
        (c) => c.title + " " + c.description + " " + c.skills,
      ),
    ]);
    return {
      method: "60% TF-IDF similarity and 40% skill coverage",
      careers: state.careers
        .map((c, i) => {
          const required = c.skills.split(",").map((x) => x.trim()),
            existing = matches(d.skills, required),
            missing = required.filter((x) => !existing.includes(x));
          return {
            ...c,
            required,
            existing,
            missing,
            score: +(
              60 * sims[i] +
              (40 * existing.length) / required.length
            ).toFixed(1),
            reason:
              existing.length +
              " of " +
              required.length +
              " skills matched. Text similarity " +
              sims[i].toFixed(2),
            roadmap:
              "Practice " +
              (missing.join(", ") || "advanced applications") +
              ", build a portfolio project and document your results.",
          };
        })
        .sort((a, b) => b.score - a.score)
        .slice(0, 5),
    };
  }
  if (k === "learning") {
    const source = me?.history.resume?.find(r => r.id === Number(d.resume) && r.career === role.title);
    const topics = (source?.required?.join(",") || role.skills)
      .split(",")
      .filter((x) => !matches(d.skills, [x]).length);
    if (!topics.length) topics.push("portfolio development");
    const hours = num(d.hours, 40, 1),
      weeks = Math.ceil(
        (topics.length *
          { beginner: 12, intermediate: 8, advanced: 5 }[d.level]) /
          hours,
      );
    const tasks = Array.from({ length: weeks * 5 }, (_, i) => ({
      id: next(),
      week: 1 + Math.floor(i / 5),
      day: (i % 5) + 1,
      title:
        [
          "Study",
          "Practice",
          "Test your knowledge of",
          "Apply in a project:",
          "Explain",
        ][i % 5] +
        " " +
        topics
          .slice(
            Math.floor((i * topics.length) / (weeks * 5)),
            Math.ceil(((i + 1) * topics.length) / (weeks * 5)),
          )
          .join(" and "),
      done: false,
    }));
    return {
      ...d,
      weeks,
      tasks,
      daily_hours: hours / 5,
      resource: role.resource,
      focus: source?.target,
      method: "Rule-based skill gap schedule",
      milestone:
        "Build a case study for this goal: " +
        role.description +
        ". Include a working example and measure the outcome.",
    };
  }
  if (k === "interviews")
    return {
      ...d,
      questions: dbData.interview_questions
        .filter(
          (q) =>
            q.role === d.career &&
            q.type === d.type &&
            q.difficulty === d.difficulty,
        )
        .map((q) => ({
          ...q,
          question:
            q.question +
            {
              beginner: " Define the key terms.",
              intermediate: " Include a practical example.",
              advanced: " Compare alternatives and defend your trade-offs.",
            }[d.difficulty],
        })),
      answers: [],
      score: 0,
    };
  if (k === "resume") {
    const f = d.get("file");
    if (f.size > 5242880) fail("Maximum file size is 5 MB.");
    let s = "";
    try {
      const buffer = await f.arrayBuffer();
      if (/\.docx$/i.test(f.name))
        s = (await mammoth.extractRawText({ arrayBuffer: buffer })).value;
      else if (/\.pdf$/i.test(f.name)) {
        const pdf = await pdfjsLib.getDocument({
          data: buffer,
          isEvalSupported: false,
        }).promise;
        if (pdf.numPages > 40) fail("Too many pages");
        for (let i = 1; i <= pdf.numPages; i++)
          s +=
            (await (await pdf.getPage(i)).getTextContent()).items
              .map((x) => x.str + (x.hasEOL ? "\n" : " "))
              .join("") + "\n";
      }
    } catch {
      fail("Use a valid unlocked PDF (up to 40 pages) or DOCX.");
    }
    if (s.trim().length < 30 || s.length > 80000)
      fail("Choose a text-based PDF or DOCX with 30–80,000 characters.");
    const job = d.get("job").trim() || role.title + " " + role.skills,
      skills = matches(s, dbData.resume_keywords),
      required = matches(job, dbData.resume_keywords),
      missing = required.filter((x) => !skills.includes(x));
    const sections = {
        contact: /\S+@\S+/.test(s),
        skills: /skills|technologies/i.test(s),
      },
      excerpts = {};
    for (const [name, re] of Object.entries({
      education: /education|degree|bachelor|college/i,
      experience: /experience|intern|employment/i,
      projects: /project|portfolio/i,
    })) {
      const lines = s.split("\n").filter((l) => re.test(l));
      sections[name] = !!lines.length;
      excerpts[name] = lines
        .map((l) => l.replace(/\S+@\S+/g, "[email]").slice(0, 150))
        .slice(0, 3);
    }
    const score =
      8 * Object.values(sections).filter(Boolean).length +
      40 * (required.length ? 1 - missing.length / required.length : 0) +
      20 * similarity([s, job])[0];
    return {
      score: +score.toFixed(1),
      skills,
      required,
      career: role.title,
      target: d.get("job").trim() ? "Job description" : role.title,
      missing,
      sections,
      excerpts,
      method: "Estimated readiness only. No commercial ATS is involved.",
      formula:
        "40% completeness + 40% keyword coverage + 20% TF-IDF similarity",
      suggestions: [
        "Quantify project outcomes.",
        ...Object.keys(sections)
          .filter((k) => !sections[k])
          .map((k) => "Add " + k),
      ],
      privacy:
        "Analysis and selected excerpts are saved locally. Use a fictional resume.",
    };
  }
}
function download(name, content) {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([content]));
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 2000);
}
document.addEventListener("click", (e) => {
  const link = e.target.closest('a[href^="#api/"]');
  if (!link) return;
  e.preventDefault();
  refresh();
  const [, type, k, id] = link.hash.split("/");
  if (type === "students")
    return download(
      "records.csv",
      Papa.unparse(visible().find((u) => u.id == k).records, {
        escapeFormulae: true,
        columns: [
          "subject",
          "semester",
          "marks",
          "internal",
          "attendance",
          "assignments",
          "feedback",
        ],
      }),
    );
  const data =
    k === "academic"
      ? visible().find((u) => u.id == id).records
      : historyFor(k).find((r) => r.id == id);
  const pdf = new jspdf.jsPDF();
  let y = 20;
  function line(s) {
    for (const l of pdf.splitTextToSize(s, 170)) {
      if (y > 280) {
        pdf.addPage();
        y = 20;
      }
      pdf.text(l, 18, y);
      y += 6;
    }
  }
  pdf.setTextColor(55, 60, 160);
  line("EduNexus AI / " + k.toUpperCase());
  y += 7;
  pdf.setFontSize(11);
  pdf.setTextColor(30, 44, 70);
  function render(v) {
    for (const [k, x] of Object.entries(v)) {
      if (typeof x === "object") {
        line(isNaN(k) ? k.toUpperCase() : "Item " + (+k + 1));
        render(x);
      } else line(k.replaceAll("_", " ") + ": " + x);
    }
  }
  render(data);
  pdf.save("EduNexus-" + k + ".pdf");
});
