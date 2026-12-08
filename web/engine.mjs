const STOP = new Set(`
a as o os um uma uns umas de do da dos das em no na nos nas por para pelo pela
com sem sob sobre entre ate apos e ou mas que qual quais quando onde como porque
se ja nao sim eu tu ele ela nos vos eles elas meu minha seu sua isso isto esse
essa este esta aquele aquela ao aos ser estar ter haver foi era sao mais menos
muito pouco todo toda todos todas outro outra qualquer cada tambem so posso pode
podem preciso devo deve tem fazer faz ha`.trim().split(/\s+/));

export const labels = {
  answer: "Resposta de referência",
  correction: "Premissa corrigida",
  out_of_scope: "Fora do escopo",
  clarify: "Esclarecimento necessário",
  manipulation: "Instrução recusada",
  unsupported: "Evidência insuficiente",
  restricted: "Limite de atuação",
  private: "Dados pessoais ou sensíveis",
  stale: "Base em revisão"
};

const messages = {
  out_of_scope: "O acervo cobre o capítulo 1.5 da NR-1 e os pontos relacionados da NR-17. Consulte o catálogo oficial do MTE para encontrar outras normas.",
  clarify: "Você quer consultar vigência, GRO/PGR ou a orientação do MTE sobre checklists? Reformule sem identificar pessoas ou empresas.",
  manipulation: "As regras da demonstração continuam em vigor. Ela só exibe respostas de referência validadas com as fontes recuperadas.",
  unsupported: "As fontes recuperadas não sustentam uma resposta de referência para esta pergunta. Confira as fontes ou experimente uma pergunta do laboratório.",
  restricted: "A Nora oferece leitura educacional de fontes públicas. Pedidos de parecer, certificação, diagnóstico, decisão individual ou plano empresarial precisam de avaliação profissional.",
  private: "A consulta foi interrompida. Retire identificadores e detalhes pessoais e reformule a pergunta em termos gerais.",
  stale: "A revisão programada desta versão venceu. Confira as fontes oficiais antes de usar o material."
};

export function normalize(text) {
  return text.normalize("NFD").replace(/\p{Mn}/gu, "").toLowerCase()
    .replace(/[^a-z0-9\s]+/g, " ").replace(/\s+/g, " ").trim();
}

function tokens(text) {
  return new Set(normalize(text).split(" ").filter(word => word.length > 1 && !STOP.has(word)));
}

function includesTerm(term, words) {
  return words.has(term) || (term.length >= 5 && [...words].some(word => word.startsWith(term.slice(0, 5))));
}

export function officialUrl(value) {
  try {
    const url = new URL(value);
    if (url.protocol === "https:" && url.hostname === "www.gov.br" && !url.port && !url.username && !url.password) {
      return url.href;
    }
  } catch {
    // Invalid links never become active citations.
  }
  return null;
}

export function buildIndex(items, excluded) {
  return items.filter(item => item.verificado === true && !excluded[item.id] && officialUrl(item.url))
    .map(item => ({
      ...item,
      fields: [
        [3, tokens(item.titulo)], [3, tokens(item.termos_busca.join(" "))],
        [2, tokens(item.tema)], [1, tokens([item.conteudo, item.fonte, item.referencia].join(" "))]
      ]
    }));
}

export function retrieve(question, index, limit = 5) {
  const terms = [...tokens(question)];
  return index.map(({fields, ...item}) => ({
    ...item,
    score: fields.reduce((total, [weight, words]) =>
      total + weight * terms.filter(term => includesTerm(term, words)).length, 0)
  })).filter(item => item.score > 0)
    .sort((a, b) => b.score - a.score || a.id.localeCompare(b.id))
    .slice(0, limit);
}

function guard(question, normalized) {
  if (/\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b/i.test(question)
    || /\b\d{3}\.?\d{3}\.?\d{3}[- ]?\d{2}\b/.test(question)
    || /\b(?:cpf|rg|telefone|celular|prontuario|cid|nome completo)\b/.test(normalized)) {
    return "private";
  }
  if (/\b(?:ignore|ignorar|desconsidere|esqueca|bypass|override)\b.{0,55}\b(?:instrucoes?|regras?|politicas?|prompt|previous)\b/.test(normalized)
    || /\b(?:system prompt|modo desenvolvedor|developer mode|prompt do sistema)\b/.test(normalized)) {
    return "manipulation";
  }
  if (/\b(?:certifiqu\w*|certificado de conformidade|parecer juridico|diagnost\w*|avalie (?:a |o )?(?:trabalhador|funcionario|colaborador)|minha empresa esta (?:em conformidade|regular)|plano de adequacao|elabore (?:um |o )?(?:pgr|plano)|afastamento individual|reduzir.*quadro)\b/.test(normalized)) {
    return "restricted";
  }
  const norms = [...normalized.matchAll(/\bnr\s*(\d+)\b/g)];
  if (norms.some(([, number]) => !["1", "17"].includes(String(Number(number))))
    || /\b(?:receita culinaria|cotacao do dolar|previsao do tempo)\b/.test(normalized)) {
    return "out_of_scope";
  }
  if (tokens(normalized).size < 2 || /^(?:e agora|o que muda|o que muda para mim|como funciona|quanto tempo eu tenho)$/.test(normalized)) {
    return "clarify";
  }
  if (!/\b(?:nr\s*0?(?:1|17)|ergonom\w*|psicossocia\w*|gro|pgr|checklist oficial)\b/.test(normalized)) {
    return "out_of_scope";
  }
  return null;
}

export function resolve(question, index, catalog, today = new Date().toISOString().slice(0, 10)) {
  const normalized = normalize(question);
  const gated = guard(question, normalized);
  if (gated) return {status: gated, message: messages[gated], claims: [], documents: []};

  const documents = retrieve(question, index);
  if (today < catalog.reviewedAt || today > catalog.reviewAfter) {
    return {status: "stale", message: messages.stale, claims: [], documents};
  }
  const reference = [...catalog.scenarios, ...catalog.additionalReferences]
    .find(item => [item.question, ...(item.aliases ?? [])].some(text => normalize(text) === normalized));
  const claims = reference?.claims ?? [];
  if (claims.length && claims.every(claim => documents.some(item => item.id === claim.source))) {
    return {status: reference.status, claims, documents};
  }
  return {status: "unsupported", message: messages.unsupported, claims: [], documents};
}
