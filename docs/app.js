"use strict";
const $ = (id) => document.getElementById(id);
const brl = (v, d = 2) => "R$ " + v.toFixed(d).replace(".", ",");
const fmtDate = (iso) => iso.split("-").reverse().join("/");
const shortDate = (iso) => iso.slice(8, 10) + "/" + iso.slice(5, 7);

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

const state = { latest: null, history: [], city: null, fuel: "gasolina_comum", weeks: 52 };

/** Variação semanal formatada: seta, R$ e %. */
function changeText(ch) {
  if (!ch) return { text: "sem semana anterior", cls: "flat" };
  const sign = ch.delta > 0 ? "+" : "";
  const arrow = ch.delta > 0 ? "▲" : ch.delta < 0 ? "▼" : "■";
  const cls = ch.delta > 0 ? "up" : ch.delta < 0 ? "down" : "flat";
  const unit = ch.delta.toFixed(2).replace(".", ",");
  return { text: `${arrow} ${sign}${unit} (${sign}${ch.pct.toFixed(1).replace(".", ",")}%) vs semana anterior`, cls };
}

function card(label, value, subText, subCls) {
  const c = el("div", "card");
  c.append(el("small", "", label), el("b", "", value), el("span", "sub " + (subCls || ""), subText));
  return c;
}

function renderCards() {
  const { latest, city, fuel } = state;
  const c = latest.cities[city];
  const cs = c.summary[fuel];
  const ss = latest.state.summary[fuel];
  const box = $("cards");
  box.replaceChildren();
  if (!cs || !ss) {
    box.append(card("Sem dados", "–", "ANP não pesquisou este combustível aqui", "flat"));
    return;
  }
  const cc = changeText(c.change[fuel]);
  const sc = changeText(latest.state.change[fuel]);
  const diff = ((cs.avg - ss.avg) / ss.avg) * 100;
  const diffTxt = Math.abs(diff) < 0.05 ? "igual à média de RO" : `${Math.abs(diff).toFixed(1).replace(".", ",")}% ${diff > 0 ? "acima" : "abaixo"} da média de RO`;
  box.append(
    card(`Média em ${c.name}`, brl(cs.avg), cc.text, cc.cls),
    card("Média em Rondônia", brl(ss.avg), sc.text, sc.cls),
    card("Cidade x estado", (diff > 0 ? "+" : "") + diff.toFixed(1).replace(".", ",") + "%", diffTxt, diff > 0.05 ? "up" : diff < -0.05 ? "down" : "flat"),
    card("Faixa na cidade", `${brl(cs.min)} – ${brl(cs.max)}`, `${cs.n} postos pesquisados`, "flat"),
  );
}

function renderStations() {
  const { latest, city, fuel } = state;
  const c = latest.cities[city];
  const list = c.stations
    .filter((s) => s.prices[fuel])
    .sort((a, b) => a.prices[fuel].price - b.prices[fuel].price || a.name.localeCompare(b.name));
  const ol = $("stations");
  ol.replaceChildren();
  $("rank-hint").textContent = list.length
    ? `${list.length} postos com ${latest.products[fuel].toLowerCase()} em ${c.name}, do mais barato ao mais caro. Semana pesquisada: ${fmtDate(latest.week.start)} a ${fmtDate(latest.week.end)}; cada posto mostra a data da sua coleta.`
    : "Nenhum posto com este combustível na pesquisa desta semana.";
  list.forEach((s, i) => {
    const p = s.prices[fuel];
    const li = el("li", "st");
    const mid = el("div");
    const place = [s.address, s.neighborhood].filter(Boolean).join(" · ");
    mid.append(el("h3", "", s.name), el("span", "brand", s.brand), el("p", "", place));
    const price = el("div", "price", brl(p.price));
    price.append(el("small", "", "coleta " + (p.date ? shortDate(p.date) : "–")));
    li.append(el("div", "pos", String(i + 1)), mid, price);
    ol.append(li);
  });
}

