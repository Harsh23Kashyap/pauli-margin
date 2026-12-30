"use strict";
const $ = (id) => document.getElementById(id),
  esc = (s) =>
    String(s).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
const names = {
  paper_budget: "Paper bound minimizer",
  paper_fixed: "Paper fixed depth",
  paper_relative: "Paper relative check",
  older_budget: "Older bound minimizer",
  older_fixed: "Older fixed depth",
  older_relative: "Older relative check",
  ordinary_budget: "Ordinary bound control",
  no_refocusing: "Unchanged U",
  empty_control: "Empty identity",
};
const store = {
  get(k) {
    try {
      return localStorage.getItem("pauli-margin-" + k);
    } catch {
      return null;
    }
  },
  set(k, v) {
    try {
      localStorage.setItem("pauli-margin-" + k, v);
      return true;
    } catch {
      return false;
    }
  },
  remove(k) {
    try {
      localStorage.removeItem("pauli-margin-" + k);
      return true;
    } catch {
      return false;
    }
  },
};
let index,
  current,
  policy = "paper_budget",
  curve = [],
  step = 0,
  mode = "practical",
  timer = null,
  undoClear = null,
  pending = null,
  request = 0;
const cache = new Map();
function logDecimal(value) {
  const s = String(value).toLowerCase().replace(/^\+/, ""),
    parts = s.split("e"),
    a = parts[0],
    dot = a.includes(".") ? a.indexOf(".") : a.length,
    digits = a.replace(".", ""),
    first = digits.search(/[1-9]/);
  if (first < 0) return -Infinity;
  const lead = digits.slice(first, first + 15),
    coefficient = Number(lead) / 10 ** (lead.length - 1);
  return Math.log10(coefficient) + dot - first - 1 + Number(parts[1] || 0);
}
function sci(value) {
  const log = logDecimal(value);
  if (!Number.isFinite(log)) return "0";
  let exponent = Math.floor(log),
    coefficient = 10 ** (log - exponent);
  if (coefficient >= 9.9995) {
    coefficient = 1;
    exponent++;
  }
  return coefficient.toFixed(3) + "e" + (exponent >= 0 ? "+" : "") + exponent;
}
function observed(row) {
  return row.id === "empty-control"
    ? "0 (empty identity)"
    : row.observed_below_floor
      ? "≤ 1.000e−12"
      : sci(row.observed_error);
}
function selected() {
  return current.candidates.find((c) => c.id === current.selected[policy]);
}
function inspected() {
  return curve[step];
}
function stop() {
  if (timer) clearInterval(timer);
  timer = null;
  $("play").textContent = "Play depths";
}
function syncTheme() {
  const dark = document.body.classList.contains("dark");
  $("theme").setAttribute("aria-pressed", String(dark));
}
document.body.classList.toggle("dark", store.get("theme") === "dark");
syncTheme();
$("theme").addEventListener("click", () => {
  const dark = document.body.classList.toggle("dark");
  store.set("theme", dark ? "dark" : "light");
  syncTheme();
});
let scale = 1;
const savedScale = Number(store.get("text-scale") || 1);
if (Number.isFinite(savedScale)) scale = Math.min(2, Math.max(0.8, savedScale));
function applyScale() {
  document.documentElement.style.setProperty("--font-scale", String(scale));
  document.documentElement.dataset.largeText = String(scale >= 1.5);
  $("font-label").textContent = Math.round(scale * 100) + "%";
}
function changeScale(delta) {
  scale = Math.min(2, Math.max(0.8, +(scale + delta).toFixed(1)));
  applyScale();
  store.set("text-scale", String(scale));
}
$("smaller").addEventListener("click", () => changeScale(-0.1));
$("larger").addEventListener("click", () => changeScale(0.1));
applyScale();
async function checkedJSON(asset, expected) {
  const r = await fetch(asset, { cache: "no-store" });
  if (!r.ok) throw Error("Evidence unavailable");
  const b = await r.arrayBuffer(),
    hash = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", b)))
      .map((x) => x.toString(16).padStart(2, "0"))
      .join("");
  if (hash !== expected) throw Error("Evidence checksum mismatch");
  return JSON.parse(new TextDecoder().decode(b));
}
function filterCases() {
  const q = $("case-filter").value.trim().toLowerCase(),
    rows = index.catalog.filter((c) =>
      (c.dataset + " " + c.id + " " + c.direction.join(","))
        .toLowerCase()
        .includes(q),
    );
  $("case-select").innerHTML = rows
    .map(
      (c) =>
        `<option value="${esc(c.id)}">${c.dataset === "original" ? "Original" : "Follow-up"} · ${esc(c.id)}</option>`,
    )
    .join("");
  if (current && rows.some((c) => c.id === current.case.id))
    $("case-select").value = current.case.id;
  $("case-select").disabled = rows.length === 0;
  $("filter-status").textContent = rows.length
    ? rows.length + " matching scenarios"
    : "No matching scenarios. Clear the filter to restore the list.";
}
function seed() {
  const d = current.case.direction,
    n = Math.hypot(...d),
    v = d.map((x) => x / n),
    origin = [115, 100],
    point = [
      origin[0] + v[0] * 65 - v[1] * 40,
      origin[1] + v[1] * 25 - v[2] * 65,
    ];
  $("seed-diagram").innerHTML =
    `<svg viewBox="0 0 230 180" role="img" aria-label="Input rotation direction [${esc(d.join(", "))}], projected onto the Pauli axes"><line x1="35" y1="100" x2="200" y2="100" class="seed-axis"/><line x1="55" y1="140" x2="175" y2="60" class="seed-axis"/><line x1="115" y1="165" x2="115" y2="20" class="seed-axis"/><path d="M115 100 L${point[0]} ${point[1]}" class="seed-arrow"/><circle cx="${point[0]}" cy="${point[1]}" r="4" class="seed-arrow"/><text x="203" y="104" class="seed-label">X</text><text x="177" y="58" class="seed-label">Y</text><text x="120" y="22" class="seed-label">Z</text></svg>`;
  $("seed-label").textContent =
    "Input rotation direction: [" +
    d.join(", ") +
    "]. The diagram projects it onto the Pauli axes.";
}
function loadNote() {
  const k = current.case.id + "-" + policy;
  $("note").value = store.get("note-" + k) || "";
  undoClear = null;
  $("undo-clear").disabled = true;
  $("note-status").textContent = "Nothing is sent. Notes stay in this browser.";
}
function choosePolicy(value) {
  stop();
  policy = value;
  store.set("last-policy", policy);
  const row = selected();
  curve =
    policy === "empty_control" || policy === "no_refocusing"
      ? [row]
      : current.candidates
          .filter((c) => c.family === row.family && c.axis === row.axis)
          .sort((a, b) => a.depth - b.depth);
  step = Math.max(
    0,
    curve.findIndex((c) => c.id === row.id),
  );
  for (const b of $("policy-buttons").querySelectorAll("button"))
    b.setAttribute("aria-pressed", String(b.dataset.policy === policy));
  $("gate-count").textContent = String(row.length);
  $("residual").textContent = observed(row);
  $("bound").textContent = sci(row.bound_upper);
  $("policy-note").textContent =
    policy === "empty_control"
      ? "Empty identity is the trivial zero-gate, zero-residual control. It creates no nontrivial stick and is not a compiler."
      : policy === "ordinary_budget"
        ? "This is the same standard telescoping-budget rule as the paper bound minimizer. Their choices tie exactly."
        : policy.includes("relative")
          ? "This rule selects the smallest ideal scale among words meeting the conditional 25% relative-distortion check. It may retain U without cancellation."
          : policy === "no_refocusing"
            ? "The unchanged input U is retained; there are no added Pauli gates."
            : "Selection uses ideal enclosures and the assumed gate bound, without seeing the coherent error direction. A smaller upper bound does not guarantee a smaller actual residual.";
  $("margin-status").textContent =
    row.id === "empty-control"
      ? "No: this control is identity itself, not a nontrivial rotation."
      : row.quarter_relative_eligible
        ? "The conditional 25% check passes for this word. This does not establish the full PauliStick or aiming accuracy."
        : "The bound cannot establish the 25% relative check. Coherent cancellation may still make the simulated word accurate; this is not proof of failure.";
  seed();
  loadNote();
  renderPlot();
}
function renderPlot() {
  const chosen = selected(),
    stage = inspected();
  $("practical").setAttribute("aria-pressed", String(mode === "practical"));
  $("ideal").setAttribute("aria-pressed", String(mode === "ideal"));
  $("curve-label").textContent =
    chosen.family === "empty"
      ? "Empty identity control."
      : chosen.family +
        " family · axis/order " +
        chosen.axis +
        (curve.length === 1
          ? " · one saved level."
          : " · five saved budgets, with selected and inspected levels distinguished.");
  if (chosen.family === "empty") {
    $("plot").innerHTML =
      "<p>The empty word has zero gates and exact identity. A logarithmic depth curve is not defined.</p>";
    $("chart-caption").textContent =
      "This control shows why distance to identity alone is not a full compilation objective.";
  } else {
    const xs = curve.map((c) => Math.log2(Math.max(1, c.length))),
      maxX = Math.max(...xs, 1);
    const idealLogs = curve.map((c) => logDecimal(c.ideal_interval[1])),
      finite = idealLogs.filter(Number.isFinite),
      low =
        mode === "practical"
          ? -12
          : Math.min(-1, Math.floor(Math.min(...finite, -1)) - 1),
      high =
        mode === "practical"
          ? 1
          : Math.max(0, Math.ceil(Math.max(...finite, -1)) + 1),
      x = (v) => 70 + (v / maxX) * 650,
      y = (v) =>
        270 - ((Math.max(low, Math.min(high, v)) - low) / (high - low)) * 220;
    let svg =
      '<svg viewBox="0 0 800 335" role="img" aria-label="Saved gate budgets and residual scales; logarithmic axes"><title>Ideal, simulated and bound scales by literal gate budget</title>';
    for (let i = 0; i <= 4; i++) {
      const log = low + ((high - low) * i) / 4;
      svg += `<line x1="70" y1="${y(log)}" x2="720" y2="${y(log)}" class="grid-line"/><text x="58" y="${y(log) + 4}" text-anchor="end" class="chart-text">10^${log.toFixed(Number.isInteger(log) ? 0 : 1)}</text>`;
    }
    for (let i = 0; i < curve.length; i++)
      svg += `<text x="${x(xs[i])}" y="297" text-anchor="middle" class="chart-text">${curve[i].length}</text>`;
    const points = (logs) =>
      logs.map((v, i) => `${x(xs[i])},${y(v)}`).join(" ");
    svg += `<polyline points="${points(idealLogs)}" class="series-ideal"/>`;
    if (mode === "practical") {
      svg += `<polyline points="${points(curve.map((c) => Math.log10(Math.max(1e-12, c.observed_error))))}" class="series-observed"/><polyline points="${points(curve.map((c) => logDecimal(c.bound_upper)))}" class="series-bound"/>`;
    }
    for (let i = 0; i < curve.length; i++) {
      const yy = y(
        mode === "practical"
          ? Math.log10(Math.max(1e-12, curve[i].observed_error))
          : idealLogs[i],
      );
      if (curve[i].id === chosen.id)
        svg += `<rect x="${x(xs[i]) - 8}" y="${yy - 8}" width="16" height="16" class="policy-marker"/>`;
      svg += `<circle cx="${x(xs[i])}" cy="${yy}" r="${i === step ? 5 : 3}" class="depth-dot${i === step ? " current" : ""}"/>`;
    }
    svg +=
      '<text x="70" y="24" class="chart-text">Residual / bound (log scale)</text><text x="720" y="326" text-anchor="end" class="chart-text">Primitive gates (log scale)</text></svg>';
    $("plot").innerHTML = svg;
    $("chart-caption").textContent =
      mode === "practical"
        ? "Solid: simulated residual. Dotted: ideal upper. Dashed: conditional bound. Values below 10⁻¹² sit at the plot floor; full intervals remain below. Square: policy choice. Filled dot: inspected depth."
        : "Dotted: ideal upper enclosure, on its own scale. Exact zero or values below the drawn range sit at the bottom; full saved intervals remain below. This is not a measured residual. Square: policy choice; filled dot: inspection.";
  }
  $("step-status").textContent =
    `Inspecting ${stage.id} · ${stage.length} gates. Policy chooses ${chosen.id} · ${chosen.length} gates. Saved levels, not live quantum execution.`;
  $("candidate-body").innerHTML = curve
    .map(
      (c, i) =>
        `<tr${i === step ? ' class="current"' : ""}><td>${c.depth}</td><td>${c.length}</td><td>${sci(c.ideal_interval[1])}</td><td>${observed(c)}</td><td>${sci(c.bound_upper)}</td><td>${c.quarter_relative_eligible ? "Pass" : "Not established"}</td></tr>`,
    )
    .join("");
  $("inspected-label").textContent =
    stage.id +
    " · " +
    stage.length +
    " symbols · " +
    stage.paulis +
    " Pauli gates.";
  $("word").value = index.words[stage.id];
  $("exact-interval").innerHTML =
    `<dt>Ideal residual lower</dt><dd>${esc(stage.ideal_interval[0])}</dd><dt>Ideal residual upper</dt><dd>${esc(stage.ideal_interval[1])}</dd><dt>Pauli contribution upper</dt><dd>${esc(stage.noise_upper)}</dd><dt>Observed distortion from the ideal word</dt><dd>${stage.observed_distortion < 1e-12 ? "≤ 1e−12 (numerical comparison floor)" : sci(stage.observed_distortion)}</dd>`;
  $("source-ref").textContent =
    `${current.source_file} · ${current.case.id} · ${stage.id} · Equation 2 / Fact 3.6, older f-word control · freeze ${current.dataset === "original" ? "97cee41" : "305eb14 (post-primary follow-up)"}`;
  $("play").disabled = curve.length <= 1 || step === curve.length - 1;
  $("next-step").disabled = step === curve.length - 1;
  $("reset-step").disabled = step === 0;
}
async function chooseCase(id) {
  const token = ++request;
  stop();
  pending = id;
  $("desk").hidden = true;
  $("load-error").hidden = true;
  $("data-status").textContent = "Checking selected scenario…";
  try {
    const entry = index.catalog.find((c) => c.id === id);
    if (!entry) throw Error("Missing scenario");
    const value =
      cache.get(id) || (await checkedJSON(entry.asset, entry.sha256));
    if (token !== request) return;
    if (value.case.id !== id || value.candidates.length !== 46)
      throw Error("Incomplete case");
    cache.set(id, value);
    current = value;
    store.set("last-case", id);
    $("case-select").value = id;
    $("dataset-label").textContent =
      current.dataset === "symmetric"
        ? "Symmetric follow-up · registered after the primary result"
        : current.case.primary
          ? "Original study · primary error parameter"
          : "Original study · secondary error parameter";
    $("case-title").textContent =
      current.dataset === "symmetric"
        ? "Symmetric seed"
        : "Direction [" + current.case.direction.join(", ") + "]";
    $("case-id").textContent = id;
    $("case-description").textContent =
      `Vector radius 1/${current.case.radius_denominator} · δ = ${current.case.delta} · ${current.case.profile.replaceAll("_", " ")} coherent errors. Authored simulation; exact U, bounded imperfect Paulis.`;
    $("desk").hidden = false;
    $("data-status").textContent =
      "336 saved scenarios / selected evidence verified";
    choosePolicy(policy);
  } catch {
    if (token !== request) return;
    $("desk").hidden = true;
    $("load-error").hidden = false;
    $("data-status").textContent = "Selected evidence unavailable";
  }
}
function record() {
  return {
    project: "Pauli Margin",
    case: current.case,
    dataset: current.dataset,
    policy,
    policy_label: names[policy],
    policy_choice: selected(),
    inspected: inspected(),
    literal_word: index.words[inspected().id],
    chart_mode: mode,
    note: $("note").value,
    source_file: current.source_file,
    freeze: current.dataset === "original" ? "97cee41" : "305eb14",
    limits: [
      "Results come from authored coherent-error simulations.",
      "Primary result: 27 lower and 45 higher residuals under the shorter rule. The ordinary control ties.",
      "The symmetric follow-up was registered after the primary study and is reported separately.",
      "The conditional bound assumes exact U and unitary Pauli errors no greater than 2δ.",
      "Passing the 25% check does not establish the full PauliStick or aiming accuracy.",
      "Empty identity is a trivial control. The full compiler, hardware and asymptotic analysis are outside this study.",
      "Simulated residuals under 1e−12 are censored. The bound check allows 1e−10 product roundoff.",
    ],
  };
}
function memo() {
  const r = record();
  return `Pauli Margin — word review\nCase: ${r.case.id}\nDataset: ${r.dataset}\nPolicy: ${r.policy_label}\nChosen: ${r.policy_choice.id}, ${r.policy_choice.length} gates\nInspected: ${r.inspected.id}, ${r.inspected.length} gates\nSimulated residual: ${observed(r.inspected)}\nConditional bound: ${r.inspected.bound_upper}\nIdeal interval: [${r.inspected.ideal_interval.join(", ")}]\n25% relative check: ${r.inspected.quarter_relative_eligible}\n\nInspected literal word (${r.literal_word.length} symbols):\n${r.literal_word || "(empty identity)"}\n\nMy note:\n${r.note}\n\nSource: ${r.source_file} · ${r.case.id} · freeze ${r.freeze}\n\nLimits:\n${r.limits.map((x) => "- " + x).join("\n")}\n`;
}
function download(ext, body, type) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([body], { type }));
  a.download = `pauli-review-${current.case.id}-${policy}.${ext}`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
