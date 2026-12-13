const key = "edu.static.1",
  dbData = {},
  uid = () => crypto.randomUUID(),
  fail = (m) => {
    throw Error(m);
  };
let state, me;
const tourStart = location.hash === "#judge" && document.body.dataset.module;
if (tourStart) {
  sessionStorage.touring = "yes";
  sessionStorage.removeItem(key);
  history.replaceState(null, "", location.pathname + location.search);
} else if (!document.body.dataset.module) {
  delete sessionStorage.touring;
  sessionStorage.removeItem(key);
}
const touring = !!sessionStorage.touring;
const dataStore = touring ? sessionStorage : localStorage;
const save = () => dataStore.setItem(key, JSON.stringify(state));
const num = (v, max = 100, min = 0) =>
  String(v ?? "").trim() && Number.isFinite(+v) && +v >= min && +v <= max
    ? +v
    : fail("Check numeric values and ranges.");
async function hash(p, s) {
  const enc = new TextEncoder(),
    k = await crypto.subtle.importKey("raw", enc.encode(p), "PBKDF2", false, [
      "deriveBits",
    ]);
  return Array.from(
    new Uint8Array(
      await crypto.subtle.deriveBits(
        {
          name: "PBKDF2",
          salt: enc.encode(s),
          iterations: 150000,
          hash: "SHA-256",
        },
        k,
        256,
      ),
    ),
  ).join(".");
}
function next() {
  return ++state.counter;
}
async function account({ name, email, password, role }) {
  email = email.trim().toLowerCase();
  if (
    !name.trim() ||
    !/.+@.+\..+/.test(email) ||
    password.length < 10 ||
    state.users.some((u) => u.email === email)
  )
    fail("Check name, unique email and password (10+ characters).");
  const salt = uid(),
    id = next(),
    digest = await hash(password, salt);
  state.users.push({
    name,
    email,
    role,
    salt,
    digest,
    id,
    active: true,
    course: "Computer Science",
    semester: 1,
    skills: "",
    records: [],
    activities: [],
    history: {},
    ...(role === "student"
      ? { student_code: "EN-" + id.toString().padStart(5, "0") }
      : {}),
  });
}
async function boot() {
  if (!moduleName && !document.querySelector("[data-auth]")) return;
  await Promise.all(
    [
      "careers",
      "admissions",
      "titles",
      "model",
      "interview_questions",
      "resume_keywords",
    ].map(
      async (n) =>
        (dbData[n] = await (await fetch("datasets/" + n + ".json")).json()),
    ),
  );
  if (!dataStore.getItem(key)) {
    state = {
      counter: 0,
      users: [],
      courses: dbData.admissions.map((c, i) => ({
        ...c,
        id: i + 1,
        procedure:
          "Review the official prospectus, apply and follow selection instructions.",
        documents: "ID, transcripts, photograph and applicable certificates.",
        scholarship:
          "Verify criteria and dates with the institution or National Scholarship Portal.",
      })),
      careers: dbData.careers.map((c, i) => ({ ...c, id: i + 1 })),
    };
    for (const role of ["teacher", "admin", "student"])
      await account({
        role,
        name: {
          student: "Aarav Patel",
          teacher: "Maya Rao",
          admin: "Alex Morgan",
        }[role],
        email: role + "@edunexus.test",
        password: "Explore2026!",
      });
    Object.assign(state.users[2], {
      teacher_id: 1,
      skills: "python,sql,communication",
      interests: "data science",
      records: ["Algorithms", "Mathematics", "Databases", "Networks"].map(
        (subject, i) => ({
          id: next(),
          subject,
          semester: 1,
          marks: [84, 78, 91, 72][i],
          attendance: 89,
          internal: 80,
          assignments: 85,
          feedback: "Keep practicing.",
        }),
      ),
    });
    if (touring) {
      pdfjsLib.GlobalWorkerOptions.workerSrc = "app/static/vendor/worker.js";
      await seedTour(state.users[2]);
    }
    save();
  }
  refresh();
  if (!moduleName) return;
  if (
    !me ||
    !Object.hasOwn(dbData.titles, moduleName) ||
    (moduleName === "admin" && me.role !== "admin")
  ) {
    location.replace("login.html");
    fail("Sign in to continue.");
  }
  if (touring) {
    document.querySelector("#logout").textContent = "Exit judge demo";
    document.querySelector(".workspace-main").insertAdjacentHTML("afterbegin",
      '<div class="notice">Judge demo · Fictional student · Changes last until you exit.</div>');
  }
  document.body.dataset.role = me.role;
  document.querySelector(".page-heading h1").textContent =
    dbData.titles[moduleName];
  document.querySelector(".topbar b").textContent = "/ " + moduleName;
  document.querySelector(".user-link strong").textContent = me.name;
  document
    .querySelectorAll(".avatar")
    .forEach((a) => (a.textContent = me.name[0]));
  document
    .querySelectorAll(".date-chip,.user-link small")
    .forEach((a) => (a.textContent = me.role + " workspace"));
  document.querySelectorAll(".sidebar nav a").forEach((a) => {
    a.querySelector("b")?.remove();
    a.classList.toggle("active", a.search === "?page=" + moduleName);
    if (a.search === "?page=admin" && me.role !== "admin") a.remove();
  });
  if (!touring) document
    .querySelector(".workspace-main")
    .insertAdjacentHTML(
      "afterbegin",
      '<p class="notice">Local demonstration · Use fictional information only. Anyone with browser access can inspect this data.</p>',
    );
  pdfjsLib.GlobalWorkerOptions.workerSrc = "app/static/vendor/worker.js";
}
function refresh() {
  state = JSON.parse(dataStore.getItem(key));
  me = state.users.find((u) => u.active && (touring ? u.role === "student" : String(u.id) === sessionStorage.edu));
}
function visible() {
  return state.users.filter(
    (u) =>
      u.role === "student" &&
      (u === me ||
        me.role === "admin" ||
        (me.role === "teacher" && u.teacher_id === me.id)),
  );
}
const historyFor = (k) => (me.history[k] ??= []);
function log(action) {
  me.activities.unshift({
    action,
    date: new Date().toISOString().slice(0, -1),
    user_id: me.id,
  });
}
function record(d, id = next()) {
  if (!d.subject?.trim()) fail("Subject required.");
  return {
    id,
    subject: d.subject,
    feedback: d.feedback || "",
    semester: num(d.semester, 12, 1),
    ...Object.fromEntries(
      ["marks", "attendance", "internal", "assignments"].map((k) => [
        k,
        num(d[k]),
      ]),
    ),
  };
}
async function api(url, method = "GET", d = {}) {
  refresh();
  const result = await route(url, method, d);
  if (method !== "GET") {
    if (me && url.indexOf("/auth/") < 0) log(method + " " + url.split("/")[2]);
    save();
  }
  return result || {};
}
async function route(url, method, d) {
  const [k, a, b, c] = url.slice(5).split("/"),
    del = method === "DELETE",
    get = method === "GET";
  if (k === "auth") {
    if (a === "logout") {
      if (!touring) delete sessionStorage.edu;
      return { redirect: "login.html" };
    }
    if (a === "register") await account({ ...d, role: "student" });
    const u = state.users.find(
      (x) => x.email === d.email.trim().toLowerCase() && x.active,
    );
    if (!u || u.digest !== (await hash(d.password, u.salt)))
      fail("Check your email and password.");
    sessionStorage.edu = u.id;
    return { redirect: "workspace.html?page=dashboard" };
  }
  if (!me) fail("Please sign in again.");
  if (k === "profile") {
    if (!del) return { profile: me };
    if (me.role === "admin" || (await hash(d.password, me.salt)) !== me.digest)
      fail("Administrator protected or password incorrect.");
    state.users.splice(state.users.indexOf(me), 1);
    if (!touring) delete sessionStorage.edu;
    return { redirect: "index.html" };
  }
  if (k === "career-catalog") return { careers: state.careers };
  if (k === "courses") return { courses: state.courses };
  if (k === "dashboard") {
    const records = visible().flatMap((u) => u.records),
      tasks = historyFor("learning").flatMap((p) => p.tasks);
    return {
      records,
      students: visible().length,
      average: +(
        records.reduce((s, r) => s + r.marks, 0) / (records.length || 1)
      ).toFixed(1),
      support: visible().filter((u) => u.records.some((r) => r.marks < 50))
        .length,
      total_tasks: tasks.length,
      completed_tasks: tasks.filter((t) => t.done).length,
      activities: me.activities.slice(0, 10),
      notifications: [
        { message: "Your records and plans are saved on this browser." },
      ],
    };
  }
  if (k === "admin") {
    if (me.role !== "admin") fail("Administrator required.");
    if (a === "activity")
      return {
        activities: state.users
          .flatMap((u) => u.activities)
          .sort((x, y) => y.date.localeCompare(x.date)),
      };
    const list = state[a],
      item = list.find((x) => x.id == b);
    if (get) return { users: list };
    if (item === me) fail("Your administrator account is protected.");
    if (del) {
      if (item) list.splice(list.indexOf(item), 1);
      return;
    }
    if (a === "users" && !item) return account(d);
    if (a === "careers" && !/^https:\/\/[^/]+/.test(d.resource))
      fail("Use an HTTPS resource.");
    if (a === "courses") d.minimum_marks = num(d.minimum_marks);
    if (item) Object.assign(item, d);
    else list.push({ ...d, id: next() + 100, sample: true });
    return;
  }
  if (k === "students" || k === "records") {
    if (!a) return { students: visible() };
    const u = visible().find((u) =>
      k === "students" ? u.id == a : u.records.some((r) => r.id == a),
    );
    if (!u) fail("Student unavailable.");
    if (k === "records") {
      const i = u.records.findIndex((r) => r.id == a);
      if (del) u.records.splice(i, 1);
      else u.records[i] = record(d, +a);
      return;
    }
    if (!b) {
      if (d.teacher_id) {
        if (
          me.role !== "admin" ||
          !state.users.some((x) => x.role === "teacher" && x.id == d.teacher_id)
        )
          fail("Choose a teacher ID.");
        d.teacher_id = +d.teacher_id;
      }
      Object.assign(u, d);
      return { profile: u };
    }
    if (get) return { records: u.records };
    if (b === "import") {
      const rows = Papa.parse(await d.get("file").text(), {
        header: true,
        skipEmptyLines: "greedy",
      });
      if (rows.errors.length || !rows.data.length || rows.data.length > 500)
        fail("Check CSV headers and row count.");
      u.records.push(...rows.data.map((x) => record(x)));
      return { message: "Records imported." };
    }
    u.records.push(record(d));
    return;
  }
  if (k === "history") {
    if (del) me.history[a] = historyFor(a).filter((x) => x.id != b);
    return { history: historyFor(a) };
  }
  if (k === "learning" && a) {
    historyFor(k)
      .flatMap((x) => x.tasks)
      .find((t) => t.id == b).done = d.done;
    return;
  }
  if (k === "interviews" && a) {
    const row = historyFor(k).find((x) => x.id == a),
      answer = grade(row.questions[d.index], d);
    row.answers = row.answers.filter((x) => x.index != d.index).concat(answer);
    row.score =
      row.answers.reduce((s, x) => s + x.score, 0) / row.answers.length;
    return answer;
  }
  const row = { ...(await compute(k, d)), id: next() };
  historyFor(k).unshift(row);
  return row;
}
