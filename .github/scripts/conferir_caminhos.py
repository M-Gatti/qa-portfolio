"""Todo documento da biblioteca precisa de 2 caminhos: a Biblioteca e um link de contexto (spec 0021 do gatti-harness). Sem LLM.

Uso: python .github/scripts/conferir_caminhos.py [raiz]
Link de contexto: "Comece aqui"/cartões da página, ou link dentro de outro documento do mesmo idioma.
"""
import json
import os
import re
import sys
from pathlib import Path


def conferir(raiz: Path) -> list[str]:
    pagina = (raiz / "index.html").read_text(encoding="utf-8")
    bib, fim = json.JSONDecoder().raw_decode(pagina, pagina.index("BIB=") + 4)
    fora_da_bib = set(re.findall(r'<a\b[^>]*href="#doc=([\w-]+)"', pagina))
    dono = {p: (d["id"], idioma) for d in bib for idioma, p in d["p"].items()}
    contexto = {(d["id"], i): {"página"} if d["id"] in fora_da_bib else set() for d in bib for i in d["p"]}
    problemas = []
    for arq, (origem, _) in dono.items():
        for href in re.findall(r"\]\(([^)\s#]+\.md)", (raiz / arq).read_text(encoding="utf-8")):
            alvo = os.path.normpath(os.path.join(os.path.dirname(arq), href))
            if not (raiz / alvo).exists():
                problemas.append(f"{arq}: link quebrado: {href}")
            elif alvo in dono and dono[alvo][0] != origem:
                contexto[dono[alvo]].add(origem)
    return problemas + [f"{d} ({i}): só a Biblioteca leva até ele" for (d, i), c in contexto.items() if not c]


if __name__ == "__main__":
    achados = conferir(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
    for a in achados:
        print(f"::error::{a}")
    print("Todo documento tem 2 caminhos ou mais." if not achados else f"{len(achados)} problema(s).")
    sys.exit(1 if achados else 0)