$("case-filter").addEventListener("input", filterCases);
$("clear-filter").addEventListener("click", () => {
  $("case-filter").value = "";
  filterCases();
});
$("case-select").addEventListener("change", () =>
  chooseCase($("case-select").value),
);
$("next-step").addEventListener("click", () => {
  stop();
  step = Math.min(step + 1, curve.length - 1);
  renderPlot();
});
$("reset-step").addEventListener("click", () => {
  stop();
  step = 0;
  renderPlot();
});
$("play").addEventListener("click", () => {
  if (timer) {
    stop();
    return;
  }
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
    $("step-status").textContent =
      "Reduced motion: use Next depth for a static step.";
    return;
  }
  $("play").textContent = "Stop playback";
  timer = setInterval(() => {
    step = Math.min(step + 1, curve.length - 1);
    renderPlot();
    if (step === curve.length - 1) stop();
  }, 700);
});
$("practical").addEventListener("click", () => {
  stop();
  mode = "practical";
  renderPlot();
});
$("ideal").addEventListener("click", () => {
  stop();
  mode = "ideal";
  renderPlot();
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
matchMedia("(prefers-reduced-motion: reduce)").addEventListener("change", stop);
new IntersectionObserver((e) => {
  if (!e[0].isIntersecting) stop();
}).observe($("plot"));
$("copy-word").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText($("word").value);
    $("copy-status").textContent = "Copied the inspected literal word.";
  } catch {
    $("copy-status").textContent =
      "Clipboard unavailable. Select the word or export the review.";
  }
});
$("save").addEventListener("click", () => {
  $("note-status").textContent = store.set(
    "note-" + current.case.id + "-" + policy,
    $("note").value,
  )
    ? "Saved locally. Nothing was sent."
    : "Browser storage unavailable; export to keep the note.";
});
$("clear").addEventListener("click", () => {
  const key = "note-" + current.case.id + "-" + policy;
  undoClear = { key, value: store.get(key), draft: $("note").value };
  const ok = store.remove(key);
  $("note").value = "";
  $("undo-clear").disabled = false;
  $("note-status").textContent = ok
    ? "Cleared this note. Undo is available."
    : "Could not clear browser storage; draft cleared. Export or undo.";
});
$("undo-clear").addEventListener("click", () => {
  if (!undoClear) return;
  $("note").value = undoClear.draft;
  if (undoClear.value !== null) store.set(undoClear.key, undoClear.value);
  undoClear = null;
  $("undo-clear").disabled = true;
  $("note-status").textContent = "Restored the previous note.";
});
$("export").addEventListener("click", () =>
  download("txt", memo(), "text/plain"),
);
$("export-json").addEventListener("click", () =>
  download("json", JSON.stringify(record(), null, 2), "application/json"),
);
$("export-html").addEventListener("click", () =>
  download(
    "html",
    '<!doctype html><html lang="en"><meta charset="utf-8"><title>Pauli word review</title><body><h1>Pauli word review</h1><pre style="white-space:pre-wrap;max-width:85ch">' +
      esc(memo()) +
      "</pre></body></html>",
    "text/html",
  ),
);
async function load() {
  stop();
  $("app").hidden = true;
  $("load-error").hidden = true;
  $("data-status").textContent = "Checking saved evidence…";
  try {
    index = await checkedJSON(
      "study.json",
      document.querySelector('meta[name="study-sha256"]').content,
    );
    if (index.catalog.length !== 336 || Object.keys(index.words).length !== 46)
      throw Error("Incomplete catalogue");
    policy = Object.hasOwn(names, store.get("last-policy"))
      ? store.get("last-policy")
      : "paper_budget";
    $("policy-buttons").innerHTML = Object.entries(names)
      .map(
        ([id, name]) =>
          `<button data-policy="${id}" aria-pressed="false">${name}</button>`,
      )
      .join("");
    for (const b of $("policy-buttons").querySelectorAll("button"))
      b.addEventListener("click", () => choosePolicy(b.dataset.policy));
    filterCases();
    $("app").hidden = false;
    const last = store.get("last-case"),
      id = index.catalog.some((c) => c.id === last)
        ? last
        : "d00-r32-e0.0001-hashed";
    await chooseCase(id);
  } catch {
    $("app").hidden = true;
    $("load-error").hidden = false;
    $("data-status").textContent = "Evidence unavailable";
  }
}
$("retry").addEventListener("click", () => {
  if (index && pending) {
    cache.delete(pending);
    chooseCase(pending);
  } else load();
});
load();
