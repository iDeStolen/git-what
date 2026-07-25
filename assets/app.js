// Git What? -- frontend logic
// Loads data/repos.json and renders a searchable, category-filterable directory.
(function () {
  "use strict";

  var DATA_URL = "data/repos.json";
  var state = { query: "", category: "All", repos: [] };

  var els = {
    search: document.getElementById("search"),
    clear: document.getElementById("clearBtn"),
    cats: document.getElementById("categories"),
    results: document.getElementById("results"),
    empty: document.getElementById("empty"),
    stats: document.getElementById("stats"),
  };

  function tierClass(tier) {
    if (tier && tier.indexOf("Free") === 0) return "free";
    if (tier && tier.indexOf("Paid") === 0) return "paid";
    return "unknown";
  }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtStars(n) {
    if (n >= 1000) return (n / 1000).toFixed(1).replace(/\.0$/, "") + "k";
    return String(n);
  }

  // NOTE: all dynamic values below are routed through esc() before being
  // placed in innerHTML, so this is not user-controlled XSS — the only data
  // source is our own repos.json (trusted, repo-authored). Safe by construction.
  function card(repo) {
    var tClass = tierClass(repo.tier);
    var curatedBadge = repo.curated
      ? '<span class="badge curated">&#9733; Curated</span>' : "";
    var lang = repo.language
      ? '<span class="badge lang">' + esc(repo.language) + "</span>" : "";
    var lic = repo.license && repo.license !== "None"
      ? '<span class="badge lang">' + esc(repo.license) + "</span>" : "";
    var why = repo.why
      ? '<p class="why">' + esc(repo.why) + "</p>" : "";
    return (
      '<article class="card' + (repo.curated ? ' curated-card' : '') + '">' +
        "<h3><a href=\"" + esc(repo.url) + "\" target=\"_blank\" rel=\"noopener\">" +
          esc(repo.name) + "</a></h3>" +
        '<p class="desc">' + esc(repo.description || "No description provided.") + "</p>" +
        why +
        '<div class="meta">' +
          curatedBadge +
          '<span class="badge ' + tClass + '">' + esc(repo.tier) + "</span>" +
          '<span class="badge stars">&#9733; ' + fmtStars(repo.stars) + "</span>" +
          lang + lic +
        "</div>" +
      "</article>"
    );
  }

  function matches(repo) {
    if (state.category !== "All" && repo.category !== state.category) return false;
    var q = state.query.trim().toLowerCase();
    if (!q) return true;
    var hay = [
      repo.name, repo.description, repo.category,
      repo.language, repo.license, (repo.topics || []).join(" "),
    ].join(" ").toLowerCase();
    return hay.indexOf(q) !== -1;
  }

  function render() {
    var list = state.repos.filter(matches);
    els.results.innerHTML = list.map(card).join("");
    els.empty.hidden = list.length !== 0;
    var catLabel = state.category === "All" ? "all categories" : state.category;
    els.stats.textContent =
      list.length + " tool" + (list.length === 1 ? "" : "s") +
      " in " + catLabel +
      (state.query ? ' matching "' + state.query + '"' : "");
  }

  function buildCats() {
    var names = ["All"].concat(Object.keys(state.byCat || {}));
    els.cats.innerHTML = names.map(function (n) {
      var active = n === state.category ? " active" : "";
      return '<button class="cat-btn' + active + '" data-cat="' + esc(n) + '">' +
        esc(n) + "</button>";
    }).join("");
    Array.prototype.forEach.call(els.cats.querySelectorAll(".cat-btn"), function (b) {
      b.addEventListener("click", function () {
        state.category = b.getAttribute("data-cat");
        buildCats();
        render();
      });
    });
  }

  function init() {
    // Load the scraped data AND the human-curated layer, then merge.
    Promise.all([
      fetch(DATA_URL, { cache: "no-store" }).then(function (r) { return r.json(); }),
      fetch("data/curated.json", { cache: "no-store" })
        .then(function (r) { return r.json(); })
        .catch(function () { return { curated: [] }; }),  // curated is optional
    ]).then(function (results) {
      var data = results[0];
      var curated = results[1].curated || [];
      state.byCat = data.categories || {};
      state.repos = [];

      // Make sure every curated entry's category exists in byCat.
      curated.forEach(function (c) {
        if (!state.byCat[c.category]) state.byCat[c.category] = [];
      });

      // Seed scraped repos.
      Object.keys(state.byCat).forEach(function (cat) {
        (state.byCat[cat] || []).forEach(function (r) { state.repos.push(r); });
      });

      // Merge curated picks on top (flagged so the UI can badge them).
      curated.forEach(function (c) {
        var entry = Object.assign({}, c, { curated: true });
        state.byCat[c.category].unshift(entry);
        state.repos.push(entry);
      });

      buildCats();
      render();
    }).catch(function (e) {
      els.results.innerHTML =
        '<p class="empty">Could not load data/repos.json.<br>' +
        "If you opened this file directly (file://), some browsers block local fetch. " +
        'View it on GitHub Pages instead.</p>';
      console.error(e);
    });
  }

  els.search.addEventListener("input", function () {
    state.query = els.search.value;
    render();
  });
  els.clear.addEventListener("click", function () {
    els.search.value = "";
    state.query = "";
    render();
    els.search.focus();
  });

  document.addEventListener("DOMContentLoaded", init);
})();
