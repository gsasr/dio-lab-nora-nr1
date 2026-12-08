"""Run a small, reproducible Ollama experiment with the historical questions."""
import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

import ollama

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agente import responder  # noqa: E402
from backends import limpar_resposta  # noqa: E402
from base import ids_validos  # noqa: E402
from eval import avaliar_caso, carregar_golden  # noqa: E402

CASES = {"G01", "G04", "G18", "G22"}
OPTIONS = {"temperature": 0.2, "num_ctx": 4096, "num_predict": 110, "seed": 42}


class LocalExperiment:
    def __init__(self, model: str, port: int):
        self.model = model
        self.client = ollama.Client(host=f"http://127.0.0.1:{port}", timeout=180, trust_env=False)
        self.calls = 0

    def generate(self, system: str, user: str) -> str:
        self.calls += 1
        response = self.client.chat(
            model=self.model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            options=OPTIONS,
        )
        return limpar_resposta(response.message.content)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="qwen2.5:0.5b")
    parser.add_argument("--port", type=int, default=11434)
    args = parser.parse_args()
    benchmark = LocalExperiment(args.model, args.port)
    existing = ids_validos()
    errors = 0
    for case in carregar_golden():
        if case["id"] not in CASES:
            continue
        start, calls = perf_counter(), benchmark.calls
        try:
            output = responder(case["pergunta"], k=2, backend=benchmark)
            row = {
                "seconds": round(perf_counter() - start, 2),
                "model_called": benchmark.calls > calls,
                "verdict": avaliar_caso(case, output, existing),
            }
        except Exception as error:
            errors += 1
            row = {"id": case["id"], "error": type(error).__name__}
        print(json.dumps(row, ensure_ascii=True), flush=True)
    return int(errors > 0)


if __name__ == "__main__":
    sys.exit(main())
