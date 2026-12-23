// Search runs here, on one static file. Nothing typed leaves the page.
(() => {
  const input = document.getElementById("help-q");
  const list = document.getElementById("help-results");
  const count = document.getElementById("help-count");
  const menu = document.querySelector(".help-menu");
  const wide = matchMedia("(min-width:901px)");
  if (menu) {
    const fit = () => { menu.open = wide.matches; };
    fit();
    wide.addEventListener("change", fit);
    const side = document.querySelector(".help-side"), current = menu.querySelector("[aria-current]");
    if (wide.matches && current) side.scrollTop = current.offsetTop - side.clientHeight / 2;
  }
  let loading;
  const load = () => loading ||= fetch("/help/search.json").then((r) => {
    if (!r.ok) throw Error(r.status);
    return r.json();
  }).then((rows) => rows.map((row) => ({ ...row, f: [row.h ? "" : row.t, row.h || "", row.k || "", row.x].map(fold) })))
    .catch((error) => { loading = undefined; throw error; });
  const fold = (text) => text.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/[’']/g, "");
  const filler = new Set("a an and are can do does for how i in is it my of on or the to what with you your".split(" "));
  const words = (text) => {
    const all = fold(text).split(/[^a-z0-9_]+/).filter(Boolean), useful = all.filter((word) => !filler.has(word));
    return useful.length ? useful : all;
  };
  const weights = [12, 8, 9, 1];
  const score = (row, terms) => {
    let total = 0;
    for (const term of terms) {
      // Match the start of a word, and forgive a plural or -ing.
      const stem = term.length > 4 ? term.replace(/(?:ing|es|s)$/, "") : term;
      let best = 0;
      row.f.forEach((field, i) => { if ((" " + field.replace(/[^a-z0-9_]+/g, " ")).includes(" " + stem)) best = Math.max(best, weights[i]); });
      if (!best) return 0;
      total += best;
    }
    return total;
  };
  const marked = (node, text, terms) => {
    const at = terms.map((t) => fold(text).indexOf(t)).filter((n) => n >= 0).sort((a, b) => a - b)[0] ?? 0;
    const from = at > 60 ? text.lastIndexOf(" ", at - 40) + 1 : 0;
    const cut = (from ? "… " : "") + text.slice(from, from + 130).trim() + (from + 130 < text.length ? " …" : "");
    for (const bit of cut.split(/(\s+)/)) {
      if (terms.some((t) => fold(bit).replace(/^[^a-z0-9_]+/, "").startsWith(t))) {
        const mark = document.createElement("mark"); mark.textContent = bit; node.append(mark);
      } else node.append(bit);
    }
  };
  let turn = 0;
  const search = async () => {
    const mine = ++turn, query = input.value.trim(), terms = words(query);
    if (!terms.length) { list.hidden = true; list.replaceChildren(); count.textContent = ""; return; }
    let rows;
    try { rows = await load(); }
    catch { if (mine === turn) count.textContent = "Search could not load. Use the article list."; return; }
    if (mine !== turn) return;
    const seen = new Map();
    const hits = rows.map((row, n) => ({ row, n, s: score(row, terms) })).filter((hit) => hit.s)
      .sort((a, b) => b.s - a.s || a.n - b.n)
      .filter(({ row }) => { const n = (seen.get(row.t) || 0) + 1; seen.set(row.t, n); return n <= 2; }).slice(0, 8);
    list.replaceChildren(...hits.map(({ row }) => {
      const item = document.createElement("li"), link = document.createElement("a");
      const title = document.createElement("strong"), text = document.createElement("span");
      link.href = row.u;
      title.textContent = row.h ? `${row.t}: ${row.h}` : row.t;
      marked(text, row.x, terms);
      link.append(title, text); item.append(link);
      return item;
    }));
    list.hidden = !hits.length;
    count.textContent = hits.length ? `${hits.length} result${hits.length === 1 ? "" : "s"}` : `Nothing found for “${query}”. Try one word, such as phone or key.`;
  };
  input.addEventListener("input", search);
  input.addEventListener("focus", () => load().catch(() => {}), { once: true });
  input.form.addEventListener("submit", async (event) => {
    event.preventDefault();
    await search();
    list.querySelector("a")?.click();
  });
  input.form.addEventListener("keydown", (event) => {
    if (event.key === "Escape") { input.value = ""; search(); input.focus(); return; }
    if (!["ArrowDown", "ArrowUp"].includes(event.key) || list.hidden) return;
    event.preventDefault();
    const stops = [input, ...list.querySelectorAll("a")];
    stops[Math.min(stops.length - 1, Math.max(0, stops.indexOf(document.activeElement) + (event.key === "ArrowDown" ? 1 : -1)))].focus();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "/" && !event.ctrlKey && !event.metaKey && !event.altKey && !/^(?:INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) {
      event.preventDefault(); input.focus();
    }
  });
  const asked = new URLSearchParams(location.search).get("q");
  if (asked) { input.value = asked; search(); }
})();
