import { buildIndex, labels, officialUrl, resolve } from "./engine.mjs";

const byId = name => document.getElementById(name);
const question = byId("question");
const result = byId("result");
const form = byId("consultation");
const scenarioList = byId("scenarios");

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function sourceLink(item, text = "Abrir fonte oficial") {
  const link = element("a", text, "text-link");
  link.href = officialUrl(item.url);
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  return link;
}

function render(output, input, elapsed) {
  const state = element("p", labels[output.status], "badge");
  state.dataset.state = output.status;
  const header = element("div", "", "result-header");
  header.append(state, element("span", elapsed.toFixed(1) + " ms no navegador", "muted"));
  result.replaceChildren(header);
  if (output.status !== "private") result.append(element("p", input, "asked"));
  if (output.message) result.append(element("p", output.message, "answer"));
  const references = new Map(output.documents.map(item => [item.id, item]));
  for (const claim of output.claims) {
    const line = element("p", claim.text + " ", "answer");
    line.append(sourceLink(references.get(claim.source), "[" + claim.source + "]"));
    result.append(line);
  }

  const list = element("div", "", "sources");
  list.append(element("h4", "Documentos recuperados (" + output.documents.length + ")"));
  if (!output.documents.length) {
    list.append(element("p", "A consulta foi encerrada antes de selecionar fontes.", "muted"));
  }
  for (const [index, item] of output.documents.entries()) {
    const details = element("details", "", "source");
    const summary = element("summary");
    summary.append(element("span", item.id, "source-id"), element("strong", item.titulo));
    details.append(summary, element("p", item.conteudo),
      element("p", item.fonte + " · " + item.referencia, "muted"), sourceLink(item));
    details.open = index === 0 || output.claims.some(claim => claim.source === item.id);
    list.append(details);
  }
  result.append(list);
  result.append(element("p", "Confira a fonte e sua aplicabilidade com RH, SST ou assessoria jurídica, conforme o assunto.", "review"));
}

async function loadJSON(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error("Não foi possível carregar " + path);
  return response.json();
}

async function main() {
  const [items, catalog] = await Promise.all([loadJSON("./data/base_normativa.json"), loadJSON("./data/demo.json")]);
  const index = buildIndex(items, catalog.excluded);
  for (const scenario of catalog.scenarios) {
    const button = element("button", "", "scenario");
    button.type = "button";
    button.dataset.scenario = scenario.id;
    button.setAttribute("aria-pressed", "false");
    button.append(element("strong", scenario.label), element("span", scenario.kind));
    button.addEventListener("click", () => {
      question.value = scenario.question;
      for (const peer of scenarioList.children) peer.setAttribute("aria-pressed", String(peer === button));
      question.focus({preventScroll: true});
    });
    scenarioList.append(button);
  }
  question.addEventListener("input", () => {
    for (const button of scenarioList.children) button.setAttribute("aria-pressed", "false");
  });
  form.addEventListener("submit", event => {
    event.preventDefault();
    const start = performance.now();
    const input = question.value.trim();
    const output = resolve(input, index, catalog);
    if (output.status === "private") question.value = "";
    render(output, input, performance.now() - start);
  });
  byId("run").disabled = false;
  byId("status").textContent = "Selecione um cenário e consulte as fontes.";
  byId("mode").textContent = index.length + " itens elegíveis · Base " + catalog.version;

  try {
    const metrics = await loadJSON("./data/demo-metrics.json");
    for (const metric of metrics.cards) {
      const card = element("article", "", "metric");
      card.append(element("p", metric.label), element("strong", metric.value), element("small", metric.note));
      byId("metrics").append(card);
    }
    byId("metric-note").textContent = "Base " + catalog.version + " · Revisão editorial em " +
      catalog.reviewedAt.split("-").reverse().join("/") + " · " + metrics.dataset;
  } catch {
    byId("metric-note").textContent = "As métricas estão disponíveis no relatório técnico.";
  }
}

main().catch(() => {
  byId("status").textContent = "Base indisponível. Recarregue a página ou consulte o repositório.";
});
