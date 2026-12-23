"""Executa os casos de evals/casos.json contra a skill instalada e confere as expressões.

Uso:  python evals/rodar.py <rótulo> [--execucoes 3] [--paralelo 3] [--so 03-simples]
      versão instalada:   (sem opções extras)
      versão do repositório, sem sobrescrever a instalada:
          --skill skills/prompt-architect --comando prompt-architect-teste
Saídas em evals/saidas/<rótulo>/ (fora do Git). É teste de fumaça da forma do prompt, não medição de resultado.
Requer o CLI `claude`; cada execução consome cota da conta.
"""
import argparse
import concurrent.futures as cf
import json
import pathlib
import re
import shutil
import subprocess
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent


def instalar(origem, destino_raiz, comando):
    """Copia a skill para <pasta>/.claude/skills/<comando>, sem tocar na cópia instalada do usuário."""
    alvo = pathlib.Path(destino_raiz) / ".claude" / "skills" / comando
    shutil.copytree(origem, alvo)
    md = alvo / "SKILL.md"
    md.write_text(re.sub(r"^name: .*$", f"name: {comando}", md.read_text(encoding="utf-8"), count=1, flags=re.M),
                  encoding="utf-8")


def executar(comando, caso, n, pasta, modelo, origem=None):
    destino = pasta / f"{caso['id']}.{n}.txt"
    if destino.exists() and destino.stat().st_size > 0:
        return destino.read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as vazio:  # pasta vazia: a skill não inspeciona repositório nenhum
        if origem:
            instalar(origem, vazio, comando)
        r = subprocess.run(
            ["claude", "-p", f"/{comando} {caso['pedido']}", "--model", modelo],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=600, cwd=vazio, shell=False,
        )
    saida = (r.stdout or "").strip() or f"[SEM SAÍDA] código {r.returncode}: {(r.stderr or '')[:300]}"
    # falha da CLI (limite de uso, rede) não é resultado: não grava, para a próxima rodada repetir
    if r.returncode != 0 or re.match(r"You've hit your .* limit", saida):
        raise RuntimeError(saida[:200])
    destino.write_text(saida, encoding="utf-8")
    return saida


def conferir(caso, saida):
    falhas = []
    for padrao in caso.get("deve", []):
        if not re.search(padrao, saida, re.I):
            falhas.append(f"faltou: {padrao}")
    for padrao in caso.get("nao_deve", []):
        if re.search(padrao, saida, re.I):
            falhas.append(f"apareceu: {padrao}")
    teto = caso.get("max_palavras")
    if teto and len(saida.split()) > teto:
        falhas.append(f"{len(saida.split())} palavras (teto {teto})")
    return falhas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rotulo")
    ap.add_argument("--execucoes", type=int, default=3)
    ap.add_argument("--paralelo", type=int, default=3)
    ap.add_argument("--so", default="")
    ap.add_argument("--comando", default="prompt-architect")
    ap.add_argument("--modelo", default="sonnet")
    ap.add_argument("--skill", default="", help="pasta da skill a testar; é copiada para uma pasta temporária")
    a = ap.parse_args()

    casos = json.loads((RAIZ / "casos.json").read_text(encoding="utf-8"))["casos"]
    if a.so:
        casos = [c for c in casos if c["id"] in a.so.split(",")]
    pasta = RAIZ / "saidas" / a.rotulo
    pasta.mkdir(parents=True, exist_ok=True)

    tarefas = [(c, n) for c in casos for n in range(1, a.execucoes + 1)]
    resultado = {c["id"]: {"passou": 0, "total": 0, "palavras": [], "falhas": []} for c in casos}
    with cf.ThreadPoolExecutor(a.paralelo) as pool:
        futuros = {pool.submit(executar, a.comando, c, n, pasta, a.modelo, a.skill or None): (c, n) for c, n in tarefas}
        for f in cf.as_completed(futuros):
            c, n = futuros[f]
            try:
                saida = f.result()
            except Exception as e:  # tempo esgotado ou CLI ausente
                saida = f"[ERRO] {type(e).__name__}: {e}"
            falhas = conferir(c, saida)
            r = resultado[c["id"]]
            r["total"] += 1
            r["passou"] += not falhas
            r["palavras"].append(len(saida.split()))
            r["falhas"] += [f"exec {n}: {x}" for x in falhas]

    (pasta / "_resumo.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=1), encoding="utf-8")
    ok = sum(r["passou"] for r in resultado.values())
    tot = sum(r["total"] for r in resultado.values())
    for cid, r in resultado.items():
        media = sum(r["palavras"]) // max(1, len(r["palavras"]))
        print(f"{cid:22} {r['passou']}/{r['total']}  ~{media} palavras  {'; '.join(sorted(set(x.split(': ',1)[1] for x in r['falhas'])))[:110]}")
    print(f"TOTAL {ok}/{tot}")


if __name__ == "__main__":
    main()
