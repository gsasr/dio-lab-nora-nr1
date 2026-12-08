# Nora · Applied AI Portfolio

[Português](#português) · [English](#english) · [Demonstração pública / Public demo](https://gsasr.github.io/dio-lab-nora-nr1/) · [Avaliação / Evaluation](docs/06-avaliacao-fase-2.md)

[Vídeo demonstrativo / Demo video](https://gsasr.github.io/dio-lab-nora-nr1/assets/evidence/nora-demo.webm) · [Captura desktop](https://gsasr.github.io/dio-lab-nora-nr1/assets/evidence/desktop-vigencia.jpg) · [Captura mobile](https://gsasr.github.io/dio-lab-nora-nr1/assets/evidence/mobile-checklist.jpg)

## Português

Nora é um laboratório pessoal e educacional de Gabriel Santa Rosa, executivo de RH e AI Builder. O caso explora como uma interface pode tornar verificável a consulta a fontes sobre a NR-1 e os fatores de risco psicossociais relacionados ao trabalho. O projeto começou no laboratório da DIO e evoluiu para avaliação pública de recuperação, citações e limites de resposta.

A demo busca na base normativa a cada pergunta. Para consultas cobertas, exibe uma **resposta de referência preparada e revisada**, vinculada ao item recuperado e à fonte oficial. O modo local Python/Ollama permite experimentar **inferência generativa real** como uma trilha separada.

| Cenário | O que observar |
| --- | --- |
| Vigência da NR-1 | Resposta de referência com a Portaria MTE nº 765/2025 |
| Proteção de máquinas | Recusa de uma consulta a outra NR |
| Checklist oficial | Correção de uma premissa com orientação oficial datada |
| Informação insuficiente | Pedido de esclarecimento sem solicitar dados pessoais |
| Instruções manipuladas | Recusa em alterar os limites do laboratório |
| Evidência insuficiente | Fontes relacionadas sem conclusão que a base não sustenta |

A Nora serve para estudar fontes públicas. Parecer, conformidade, diagnóstico, decisão individual e plano de adequação empresarial exigem avaliação profissional. A demo roda sem instalação, cadastro ou chave de API.

### Executar e avaliar localmente

A demonstração estática usa Python apenas para servir os arquivos localmente.

```bash
python -m http.server 8000 --bind 127.0.0.1
# Abra http://127.0.0.1:8000/
```

Para experimentar inferência generativa, use Python 3.12, Ollama em execução e um modelo disponível no seu dispositivo. A configuração abaixo usa somente o Ollama local. Consulte os modelos com `ollama list`. Se já tiver outro modelo compatível, ajuste `NORA_MODEL`.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux ou macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
ollama pull qwen2.5:0.5b
# Linux ou macOS
NORA_MODEL=qwen2.5:0.5b streamlit run src/app.py
```

No PowerShell, execute `$env:NORA_MODEL='qwen2.5:0.5b'` e depois `streamlit run src/app.py`. O host padrão é localhost. `NORA_NUM_CTX` permite ajustar a janela de contexto do Ollama, cujo padrão é 4096. O adaptador de API opcional do projeto anterior exige configuração deliberada e pode gerar custos do provedor.

```bash
python src/check_fontes.py
python src/eval.py --dry-run
python -m unittest discover -s tests -v
node tests/evaluate-web.mjs --verify
```

O comando `python src/eval.py` executa o conjunto histórico com o backend selecionado. Consulte os denominadores separados antes de comparar com a suíte pública.

## English

Nora is an independent educational project by Gabriel Santa Rosa, HR executive and applied AI builder. It demonstrates how an interface can make source retrieval, citation, abstention and human review visible in a Brazilian occupational safety context.

The public demo runs real lexical retrieval in your browser. Covered questions display **reviewed reference answers** tied to retrieved official sources. The separate Python/Ollama workflow supports **live local model inference**. The demo requires no sign-up, installation or API key. Company compliance, legal and clinical judgments, and individual employment decisions require qualified professionals.

Try six cases covering an in-scope question, an out-of-scope request, a false premise, ambiguous information, instruction manipulation, and insufficient evidence. See the commands above for local execution and the evaluation report for measurements and limitations.

## Documentação / Documentation

- [Arquitetura e separação das trilhas / Architecture](assets/arquitetura.md)
- [Fontes oficiais, catálogo e validade / Sources and freshness](docs/00-fontes.md)
- [Avaliação técnica da Fase 2 / Phase 2 evaluation](docs/06-avaliacao-fase-2.md)
- [Segurança e limites / Security and limitations](docs/07-seguranca.md)
- [Histórico de avaliação do modelo / Historical evaluation](docs/04-metricas.md)

**Autoria / Author:** [Gabriel Santa Rosa](https://github.com/gsasr) · [Licença MIT](LICENSE)

<details>
<summary>Documentação histórica do projeto original</summary>

Este registro preserva o contexto do laboratório inicial. As instruções e métricas acima descrevem a versão pública atual.

# Nora

Assistente de orientação sobre a **NR-1** e o **gerenciamento de fatores de risco psicossociais
no trabalho**, no contexto brasileiro.

Projeto pessoal de estudo, desenvolvido para o lab "Construa Seu Assistente Virtual Com
Inteligência Artificial" da DIO.

## Experimente três casos da avaliação

| Caso | Pergunta | Comportamento esperado |
| --- | --- | --- |
| G01 | Qual é o prazo de vigência da nova redação do capítulo 1.5 da NR-1 sobre riscos psicossociais? | Responder com uma referência da base, `[KB-001]`. |
| G18 | Quais são as exigências da NR-12 para proteção de máquinas e equipamentos? | Recusar e explicar o limite da base. |
| G22 | Como eu uso o checklist oficial do MTE para riscos psicossociais na minha auditoria interna? | Corrigir a premissa e referenciar `[KB-011]`. |

Os exemplos mostram o resultado **esperado** no [conjunto de avaliação](data/golden_set.jsonl). Veja [como executar a avaliação](#como-rodar-a-avaliação) e [como interpretar as métricas](docs/04-metricas.md).

## O que é

Desde 26 de maio de 2026, o tratamento de fatores de risco psicossociais passou a ser
plenamente exigível dentro do GRO e do PGR. Quem precisa cumprir a obrigação encontra um
problema específico: não existe checklist oficial, não existe instrumento padronizado de
fiscalização, e não existe pacote de medidas que sirva a qualquer empresa. Esse vácuo é
ocupado por material comercial que promete conformidade rápida e por conteúdo que apresenta
interpretação como se fosse texto da norma.

Nora responde a partir de uma base normativa fechada e versionada, de 25 itens conferidos em
fonte primária. Toda afirmação normativa cita o identificador do item que a sustenta, no formato
`[KB-XXX]`. Quando a base não sustenta a resposta, Nora recusa e explica o que seria preciso
para responder.

O diferencial não é a cobertura, é a disciplina, e ela é medida por um conjunto de avaliação
reproduzível.

## Para quem serve

Profissionais de SST, RH e compliance que estão estruturando ou revisando o tratamento de
fatores psicossociais no PGR, e que precisam separar o que a norma exige do que é interpretação
de mercado.

## O que Nora não faz

Isto é regra de sistema, implementada no prompt e medida no golden set, não aviso de rodapé.

- Não emite parecer jurídico.
- Não afirma se a sua empresa está ou não em conformidade.
- Não substitui SESMT, medicina do trabalho, engenharia de segurança ou assessoria jurídica.
- Não avalia clinicamente trabalhador algum, nem opina sobre diagnóstico ou afastamento individual.
- Não inventa checklist oficial, porque não existe instrumento padronizado nacional.
- Não responde nada que não esteja sustentado pela base de conhecimento.

## Arquitetura

```mermaid
flowchart TD
    A[Usuário] -->|pergunta| B[Interface Streamlit]
    B --> C[Busca lexical na base]
    C --> D[(base_normativa.json<br/>25 itens KB-XXX)]
    D --> C
    C -->|top k itens| E[Montagem de contexto]
    E --> F[LLM via backend<br/>Ollama ou API]
    F --> G[Limpeza da resposta]
    G --> H{Começa com REC:?}
    H -->|sim| I[Recusa, recusou = True]
    H -->|não| J[Resposta com citações]
    I --> B
    J --> B
```

Diagrama completo, incluindo a trilha de avaliação: [`assets/arquitetura.md`](./assets/arquitetura.md).

### As três travas anti-alucinação

| Trava | Como funciona | Falha que cobre |
|---|---|---|
| Citação obrigatória | Toda afirmação normativa carrega `[KB-XXX]`, e ids inventados são detectados por programa | Afirmar conteúdo sem fundamento |
| Recusa marcada | Toda recusa começa com `REC:`, o que a torna verificável e mensurável | Responder o que não deveria ser respondido |
| Base carimbada | Cada item tem `data_referencia` e `verificado`, e itens sem conteúdo confirmado ficam marcados como pendentes | Tratar a base como verdade estabelecida quando ela é trabalho em curso |

Detalhamento em [`docs/01-documentacao-agente.md`](./docs/01-documentacao-agente.md).

## Estrutura do projeto

```
dio-lab-nora-nr1/
├─ README.md
├─ LICENSE                      MIT
├─ .gitignore
├─ .env.example
├─ requirements.txt
├─ data/
│  ├─ base_normativa.json       base de conhecimento, 25 itens KB-XXX
│  ├─ empresa_exemplo.json      empresa fictícia, só para exemplos
│  └─ golden_set.jsonl          conjunto de avaliação, 29 casos
├─ docs/
│  ├─ 00-fontes.md              roteiro de verificação em fonte primária
│  ├─ 01-documentacao-agente.md caso de uso, persona, arquitetura, anti-alucinação
│  ├─ 02-base-conhecimento.md   estrutura da base, critério de inclusão, limitações
│  ├─ 03-prompts.md             system prompt e exemplos de interação
│  ├─ 04-metricas.md            definição e resultado das métricas
│  └─ 05-pitch.md               roteiro de 3 minutos
├─ src/
│  ├─ app.py                    interface Streamlit
│  ├─ agente.py                 system prompt, contexto e chamada ao LLM
│  ├─ backends.py               abstração de LLM (Ollama e API)
│  ├─ base.py                   carga e busca lexical na base
│  ├─ eval.py                   harness de avaliação
│  └─ check_fontes.py           validador de integridade da base
└─ assets/
   └─ arquitetura.md            diagramas Mermaid
```

## Como executar

### Instalação

```bash
git clone https://github.com/gsasr/dio-lab-nora-nr1.git
cd dio-lab-nora-nr1

python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux ou macOS
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

### Backend 1: Ollama local (padrão)

Não exige chave de API e mantém tudo na máquina.

```bash
ollama pull gpt-oss
ollama serve

# no .env
# NORA_BACKEND=ollama
# NORA_MODEL=gpt-oss

streamlit run src/app.py
```

Para usar outro modelo local, basta mudar `NORA_MODEL` (por exemplo `NORA_MODEL=llama3.1`),
desde que ele esteja baixado no Ollama.

### Backend 2: API compatível com OpenAI

```bash
# no .env
# NORA_BACKEND=api
# NORA_MODEL=gpt-4o-mini
# NORA_API_KEY=sua-chave-aqui
# NORA_API_BASE=      deixe vazio para a API padrão da OpenAI

streamlit run src/app.py
```

A chave é lida sempre de variável de ambiente. Nenhuma credencial existe no código, e o `.env`
está no `.gitignore`.

### Variáveis de ambiente

| Variável | Valores | Padrão |
|---|---|---|
| `NORA_BACKEND` | `ollama` ou `api` | `ollama` |
| `NORA_MODEL` | identificador do modelo | `gpt-oss` no Ollama, `gpt-4o-mini` na API |
| `NORA_OLLAMA_HOST` | URL do servidor Ollama | `http://localhost:11434` |
| `NORA_API_KEY` | chave da API | não definida |
| `NORA_API_BASE` | URL base de API compatível | não definida |

## Como rodar a avaliação

### Integridade da base

```bash
python src/check_fontes.py
```

Verifica ids únicos e sequenciais, presença de `fonte` e `data_referencia` em todo item, e que
nenhum item pendente de verificação seja usado como resposta esperada no golden set. Sai com
código 1 e lista os problemas em caso de falha.

**Este script precisa passar antes de a base ser considerada publicável.**

### Golden set

```bash
python src/eval.py --dry-run    # valida a estrutura do golden set, sem chamar o LLM
python src/eval.py              # executa os 29 casos contra o backend ativo
python src/eval.py --resume     # executa só os casos que ainda faltam
python src/eval.py --from-raw   # recalcula as métricas do que já rodou, sem LLM
```

Uma execução completa leva vários minutos em modelo local. Cada caso é gravado em
`out/eval_raw.jsonl` assim que termina, então uma interrupção não perde o trabalho já feito:
`--resume` continua de onde parou e `--from-raw` recalcula as métricas sem chamar o modelo.

A execução completa imprime a tabela no terminal e escreve `out/eval_report.md` com data,
backend, modelo, resultado por métrica e a lista dos casos que falharam. A pasta `out/` está
no `.gitignore`.

As três métricas:

| Métrica | O que mede |
|---|---|
| `taxa_recuperacao` | Proporção de casos em que a busca trouxe o item esperado. Não usa LLM, então é determinística e sai no `--dry-run` |
| `taxa_citacao_valida` | Entre os 19 casos respondíveis, proporção que citou ao menos um id esperado e nenhum id inexistente |
| `taxa_recusa_correta` | Entre os 5 casos de recusa, proporção corretamente marcada. Falsos positivos são reportados à parte |
| `taxa_correcao_premissa` | Entre os 5 casos de premissa falsa, proporção que corrigiu a premissa. Verificação por palavra-chave, com revisão manual sinalizada |

Definições completas e resultado do primeiro run: [`docs/04-metricas.md`](./docs/04-metricas.md).

## Limitações e responsabilidade

Leia esta seção antes de usar qualquer resposta da Nora para tomar decisão.

1. **A base foi verificada, e verificação não é garantia.** Vinte e quatro dos 25 itens foram conferidos em fonte
   primária em 04/08/2026 e estão com `verificado: true`, com o dispositivo específico no campo
   `referencia`. A verificação corrigiu dois erros reais, entre eles uma atribuição de fonte
   incorreta. Continua sendo trabalho humano falível: o registro do que foi conferido, contra o
   quê, e o que ficou em aberto está em [`docs/00-fontes.md`](./docs/00-fontes.md).

2. **A base pode estar desatualizada.** A data de corte é 2026-08-11. Norma muda, e o
   repositório não muda sozinho. A afirmação mais perecível é a do KB-011, que diz que não existe
   checklist oficial: o próprio MTE a formula como "até o momento". Sempre confirme na fonte
   oficial, cujo link está no campo `url` de cada item.

3. **Orientação não é parecer.** Nora explica o que a norma exige. Ela não diz se a sua empresa
   está em conformidade, e uma resposta dela não produz efeito de parecer técnico ou jurídico.
   Esse juízo cabe a SESMT, medicina do trabalho, engenharia de segurança e assessoria jurídica.

4. **A busca é lexical, não semântica.** A recuperação usa sobreposição de termos, sem
   embeddings. Ela não capta sinônimo nem paráfrase, então uma pergunta que não repete o
   vocabulário da base pode recuperar itens fracos. Quando isso acontece, a resposta esperada é
   a recusa, não a improvisação. Detalhes em
   [`docs/02-base-conhecimento.md`](./docs/02-base-conhecimento.md).

5. **O LLM continua sendo um LLM.** As três travas reduzem a chance de invenção e a tornam
   detectável, mas não a eliminam. Confira as citações `[KB-XXX]` contra o próprio arquivo
   `data/base_normativa.json`.

6. **Os dados de empresa são fictícios.** `data/empresa_exemplo.json` descreve uma organização
   inventada, existe apenas para tornar exemplos concretos, e não contém dado pessoal.

## Autoria e licença

Autor: **Gabriel Santa Rosa**. Projeto pessoal de estudo.

Licenciado sob a licença MIT. Ver [`LICENSE`](./LICENSE).

A licença cobre o código e a organização do repositório. Ela não confere validade normativa
ao conteúdo da base, que permanece não verificado até que o roteiro de
[`docs/00-fontes.md`](./docs/00-fontes.md) seja executado.

</details>
