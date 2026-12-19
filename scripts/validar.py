"""Validação estática do repositório. Sem LLM, sem rede, só biblioteca padrão.

Uso: python scripts/validar.py
Sai com código 0 se tudo passar e 1 se alguma verificação falhar.
"""
import json
import pathlib
import py_compile
import re
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SKILL = RAIZ / "skills" / "prompt-architect"
erros = []


def falha(msg):
    erros.append(msg)
    print(f"  FALHA: {msg}")


def etapa(nome):
    print(f"[{nome}]")


def frontmatter(texto):
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", texto, re.S)
    if not m:
        return None
    campos = {}
    for linha in m.group(1).splitlines():
        c = re.match(r"([A-Za-z_-]+):\s*(.*)$", linha)
        if c:
            campos[c.group(1)] = c.group(2).strip().strip('"')
    return campos


# 1. Cabeçalho do SKILL.md
etapa("cabeçalho do SKILL.md")
skill_md = SKILL / "SKILL.md"
texto = skill_md.read_text(encoding="utf-8")
campos = frontmatter(texto)
if campos is None:
    falha("SKILL.md sem cabeçalho entre '---'")
    campos = {}
if campos.get("name") != SKILL.name:
    falha(f"name '{campos.get('name')}' deve ser igual ao nome da pasta '{SKILL.name}'")
descricao = campos.get("description", "")
if not descricao:
    falha("description vazia")
elif len(descricao) > 1024:
    falha(f"description com {len(descricao)} caracteres (máximo 1024)")
combinado = len(descricao) + len(campos.get("when_to_use", ""))
if combinado > 1536:
    falha(f"description + when_to_use com {combinado} caracteres (o Claude Code trunca em 1536)")

# 2. Referências citadas
etapa("referências citadas no SKILL.md")
citadas = set(re.findall(r"references/([A-Za-z0-9_.-]+\.md)", texto))
if not citadas:
    falha("SKILL.md não cita nenhuma referência")
for nome in sorted(citadas):
    if not (SKILL / "references" / nome).is_file():
        falha(f"referência citada e inexistente: references/{nome}")
existentes = {p.name for p in (SKILL / "references").glob("*.md")}
for nome in sorted(existentes - citadas):
    falha(f"references/{nome} existe mas nenhum gatilho do SKILL.md a cita")

# 3. Casos de teste
etapa("evals/casos.json")
try:
    casos = json.loads((RAIZ / "evals" / "casos.json").read_text(encoding="utf-8"))["casos"]
except Exception as e:  # JSON inválido ou sem a chave 'casos'
    falha(f"casos.json inválido: {e}")
    casos = []
ids = set()
for c in casos:
    if c.get("id") in ids:
        falha(f"id repetido: {c.get('id')}")
    ids.add(c.get("id"))
    for chave in ("deve", "nao_deve"):
        for padrao in c.get(chave, []):
            try:
                re.compile(padrao, re.I)
            except re.error as e:
                falha(f"{c.get('id')}.{chave}: regex não compila ({padrao[:40]}): {e}")

# 4. Compilação dos scripts
etapa("py_compile")
for rel in ("hooks/prompt-lint.py", "evals/rodar.py", "scripts/validar.py"):
    try:
        py_compile.compile(str(RAIZ / rel), cfile=tempfile.mktemp(suffix=".pyc"), doraise=True)
    except py_compile.PyCompileError as e:
        falha(f"{rel}: {e.msg}")

# 5. Chaves de API em arquivos rastreados
etapa("chaves de API nos arquivos rastreados")
PADROES = [
    r"sk-ant-[A-Za-z0-9\-_]{20,}",
    r"sk-proj-[A-Za-z0-9\-_]{20,}",
    r"\bAKIA[0-9A-Z]{16}\b",
    r"\bgh[pousr]_[A-Za-z0-9]{36,}\b",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
]
try:
    arquivos = subprocess.run(
        ["git", "ls-files"], cwd=RAIZ, capture_output=True, text=True, check=True
    ).stdout.splitlines()
except (OSError, subprocess.CalledProcessError):
    arquivos = [str(p.relative_to(RAIZ)) for p in RAIZ.rglob("*") if p.is_file() and ".git" not in p.parts]
for rel in arquivos:
    if rel == "hooks/prompt-lint.py":  # contém os padrões de detecção, não chaves
        continue
    p = RAIZ / rel
    try:
        conteudo = p.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    for padrao in PADROES:
        if re.search(padrao, conteudo):
            falha(f"possível chave em {rel} (padrão {padrao[:20]}...)")

print()
if erros:
    print(f"{len(erros)} falha(s).")
    sys.exit(1)
print("Tudo certo.")
