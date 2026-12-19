"use strict";
const $ = (id) => document.getElementById(id);
const form = $("form");
const fields = ["a", "b", "m", "n"].map($);
const examples = {
  awal: [0, 1, "", ""],
  besar: [107, 1684, 700, 700],
  identik: [2123, 2275, 25, 25],
  sebagian: [1962, 2615, 25, 25],
  terpisah: [107, 686, 25, 25],
};
const fmt = (n, d = 3) =>
  n.toLocaleString("id-ID", {
    minimumFractionDigits: d,
    maximumFractionDigits: d,
  });
function message(text) {
  $("error").hidden = true;
  $("result").hidden = true;
  $("status").className = "";
  $("status").textContent = text;
  $("size").textContent = "";
}
function display(h) {
  const l = h.panjang_lcs;
  $("size").textContent = `Akun ${h.id_a} dan ${h.id_b} · ${h.m} × ${h.n} ID`;
  $("onlyA").textContent = h.m - l;
  $("onlyB").textContent = h.n - l;
  $("lcs").textContent = l;
  $("sets").setAttribute(
    "aria-label",
    `Hanya A: ${h.m - l}. Teman bersama: ${l}. Hanya B: ${h.n - l}. Diagram tidak berskala.`,
  );
  $("score").textContent = fmt(h.skor_persen, 2) + "%";
  $("formula").textContent = `2 × ${l} / (${h.m} + ${h.n})`;
  const times = h.waktu_us;
  const max = Math.max(...Object.values(times));
  const min = Math.min(...Object.values(times));
  for (const key of ["iteratif", "rekursif"]) {
    const tr = $(key);
    const val = times[key];
    tr.hidden = !Number.isFinite(val);
    if (!tr.hidden) {
      tr.lastElementChild.textContent = fmt(val);
      tr.querySelector("span").style.width = `${max ? (100 * val) / max : 0}%`;
    }
  }
  const faster = times.iteratif < times.rekursif ? "iteratif" : "rekursif";
  let verdict = `Panjang LCS: ${l} dari ${Math.min(h.m, h.n)} ID pada daftar yang lebih pendek.`;
  if (Object.keys(times).length === 2) {
    verdict =
      max === min
        ? "Median kedua metode sama."
        : `Median ${faster} lebih singkat ${fmt(max - min)} µs pada uji ini.`;
  }
  $("insight").textContent = verdict;
  $("method").textContent =
    `Go time.Since · ${h.ulangan} pengukuran per metode setelah 3 pemanasan.`;
  $("status").className = "done";
  $("status").textContent = `${l} teman bersama. ${verdict}`;
  $("result").hidden = false;
}
async function calculate() {
  if ($("run").disabled || !form.reportValidity()) return;
  const payload = Object.fromEntries(
    fields.map((el) => [el.name, el.value === "" ? null : el.valueAsNumber]),
  );
  payload.mode = form.elements.mode.value;
  message("Mengukur waktu eksekusi…");
  const controls = Array.from(form.elements);
  controls.forEach((el) => (el.disabled = true));
  $("run").textContent = "Mengukur…";
  try {
    const response = await fetch("/api/bandingkan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const h = await response.json();
    if (response.ok) display(h);
    else {
      message("Periksa kembali masukan.");
      $("error").textContent = h.error;
      $("error").hidden = false;
    }
  } catch {
    message(
      "Server Go tidak merespons. Jalankan kembali server, lalu coba lagi.",
    );
  } finally {
    controls.forEach((el) => (el.disabled = false));
    $("run").textContent = "Hitung LCS";
  }
}
form.addEventListener("submit", (e) => {
  e.preventDefault();
  calculate();
});
form.addEventListener("input", (e) => {
  if (fields.includes(e.target)) $("contoh").value = "sendiri";
  message("Tekan Hitung LCS untuk menguji pengaturan baru.");
});
$("contoh").addEventListener("change", () => {
  const values = examples[$("contoh").value];
  fields.forEach((f, i) => (f.value = values ? values[i] : ""));
  if (values) calculate();
  else fields[0].focus();
});
let series = [];
function plot() {
  if (!series.length || $("benchmark").hidden) return;
  const w = Math.max(246, $("plot").clientWidth),
    h = w < 440 ? 258 : 346;
  const x = (n) => 28 + ((w - 48) * n) / 700,
    y = (t) => h - 32 - ((h - 60) * t) / 7;
  const svg = [
    `<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Grafik median waktu per ukuran. Nilai lengkap tersedia di tabel." viewBox="0 0 ${w} ${h}" font-size="13" fill="#50666a">`,
  ];
  for (let i = 0; i <= 7; i++)
    svg.push(
      `<line x1="28" y1="${y(i)}" x2="${w - 20}" y2="${y(i)}" stroke="#d7e1dd"/><text x="15" y="${y(i) + 4}" text-anchor="end">${i}</text>`,
    );
  for (const [n] of series) {
    if ((w < 450 && [100, 300, 500].includes(n)) || (w < 600 && n === 50))
      continue;
    svg.push(`<text x="${x(n)}" y="${h - 9}" text-anchor="middle">${n}</text>`);
  }
  for (const j of [2, 1]) {
    const color = j === 1 ? "#007465" : "#bf4828";
    const points = series.map((r) => [x(r[0]), y(r[j])]);
    svg.push(
      `<polyline fill="none" stroke="${color}" stroke-width="3" ${j === 2 ? 'stroke-dasharray="7 4"' : ""} points="${points.join(" ")}"/>`,
    );
    for (const [px, py] of points)
      svg.push(
        j === 1
          ? `<circle fill="${color}" cx="${px}" cy="${py}" r="4"/>`
          : `<rect fill="${color}" x="${px - 3.5}" y="${py - 3.5}" width="7" height="7"/>`,
      );
  }
  $("plot").innerHTML = svg.join("") + "</svg>";
}
async function benchmark() {
  if (series.length) {
    plot();
    return;
  }
  try {
    const res = await fetch("/benchmark.csv");
    if (!res.ok) throw Error();
    const data = (await res.text())
      .trim()
      .split(/\r?\n/)
      .slice(1)
      .map((line) => line.split(",").map(Number));
    const selected = data
      .filter((r) => r[0] === 107 && r[1] === 1684)
      .map((r) => [r[2], r[5] / 1000, r[6] / 1000]);
    if (
      selected.length !== 8 ||
      selected.some((r) => !r.every(Number.isFinite))
    )
      throw Error();
    series = selected;
    document.querySelector(".data tbody").innerHTML = series
      .map(
        ([n, i, r]) =>
          `<tr><th scope="row">${n}</th><td>${fmt(i)}</td><td>${fmt(r)}</td></tr>`,
      )
      .join("");
    const [n, i, r] = series.at(-1);
    $("finding").textContent =
      `Pada ${n} ID per daftar, median waktu rekursif ${fmt(r / i, 2)} kali waktu iteratif.`;
    $("load").hidden = true;
    $("archive").hidden = false;
    plot();
  } catch {
    $("load").textContent =
      "Data benchmark tidak tersedia. Periksa berkas benchmark.csv dan muat ulang halaman.";
  }
}
function showPage() {
  const archive =
    location.hash === "#benchmark" ||
    (location.hash === "#main" && !$("benchmark").hidden);
  $("uji").hidden = archive;
  $("benchmark").hidden = !archive;
  document.querySelectorAll("nav a").forEach((a) => {
    if (a.hash === (archive ? "#benchmark" : "#uji"))
      a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  });
  if (archive) benchmark();
  if (location.hash !== "#main") window.scrollTo(0, 0);
}
window.addEventListener("hashchange", showPage);
new ResizeObserver(plot).observe($("plot"));
showPage();
calculate();
