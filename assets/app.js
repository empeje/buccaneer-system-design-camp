// BEHAVIOUR ONLY. Information lives in content/program.json, curriculum in content/syllabus.json,
// prose in content/*.md. Works on GitHub Pages and with `python3 -m http.server`.
(function () {
  const app = document.getElementById("app");

  // ---- data layer: fetch and cache
  const memo = {};
  const get = (path, parse) => (memo[path] ||= fetch(path, { cache: "no-cache" }).then((r) => {
    if (!r.ok) throw new Error("Not found: " + path);
    return parse === "text" ? r.text() : r.json();
  }));
  const program = () => get("content/program.json");
  const syllabus = () => get("content/syllabus.json");
  const markdown = (path) => get(path, "text");

  // ---- view helpers: small, pure, no data
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const bullets = (items) => `<ul class="sq">${items.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>`;
  const box = (title, body) => `<div class="box"><h3>${esc(title)}</h3>${body}</div>`;
  const table = (head, rows, cls = "") => `<table class="${cls}"><thead><tr>${head.map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${
    rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${esc(c)}</th>` : `<td>${esc(c)}</td>`)).join("")}</tr>`).join("")}</tbody></table>`;
  const facts = (rows) => `<dl class="facts">${rows.map((r) => `<div><dt>${esc(r.k)}</dt><dd>${esc(r.v)}</dd></div>`).join("")}</dl>`;
  const md = (text) => `<article class="doc">${marked.parse(text, { mangle: false, headerIds: true })}</article>`;
  const open = (m) => m.status === "available";
  const joinLink = (p, text, cls = "") => `<a class="btn ${cls}" href="${esc(p.joinUrl || "#/join")}"${p.joinUrl ? ' target="_blank" rel="noopener"' : ""}>${esc(text)}</a>`;
  const weekRow = (m, body = "") => `<li class="week${open(m) ? "" : " soon"}"><span class="lab">${esc(m.week)}</span>
    <div>${open(m) ? `<a class="t" href="#/module/${esc(m.slug)}">${esc(m.title)}</a>` : `<span class="t">${esc(m.title)}</span>`}${body}</div>
    ${open(m) ? '<span class="badge">Read now</span>' : "<span></span>"}</li>`;

  // ---- pages
  async function home() {
    const [p, s] = await Promise.all([program(), syllabus()]);
    app.innerHTML = `
      <section class="hero">
        <div>
          <h1>${esc(p.headline[0])}<span>${esc(p.headline[1])}</span></h1>
          <p class="lead">${esc(p.tagline)}</p>
          <p class="meta">${p.meta.map(esc).join("<i></i>")}</p>
          <div class="cta">${joinLink(p, "Join Cohort 0")}<a class="btn ghost" href="#/syllabus">Syllabus</a></div>
        </div>
        <figure class="comic"><img src="assets/comics/new-year.svg" alt="Comic: a learner resolves to learn system design and adds Kafka to a whiteboard. A pirate-hat captain asks who the users are. Caption: The Code, step 1, read the map."></figure>
      </section>
      <section class="stats">${p.stats.map((x) => `<div class="stat"><b>${esc(x.n)}</b><span>${esc(x.l)}</span></div>`).join("")}</section>
      <section class="block narrow"><h2>Overview</h2>${p.overview.map((t) => `<p>${esc(t)}</p>`).join("")}</section>
      <section class="block"><h2>The Code</h2>
        <ol class="grid code">${s.code.map((c) => `<li class="box"><h3><span>${c.n}</span>${esc(c.pirate)}</h3><p>${esc(c.real)}</p></li>`).join("")}</ol></section>
      <section class="block"><h2>The program</h2>
        <ul class="weeks">${s.modules.map((m) => weekRow(m)).join("")}</ul>
        <p class="note"><a href="#/syllabus">What you will be able to do each week</a> · <a href="#/details">All the details</a></p></section>
      <section class="closing"><h2>Set sail in February.</h2>
        <div class="cta">${joinLink(p, "Join Cohort 0")}</div></section>`;
  }

  async function syllabusPage() {
    const s = await syllabus();
    app.innerHTML = `<h1 class="page-title">Syllabus</h1><p class="lead">Eight weeks. Each ends with something you can do.</p>
      <ul class="weeks">${s.modules.map((m) => weekRow(m, `<p>${esc(m.outcome)}</p>`)).join("")}</ul>`;
  }

  async function details() {
    const p = await program();
    const modes = p.modes;
    app.innerHTML = `<h1 class="page-title">Details</h1>
      <section class="block">${facts(p.facts)}</section>
      <section class="block"><h2>Is it for you?</h2>
        <div class="grid">${box("Yes, if", bullets(p.audience.for))}${box("Not if", bullets(p.audience.notFor))}</div></section>
      <section class="block"><h2>Prerequisites</h2>
        <div class="grid">${box("Required", bullets(p.prereqs.required))}${box("Helpful", bullets(p.prereqs.helpful))}${box("Not required", bullets(p.prereqs.notRequired))}</div></section>
      <section class="block"><h2>A typical week</h2>${table(["Step", "Time"], p.week.map((w) => [w.t, w.d]))}</section>
      <section class="block"><h2>How to take it</h2>${table(modes.headers, modes.rows)}<p class="note">${esc(modes.note)}</p></section>
      <section class="block"><h2>Three tracks</h2>
        <div class="grid">${p.tracks.map((t) => box(t.name, `<p>${esc(t.for)}</p><p class="state ${esc(t.state)}">${esc(t.status)}</p>`)).join("")}</div></section>`;
  }

  async function calendar() {
    const c = (await program()).calendar;
    app.innerHTML = `<h1 class="page-title">Calendar</h1><p class="lead">Sessions appear here as they are announced.</p>
      <iframe class="cal" src="${esc(c.embed)}" title="Events calendar" loading="lazy"></iframe>
      <p class="links"><a class="btn" href="${esc(c.url)}" target="_blank" rel="noopener">Open on Luma</a><a href="${esc(c.ics)}">Subscribe (iCal)</a></p>`;
  }

  async function module_(slug) {
    const m = (await syllabus()).modules.find((x) => x.slug === slug);
    if (!m || !open(m)) return soon();
    app.innerHTML = `<p class="crumbs"><a href="#/syllabus">Syllabus</a> / ${esc(m.week)}</p>${md(await markdown(`content/modules/${slug}.md`))}
      <p class="pager"><a href="#/syllabus">← Syllabus</a></p>`;
  }

  async function page(name) {
    app.innerHTML = md(await markdown(`content/${name}.md`));
  }

  // Kit's embed script renders the form where the script tag sits. Scripts added through innerHTML do not run,
  // so the tag is created here. Form id and URL live in content/program.json.
  async function joinPage() {
    await page("join");
    const f = (await program()).interestForm;
    const host = document.createElement("div");
    host.className = "interest";
    app.querySelector(".doc p").after(host);
    const s = document.createElement("script");
    s.async = true; s.dataset.uid = f.uid; s.src = f.src;
    host.appendChild(s);
  }

  const soon = () => { app.innerHTML = '<h1 class="page-title">Coming soon</h1><p><a href="#/syllabus">← Syllabus</a></p>'; };
  const missing = () => { app.innerHTML = '<h1 class="page-title">Not found</h1><p><a href="#/">← Home</a></p>'; };

  // ---- router
  const routes = { "": home, syllabus: syllabusPage, details, calendar, faq: () => page("faq"), join: joinPage };
  async function route() {
    const [head, arg] = location.hash.replace(/^#\/?/, "").split("/");
    window.scrollTo(0, 0);
    try {
      if (head === "module" && /^[\w-]+$/.test(arg || "")) return await module_(arg);
      return await (routes[head] || missing)();
    } catch (e) {
      app.innerHTML = `<h1 class="page-title">Something went wrong</h1><p>${esc(e.message)}</p>
        <p class="note">Opening index.html from disk does not work. Run <code>python3 -m http.server</code> in the repo root.</p>`;
    }
  }
  window.addEventListener("hashchange", route);
  route();
})();
