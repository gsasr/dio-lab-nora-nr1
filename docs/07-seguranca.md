# Segurança, privacidade e limites

## Superfície pública

A demonstração estática só carrega arquivos da própria origem. Ela não possui cadastro, analítica, armazenamento de consultas, chaves nem servidor de inferência. O formulário processa o conteúdo em memória e não faz submissão de rede. Links externos das fontes são HTTPS, limitados a `www.gov.br` e abertos por ação do usuário.

Perguntas, documentos e resultados são inseridos como texto. A política de conteúdo restringe scripts, estilos e conexões à origem e bloqueia objetos e submissão de formulários. O fluxo recusa padrões de instruções manipuladas, pedidos de diagnóstico, conformidade, parecer, avaliação individual e elaboração de PGR. Identificadores reconhecidos são removidos do campo e não são repetidos no resultado. A identificação por padrões não cobre todas as formas de dados pessoais. Use consultas gerais.

A seleção pública aceita respostas de referência para um conjunto fechado de perguntas e variantes. Em qualquer outra pergunta sobre o tema, a recuperação pode listar fontes relacionadas e a resposta pode ser recusada. Citações ausentes, itens sem revisão e a expiração editorial bloqueiam a resposta de referência. O navegador não consulta as fontes oficiais a cada pergunta.

## Modo experimental local

O backend Ollama recebe a consulta e o conjunto de fontes recuperadas. Há filtros antes da inferência. Na saída, cada citação precisa usar o formato esperado e pertencer aos itens recuperados. Esses filtros detectam padrões conhecidos e vínculos inválidos. Eles não comprovam o significado da resposta do modelo nem resistência a toda tentativa de manipulação. Uma referência existente pode ser citada de forma incompatível com a afirmação. A revisão humana permanece necessária.

A edição do catálogo e o prazo de revisão são compartilhados pelos dois modos. No modo local, uma base vencida bloqueia a chamada ao modelo. Quando o Ollama sinaliza interrupção por limite de saída, o adaptador devolve uma recusa.

O adaptador de API existente é opcional. Mantenha o padrão Ollama e o host de loopback para executar localmente. Evite colar relatos reais, identificadores ou informações de trabalhadores em qualquer backend.

## Posicionamento

As páginas públicas da ValoraLab descrevem um autodiagnóstico de prontidão para a NR-1 e uma oferta institucional de adequação. Há sobreposição temática. A diferenciação proposta para a Nora é um projeto pessoal de leitura de fontes, recuperação reproduzível e demonstração de limites. A interface não oferece score de prontidão, diagnóstico organizacional, plano personalizado, implementação de adequação nem avaliação de trabalhadores. Foram consultadas apenas páginas públicas da empresa. [Ferramentas públicas](https://valoralab.com.br/ferramentas) · [Laboratório público](https://valoralab.com.br/laboratorio)
