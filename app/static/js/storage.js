function storagePanel() {
  const box = document.createElement("section");
  box.className = "panel";
  box.innerHTML =
    '<h2>Browser data</h2><p>Backups include every local demo profile, history and password hash. Restore only your own unmodified exports.</p><button class="button">Export backup</button><label>Restore backup<input type="file" accept=".json"></label><button class="button danger">Reset demo</button>';
  document.querySelector("#module-content").prepend(box);
  box.firstElementChild.nextElementSibling.nextElementSibling.onclick = () =>
    download("edunexus.json", localStorage.getItem(key));
  box.lastElementChild.onclick = () => {
    if (confirm("Erase all local accounts and restore sample data?")) {
      localStorage.removeItem(key);
      localStorage.removeItem("edunexus-theme");
      delete sessionStorage.edu;
      location.replace("login.html");
    }
  };
  box.querySelector("input").onchange = async (e) => {
    try {
      const raw = await e.target.files[0].text(),
        data = JSON.parse(raw);
      if (
        !Number.isSafeInteger(data.counter) ||
        !Array.isArray(data.courses) ||
        !Array.isArray(data.careers) ||
        !data.users.some((u) => u.role === "admin" && u.active) ||
        data.users.some(
          (u) =>
            !u.digest ||
            !u.salt ||
            u.password ||
            !Array.isArray(u.records) ||
            !u.history,
        )
      )
        fail("Invalid backup");
      if (
        JSON.stringify(data, (k, v) => {
          if (k === "resource" && !/^https:\/\//.test(v)) fail("Invalid link");
          if (
            [
              "id",
              "week",
              "day",
              "marks",
              "attendance",
              "internal",
              "assignments",
              "minimum_marks",
              "score",
              "semester",
              "hours",
              "weeks",
              "daily_hours",
              "index",
            ].includes(k) &&
            (!Number.isFinite(+v) || typeof v === "object")
          )
            fail("Invalid number");
          return v;
        }).length > 5000000
      )
        fail("Backup too large");
      if (confirm("Replace all demo data on this browser?")) {
        localStorage.setItem(key, raw);
        delete sessionStorage.edu;
        location.replace("login.html");
      }
    } catch {
      toast("Unable to restore this backup. Check the file and storage space.");
    }
  };
}