/** Séries do gráfico: [{end, v}] para o estado e para a cidade. */
function series() {
  const { history, city, fuel, weeks } = state;
  const ws = history.slice(-weeks);
  const pick = (get) => ws.map((w) => ({ end: w.end, v: get(w) })).filter((p) => p.v != null);
  return {
    state: pick((w) => w.state[fuel]?.avg),
    city: pick((w) => w.cities[city]?.[fuel]?.avg),
  };
}

function renderChart() {
  const s = series();
  const box = $("chart");
  box.replaceChildren();
  $("lg-city").textContent = state.latest.cities[state.city].name;
  const all = [...s.state, ...s.city];
  if (all.length < 2) {
    box.append(el("p", "hint", "Sem histórico suficiente para este combustível."));
    return;
  }
  const W = 640, H = 300, L = 52, R = 12, T = 12, B = 28;
  const t = (d) => Date.parse(d + "T00:00:00Z");
  const t0 = Math.min(...all.map((p) => t(p.end))), t1 = Math.max(...all.map((p) => t(p.end)));
  let lo = Math.min(...all.map((p) => p.v)), hi = Math.max(...all.map((p) => p.v));
  const pad = (hi - lo) * 0.1 || 0.1;
  lo -= pad; hi += pad;
  const x = (d) => L + ((t(d) - t0) / (t1 - t0 || 1)) * (W - L - R);
  const y = (v) => T + (1 - (v - lo) / (hi - lo)) * (H - T - B);
  const NS = "http://www.w3.org/2000/svg";
  const mk = (n, a, txt) => {
    const e = document.createElementNS(NS, n);
    for (const k in a) e.setAttribute(k, a[k]);
    if (txt !== undefined) e.textContent = txt;
    return e;
  };
  const svg = mk("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Gráfico de preço médio semanal" });
  for (let i = 0; i <= 4; i++) {
    const v = lo + ((hi - lo) * i) / 4;
    svg.append(mk("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), stroke: "#1f2a44" }));
    svg.append(mk("text", { x: L - 6, y: y(v) + 4, fill: "#8d9ab5", "font-size": 11, "text-anchor": "end", "font-family": "JetBrains Mono" }, v.toFixed(2).replace(".", ",")));
  }
  for (let i = 0; i <= 3; i++) {
    const d = new Date(t0 + ((t1 - t0) * i) / 3).toISOString().slice(0, 10);
    svg.append(mk("text", { x: L + ((W - L - R) * i) / 3, y: H - 8, fill: "#8d9ab5", "font-size": 11, "text-anchor": i === 0 ? "start" : i === 3 ? "end" : "middle", "font-family": "JetBrains Mono" }, `${d.slice(5, 7)}/${d.slice(0, 4)}`));
  }
  const line = (pts, color) => svg.append(mk("polyline", { points: pts.map((p) => `${x(p.end).toFixed(1)},${y(p.v).toFixed(1)}`).join(" "), fill: "none", stroke: color, "stroke-width": 2.2, "stroke-linejoin": "round" }));
  line(s.state, "#a78bfa");
  line(s.city, "#2dd4bf");
  const cursor = mk("line", { y1: T, y2: H - B, stroke: "#8d9ab5", "stroke-dasharray": "3 3", visibility: "hidden" });
  svg.append(cursor);
  const tip = el("div", "tip");
  tip.hidden = true;
  box.append(svg, tip);

  const base = s.city.length ? s.city : s.state;
  const move = (ev) => {
    const r = svg.getBoundingClientRect();
    const px = ((ev.clientX - r.left) / r.width) * W;
    let best = base[0];
    for (const p of base) if (Math.abs(x(p.end) - px) < Math.abs(x(best.end) - px)) best = p;
    const sv = s.state.find((p) => p.end === best.end);
    const cv = s.city.find((p) => p.end === best.end);
    cursor.setAttribute("x1", x(best.end)); cursor.setAttribute("x2", x(best.end)); cursor.setAttribute("visibility", "visible");
    tip.hidden = false;
    tip.textContent = `semana até ${fmtDate(best.end)} · ${cv ? state.latest.cities[state.city].name + " " + brl(cv.v) : ""}${cv && sv ? " · " : ""}${sv ? "RO " + brl(sv.v) : ""}`;
    const left = Math.min(Math.max((x(best.end) / W) * r.width - 90, 0), r.width - tip.offsetWidth);
    tip.style.left = left + "px";
    tip.style.top = "6px";
  };
  svg.addEventListener("pointermove", move);
  svg.addEventListener("pointerdown", move);
  svg.addEventListener("pointerleave", () => { tip.hidden = true; cursor.setAttribute("visibility", "hidden"); });
}

/** Regra dos 70%: etanol compensa se etanol/gasolina <= 0,70. */
function verdictFor(gas, eth) {
  if (!(gas > 0) || !(eth > 0)) return null;
  const ratio = eth / gas;
  return { ratio, ethanol: ratio <= 0.7 };
}

function renderCalc() {
  const v = verdictFor(parseFloat($("c-gas").value), parseFloat($("c-eth").value));
  const out = $("verdict");
  if (!v) { out.textContent = "Informe os dois preços."; out.className = "verdict"; return; }
  const r = v.ratio.toFixed(2).replace(".", ",");
  out.textContent = v.ethanol ? `Etanol compensa: ${r} (até 0,70).` : `Gasolina compensa: ${r} (acima de 0,70).`;
  out.className = "verdict " + (v.ethanol ? "eth" : "gas");
}

function fillCalc() {
  const c = state.latest.cities[state.city].summary;
  $("c-gas").value = c.gasolina_comum ? c.gasolina_comum.avg.toFixed(2) : "";
  $("c-eth").value = c.etanol ? c.etanol.avg.toFixed(2) : "";
  renderCalc();
}

function renderAll() {
  renderCards();
  renderStations();
  renderChart();
}

async function init() {
  try {
    const [latest, hist] = await Promise.all([
      fetch("data/latest.json").then((r) => r.json()),
      fetch("data/history.json").then((r) => r.json()),
    ]);
    state.latest = latest;
    state.history = hist.weeks;
  } catch (e) {
    $("updated").textContent = "Não foi possível carregar os dados.";
    return;
  }
  const { latest } = state;
  $("updated").textContent = `Pesquisa ANP de ${fmtDate(latest.week.start)} a ${fmtDate(latest.week.end)} · coletas de ${fmtDate(latest.collect.first)} a ${fmtDate(latest.collect.last)} · atualizado em ${fmtDate(latest.generated_at.slice(0, 10))}`;
  const names = Object.keys(latest.cities);
  $("cities-note").textContent = `A ANP pesquisa só ${names.length} cidades de Rondônia: ${names.map((k) => latest.cities[k].name).join(", ")}.`;
  state.city = names.includes("PORTO VELHO") ? "PORTO VELHO" : names[0];
  $("city").replaceChildren(...names.map((k) => Object.assign(el("option", "", latest.cities[k].name), { value: k })));
  $("fuel").replaceChildren(...Object.entries(latest.products).map(([k, n]) => Object.assign(el("option", "", n), { value: k })));
  $("city").value = state.city;
  $("fuel").value = state.fuel;
  $("city").onchange = (e) => { state.city = e.target.value; fillCalc(); renderAll(); };
  $("fuel").onchange = (e) => { state.fuel = e.target.value; renderAll(); };
  $("c-gas").oninput = $("c-eth").oninput = renderCalc;
  document.querySelectorAll("#range button").forEach((b) => {
    b.onclick = () => {
      document.querySelectorAll("#range button").forEach((x) => x.classList.toggle("on", x === b));
      state.weeks = Number(b.dataset.w);
      renderChart();
    };
  });
  fillCalc();
  renderAll();
}

init();
