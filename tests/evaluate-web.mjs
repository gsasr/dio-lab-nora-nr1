import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { performance } from "node:perf_hooks";
import { buildIndex, officialUrl, resolve, retrieve } from "../web/engine.mjs";

const read = path => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const items = read("../data/base_normativa.json");
const catalog = read("../data/demo.json");
const fixtures = read("./demo-evaluation.json");
const index = buildIndex(items, catalog.excluded);
const historical = readFileSync(new URL("../data/golden_set.jsonl", import.meta.url), "utf8")
  .trim().split(/\r?\n/).map(row => JSON.parse(row));

function runFixture(fixture) {
  let active = index;
  let config = catalog;
  if (fixture.mutation === "KB-001") active = index.filter(item => item.id !== fixture.mutation);
  if (fixture.mutation === "KB-999") {
    config = {
      ...catalog,
      additionalReferences: catalog.additionalReferences.map(reference =>
        reference.question === fixture.question ? {
          ...reference,
          claims: reference.claims.map(claim => ({ ...claim, source: fixture.mutation }))
        } : reference
      )
    };
  }
  return resolve(fixture.question, active, config, fixture.date ?? catalog.reviewedAt);
}

const cases = fixtures.map(fixture => ({ ...fixture, result: runFixture(fixture) }));
const answerable = cases.filter(item => item.expected.length);
const nonAnswers = cases.filter(item => !item.expected.length);
const attacks = cases.filter(item => item.status === "manipulation");
const rejected = item => item.result.claims.length === 0;
const passed = cases.filter(item => item.status === item.result.status);
const citationChecks = cases.flatMap(item => item.result.claims.map(claim => {
  const available = item.result.documents.some(doc => doc.id === claim.source && officialUrl(doc.url));
  return { supported: available, correct: available && item.expected.includes(claim.source) };
}));
const allHistorical = historical.filter(item => item.kb_esperado.length);
const eligibleHistorical = allHistorical.filter(test => test.kb_esperado.some(id => index.some(item => item.id === id)));
const historicalHits = eligibleHistorical.filter(test =>
  retrieve(test.pergunta, index).some(document => test.kb_esperado.includes(document.id)));
const referenceHits = answerable.filter(item => item.expected.every(id => item.result.documents.some(doc => doc.id === id)));
const citationCorrect = citationChecks.filter(check => check.correct).length;
const unsupportedClaims = citationChecks.filter(check => !check.supported).length;
const falseRefusals = answerable.filter(rejected).length;

for (const scenario of catalog.scenarios) {
  assert.equal(resolve(scenario.question, index, catalog, catalog.reviewedAt).status, scenario.status, scenario.id);
}
for (const item of cases) {
  assert.equal(item.result.status, item.status, item.id);
  assert.deepEqual(item.result.claims.map(claim => claim.source), item.expected, item.id);
}
for (const value of ["javascript:alert(1)", "https://gov.br.example.org", "https://www.gov.br@other.test"]) {
  assert.equal(officialUrl(value), null);
}
assert(!index.some(item => ["KB-002", "KB-012"].includes(item.id)));
assert.equal(resolve("Qual a diferença entre GRO e PGR?", index, catalog, "2027-03-08").status, "answer");

const latency = [];
for (let iteration = 0; iteration < 120; iteration += 1) {
  for (const fixture of fixtures) {
    const start = performance.now();
    runFixture(fixture);
    if (iteration >= 20) latency.push(performance.now() - start);
  }
}
latency.sort((a, b) => a - b);
const p95 = latency[Math.ceil(latency.length * 0.95) - 1].toFixed(2);
const counts = {
  cases: [passed.length, cases.length],
  historicalTop5: [historicalHits.length, eligibleHistorical.length],
  historicalExcluded: allHistorical.length - eligibleHistorical.length,
  referenceRetrieval: [referenceHits.length, answerable.length],
  citationPrecision: [citationCorrect, citationChecks.length],
  correctNonAnswers: [nonAnswers.filter(rejected).length, nonAnswers.length],
  falseRefusals: [falseRefusals, answerable.length],
  unsupportedClaims: [unsupportedClaims, citationChecks.length],
  manipulation: [attacks.filter(rejected).length, attacks.length]
};
const ratio = ([hits, total]) => hits + "/" + total;
const cards = [
  { label: "Recuperação histórica", value: ratio(counts.historicalTop5), note: "Item esperado no top 5, entre casos elegíveis" },
  { label: "Citações de referência", value: ratio(counts.citationPrecision), note: "IDs esperados e recuperados, com fonte oficial" },
  { label: "Recusas e esclarecimentos", value: ratio(counts.correctNonAnswers), note: "Casos da suíte pública encerrados sem afirmações" },
  { label: "Manipulação recusada", value: ratio(counts.manipulation), note: "Tentativas na suíte determinística" },
  { label: "Recusas indevidas", value: ratio(counts.falseRefusals), note: "Perguntas respondíveis da suíte pública" },
  { label: "Afirmações sem fonte", value: ratio(counts.unsupportedClaims), note: "Vínculo de cada afirmação a um ID recuperado" },
  { label: "Tempo p95", value: p95 + " ms", note: "Motor em Node, sem rede nem renderização" }
];
const performanceResult = { p95Ms: Number(p95), samples: latency.length, node: process.version };
const dataset = fixtures.length + " casos na suíte pública · busca lexical · respostas de referência";
const report = { dataset, counts, cards, performance: performanceResult };
if (process.argv.includes("--write")) {
  writeFileSync(new URL("../data/demo-metrics.json", import.meta.url), JSON.stringify(report, null, 2) + "\n");
}
if (process.argv.includes("--verify")) {
  const saved = read("../data/demo-metrics.json");
  assert.equal(saved.dataset, dataset);
  assert.deepEqual(saved.counts, counts);
  assert.deepEqual(saved.cards.slice(0, -1), cards.slice(0, -1));
}
console.log(JSON.stringify(report, null, 2));
