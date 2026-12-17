#!/usr/bin/env python3
"""Uniformiza o cabeçalho das normas: um só título, uma só ementa (com os links) e o preâmbulo.

Regra (decisão de Leo, 16/12/2026): depois do título (# ...) vem uma única linha de ementa
(`> **Ementa:** ...` ou `> **Súmula:** ...`), com os links da norma, e então o preâmbulo
("O PRESIDENTE DA REPÚBLICA...", "Considerando...") e as notas de cabeçalho. A epígrafe do original
("LEI Nº 15.022, DE 13 DE NOVEMBRO DE 2024") e o parágrafo de ementa copiado do original
repetem o título e a ementa e saem; a ementa que fica é a do original (com os links), na linha `> **Ementa:**`.

Uso:
  python scripts/uniformizar_cabecalho.py              # relata o que mudaria (não grava)
  python scripts/uniformizar_cabecalho.py --aplicar    # grava em normas/
  python scripts/uniformizar_cabecalho.py ARQ.md ...   # só estes arquivos (com --aplicar para gravar)

Como módulo: `corrigir(texto_do_arquivo) -> (texto_novo, relatorio)` (usado por importar_ctresb.py).
O `validar.py` aponta como erro o cabeçalho que ainda repete a epígrafe ou a ementa.
"""
import difflib
import glob
import os
import re
import sys
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPIGRAFE = re.compile(r"^[\s*_]*(LEI|DECRETO|RESOLU|PORTARIA|INSTRU|MEDIDA|EMENDA|DELIBERA|NORMA|CONSTITUI|ATO|ORDEM|CIRCULAR|DESPACHO|PROVIMENTO)", re.I)
FIM_CABECALHO = re.compile(r"(#{2,6} |\*\*Art|- \*\*|\|)")
FECHO_PREAMBULO = re.compile(r"[\s*_]*(RESOLVE|RESOLVEM|DECRETA|DETERMINA)\b[\s:*_]*$", re.I)
PREAMBULO = re.compile(r"^[\s*_-]*(considerando|\*\*(art|disposi|preâmbulo)|disposi|art\.|o presidente|a presidenta|o conselho|o diretor|"
                       r"o ministro|as mesas|a mesa|os ministros|resolve|decreta|o governador|a governadora|o congresso)", re.I)
NOTA = re.compile(r"^\s*\*?\((?!Vig)[^\n]*\)\*?(\s+#[\w-]+)?\s*$")


def simples(t):
    t = re.sub(r"\[\[[^|\]]*\|([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[\[([^\]]*)\]\]", r"\1", t)
    t = unicodedata.normalize("NFKD", re.sub(r"[*_`]", "", t).casefold())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if not unicodedata.combining(c))).strip()


def _tira_destaque(t):
    t = t.strip()
    m = re.fullmatch(r"\*{1,3}(.+?)\*{1,3}", t)
    return m.group(1) if m and "*" not in m.group(1).replace("**", "") else t


def corrigir(texto):
    """Devolve (texto_novo, relatorio); relatorio é None se nada mudou."""
    m = re.match(r"---\n.*?\n---\n", texto, re.S)
    if not m:
        return texto, None
    fm, corpo = texto[:m.end()], texto[m.end():]
    numero = re.search(r'^numero: "?([^"\n]*)"?', fm, re.M)
    digitos = re.sub(r"\D", "", numero.group(1)) if numero else ""
    linhas = corpo.split("\n")
    h1 = next((i for i, l in enumerate(linhas) if l.startswith("# ")), None)
    if h1 is None:
        return texto, None
    fim = h1 + 1
    while fim < len(linhas) and not FIM_CABECALHO.match(linhas[fim]) and not FECHO_PREAMBULO.match(linhas[fim]):
        fim += 1
    b, cand = None, []
    for k in range(h1 + 1, fim):
        l = linhas[k]
        if not l.strip():
            continue
        if re.match(r"> \*\*(Súmula|Ementa)", l):
            b = k if b is None else b
            continue
        if l.startswith(">") or l.startswith("**Preâmbulo"):
            continue
        cand.append(k)
    epigrafes, last = [], -1
    for idx, k in enumerate(cand):
        l = linhas[k]
        p = simples(l)
        if (EPIGRAFE.match(l) and len(p) < 170 and digitos and digitos in re.sub(r"\D", "", l.replace(".", "").replace(",", " "))
                and not re.search(r"\b(considerando|resolve|decreta)\b", p)):
            epigrafes.append(k)
            last = idx
    ementa_txt = re.sub(r"^> \*\*[^*]*\*\*\s*", "", linhas[b]) if b is not None else ""
    pb, dups, i, nota = simples(ementa_txt), [], last + 1 if epigrafes else 0, False
    while i < len(cand) and pb:
        k = cand[i]
        l = linhas[k]
        if re.fullmatch(r"\s*\d{1,2}\s*", l):
            i += 1
            continue
        if not dups and (NOTA.match(l) or l.lstrip().startswith("*(") or (nota and l.rstrip().endswith(")*"))):
            nota = not l.rstrip().endswith(")*")
            i += 1
            continue
        nota = False
        if PREAMBULO.match(l):
            break
        p = simples(l)
        r = difflib.SequenceMatcher(None, pb, p, autojunk=False).ratio() if len(pb) < 2500 and len(p) < 2500 else 0
        if not dups and r < 0.6 and len(p) < 40:
            i += 1          # elemento de cabeçalho curto (ex.: "Mensagem de veto"): fica
            continue
        if (epigrafes and not dups) or r >= 0.6:
            dups.append(k)
            i += 1
            if not epigrafes:
                continue
        else:
            break
    if not epigrafes and not dups:
        return texto, None
    novo = list(linhas)
    if dups and b is not None:
        rotulo = re.match(r"> \*\*([^*]*)\*\*", linhas[b]).group(1)
        nova = " ".join(_tira_destaque(linhas[k]) for k in dups)
        if ementa_txt.count("[[") <= nova.count("[["):
            novo[b] = f"> **{rotulo}** {nova}"
    sai = set(epigrafes) | set(dups)
    corpo_novo = re.sub(r"\n{3,}", "\n\n", "\n".join(l for k, l in enumerate(novo) if k not in sai))
    return fm + corpo_novo, {"epigrafe": [linhas[k][:80] for k in epigrafes], "ementa": [linhas[k][:80] for k in dups]}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    aplicar = "--aplicar" in sys.argv
    arquivos = [a if os.path.isabs(a) or os.path.exists(a) else os.path.join(RAIZ, "normas", a) for a in args] \
        or sorted(glob.glob(os.path.join(RAIZ, "normas", "*.md")) + glob.glob(os.path.join(RAIZ, "normas", "auxiliares", "*.md")))
    n = 0
    for f in arquivos:
        texto = open(f, encoding="utf-8").read()
        novo, rel = corrigir(texto)
        if rel:
            n += 1
            if aplicar:
                open(f, "w", encoding="utf-8").write(novo)
            else:
                print(os.path.basename(f), rel)
    print(f"{n} norma(s) {'corrigida(s)' if aplicar else 'com cabeçalho repetido'}")


if __name__ == "__main__":
    main()
