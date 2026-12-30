#!/usr/bin/env python3
"""Valida a base de legislação em Markdown.

Uso:
  python scripts/validar.py                 # valida todas as normas
  python scripts/validar.py --tags          # regrava tags.md com as tags do frontmatter
  python scripts/validar.py --afetados NORMA
        # lista, em outras normas, os links que apontam para dispositivos
        # revogados ou alterados da NORMA (ex.: decreto-estadual-9541-2025)

Verificações (erro = código de saída 1):
  - nenhuma tag temática no corpo (só #revogado, #redacao-alterada, #incluido, #inconstitucional, #anexo-pendente)
  - frontmatter com os campos obrigatórios e 'situacao' válida (normas/, normas/anexos/ e normas/comentarios/)
  - consultas/*.json em JSON válido e consultas/uso-normas.csv com uso válido e sem norma repetida
    (aviso: norma sem linha na planilha)
  - frontmatter em YAML válido (só com PyYAML instalado: pip install pyyaml); o GitHub não exibe o arquivo se não for
  - comentários oficiais (normas/comentarios/): cada ID "X_coment" corresponde a um dispositivo X da norma_mae
  - nome do arquivo igual ao campo 'arquivo'
  - IDs {#...} únicos no arquivo
  - cabeçalho sem repetição: o título (# ...) e a ementa (> **Ementa:** ou **Súmula:**) aparecem uma vez só; epígrafe
    ("LEI Nº 15.022, DE ...") e parágrafo de ementa copiados do original, depois do título, são erro
  - rótulo "**Art. N..." coerente com o ID "artN..."
  - links internos [[#id]] e links entre normas [[norma#id]] apontando para IDs existentes
  - relações recíprocas: se A 'altera'/'revoga' B e B está na base, B precisa ter A em 'alterado_por'/'revogado_por'
Avisos (não bloqueiam):
  - normas citadas que ainda não estão na base (links pendentes)
"""
import re, sys, glob, os, collections, unicodedata
from numeracao_titulos import formatar_titulo
try:
    import yaml  # PyYAML, opcional: confere se o frontmatter é YAML válido (o GitHub recusa o arquivo se não for)
except ImportError:
    yaml = None

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, "normas")
OBRIGATORIOS = ["norma", "arquivo", "tipo", "esfera", "numero", "ano", "ementa", "situacao",
                "regulamenta", "altera", "alterado_por", "revoga", "revogado_por", "cita", "tags", "fonte"]
OBRIGATORIOS_ANEXO = ["anexo", "norma_mae", "arquivo", "tipo_anexo", "estudo", "atividades", "modalidades", "tags"]
OBRIGATORIOS_COMENT = ["documento", "norma_mae", "arquivo", "tipo_documento", "autor", "data", "natureza", "tags", "fonte"]
SITUACOES = {"vigente", "revogada"}


# Tags temáticas ficam só no frontmatter; no corpo, só as de controle.
TAGS_CONTROLE = {"revogado", "redacao-alterada", "incluido", "inconstitucional", "anexo-pendente"}
TAG_CORPO = re.compile(r"(?<![\w/&|#`])#([a-z0-9][a-z0-9-]*)(?![\w-])")


def carregar():
    normas = {}
    for f in sorted(glob.glob(os.path.join(PASTA, "*.md")) + glob.glob(os.path.join(PASTA, "anexos", "*.md"))
                    + glob.glob(os.path.join(PASTA, "comentarios", "*.md")) + glob.glob(os.path.join(PASTA, "auxiliares", "*.md"))):
        with open(f, encoding="utf-8") as entrada:
            t = entrada.read()
        if not t.startswith("---\n"):
            normas[os.path.basename(f)[:-3]] = {"fm": {}, "corpo": t, "erro_fm": True}
            continue
        if "\n---\n" not in t[4:]:
            normas[os.path.basename(f)[:-3]] = {"fm": {}, "corpo": t, "erro_fm": True}
            continue
        fm_txt, corpo = t[4:].split("\n---\n", 1)
        fm = {}
        for linha in fm_txt.splitlines():
            m = re.match(r"^([a-z_]+): ?(.*)$", linha)
            if m:
                fm[m.group(1)] = m.group(2)
        erro_yaml = None
        if yaml:
            try:
                yaml.safe_load(fm_txt)
            except yaml.YAMLError as e:
                erro_yaml = str(getattr(e, "problem", None) or e).strip()
                if getattr(e, "problem_mark", None):
                    erro_yaml += f" (linha {e.problem_mark.line + 2} do arquivo)"
        normas[os.path.basename(f)[:-3]] = {"fm": fm, "corpo": corpo, "erro_fm": False, "erro_yaml": erro_yaml,
                                             "auxiliar": os.path.basename(os.path.dirname(f)) == "auxiliares", "texto": t}
    return normas


def lista(valor):
    return re.findall(r"\[\[([a-z0-9-]+)", valor or "")


def ids_de(corpo):
    return re.findall(r"\{#([\w-]+)\}", corpo)


def validar_consultas(normas):
    """Arquivos de consultas/ lidos pela publicação do site (montar_biblioteca.py) e pelo Worker.
    JSON inválido derruba o deploy; normas sem linha em uso-normas.csv viram "ambos" na busca por sentido."""
    import csv, json
    erros, avisos = [], []
    pasta = os.path.join(RAIZ, "consultas")
    for f in sorted(glob.glob(os.path.join(pasta, "*.json"))):
        try:
            with open(f, encoding="utf-8") as e:
                json.load(e)
        except ValueError as ex:
            erros.append(f"consultas/{os.path.basename(f)}: JSON inválido ({ex}); a publicação do site falha")
    caminho = os.path.join(pasta, "uso-normas.csv")
    if os.path.exists(caminho):
        with open(caminho, encoding="utf-8-sig", newline="") as e:
            linhas = list(csv.DictReader(e, delimiter=";"))
        vistos = collections.Counter(l.get("slug", "") for l in linhas)
        for l in linhas:
            if (l.get("uso") or "").strip().lower() not in ("norma", "dispositivo", "ambos"):
                erros.append(f"consultas/uso-normas.csv: uso inválido {l.get('uso')!r} em {l.get('slug')} (norma, dispositivo ou ambos)")
        erros += [f"consultas/uso-normas.csv: {s} repetida ({c} linhas)" for s, c in vistos.items() if c > 1]
        principais = [n for n, d in normas.items() if "norma_mae" not in d["fm"] and not d["erro_fm"] and not d.get("auxiliar")]
        faltam = [n for n in principais if n not in vistos]
        if faltam:
            avisos.append(f"consultas/uso-normas.csv: {len(faltam)} norma(s) sem linha (contam como 'ambos' na busca por sentido): {', '.join(faltam[:10])}")
    e2, a2 = validar_notas_verdes(normas, os.path.join(pasta, "notas-verdes.json"))
    return erros + e2, avisos + a2


def validar_notas_verdes(normas, caminho):
    """Expressão em verde sob o título: toda norma vigente (não auxiliar) sem nome popular tem uma."""
    import json
    try:
        with open(caminho, encoding="utf-8") as e:
            notas = json.load(e)
    except (OSError, ValueError):
        return ["consultas/notas-verdes.json ausente ou inválido; o gerar_html.py falha"], []
    devem = {n for n, d in normas.items() if not d["erro_fm"] and "norma_mae" not in d["fm"] and not d.get("auxiliar")
             and d["fm"].get("situacao") == "vigente" and not (d["fm"].get("nomes_alternativos") or "").strip("[] ")}
    erros = [f"consultas/notas-verdes.json: expressão vazia em {n}" for n, x in notas.items() if not str(x).strip()]
    avisos = []
    for rotulo, ns in (("sem nome popular nem nota verde", devem - set(notas)),
                       ("com nota verde sobrando (revogada, auxiliar, com nome popular ou fora da base)", set(notas) - devem)):
        if ns:
            avisos.append(f"consultas/notas-verdes.json: {len(ns)} norma(s) {rotulo}: {', '.join(sorted(ns)[:10])}")
    return erros, avisos

EPIGRAFE = re.compile(r"^[\s*_]*(LEI|DECRETO|RESOLU|PORTARIA|INSTRU|MEDIDA|EMENDA|DELIBERA|NORMA|CONSTITUI|ATO|ORDEM|CIRCULAR|DESPACHO|PROVIMENTO)", re.I)
FIM_CABECALHO = re.compile(r"(#{2,6} |\*\*Art|- \*\*|\|)")


def _simples(t):
    t = re.sub(r"\[\[[^|\]]*\|([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[\[([^\]]*)\]\]", r"\1", t)
    t = unicodedata.normalize("NFKD", re.sub(r"[*_`]", "", t).casefold())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if not unicodedata.combining(c))).strip()


def cabecalho_repetido(fm, corpo):
    """Epígrafe e ementa copiadas do original, repetindo o título e a ementa do cabeçalho (padrão: um só de cada)."""
    linhas = corpo.split("\n")
    h1 = next((i for i, l in enumerate(linhas) if l.startswith("# ")), None)
    if h1 is None:
        return []
    digitos = re.sub(r"\D", "", str(fm.get("numero", "")))
    ementa, achados = "", []
    for l in linhas[h1 + 1:]:
        if FIM_CABECALHO.match(l) or re.match(r"[\s*_]*(RESOLVE|RESOLVEM|DECRETA|DETERMINA)\b[\s:*_]*$", l, re.I):
            break          # fim do cabeçalho: artigo, título ou fecho do preâmbulo
        m = re.match(r"> \*\*(Súmula|Ementa)[^*]*\*\*\s*(.*)", l)
        if m and not ementa:
            ementa = _simples(m.group(2)); continue
        if not l.strip() or l.startswith(">") or l.startswith("**Preâmbulo"):
            continue
        p = _simples(l)
        if EPIGRAFE.match(l) and len(p) < 170 and digitos and digitos in re.sub(r"\D", "", l.replace(".", "").replace(",", " ")) \
                and not re.search(r"\b(considerando|resolve|decreta)\b", p):
            achados.append("epígrafe repetida (o título já a traz)")
        elif ementa and len(p) >= 25 and (p == ementa or p.startswith(ementa) or ementa.startswith(p)) \
                and not re.match(r"[\s*_-]*considerando", l, re.I):
            achados.append("ementa repetida (a ementa do cabeçalho já a traz)")
    return achados


def validar_papel(normas):
    """Normas auxiliares (só alteram ou revogam outras): ficam em normas/auxiliares/, sem tags e com
    papel: auxiliar. Norma nova em normas/ que o critério classifica como auxiliar gera aviso."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("classificar_normas", os.path.join(RAIZ, "scripts", "classificar_normas.py"))
    cl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cl)
    erros, avisos = [], []
    for n, d in normas.items():
        if d["erro_fm"] or "norma_mae" in d["fm"]:
            continue
        if d.get("auxiliar"):
            if tags_fm(d["fm"]):
                erros.append(f"{n}: norma auxiliar não tem tags (normas/auxiliares/)")
            if d["fm"].get("papel", "").strip() != "auxiliar":
                erros.append(f"{n}: norma em normas/auxiliares/ precisa de 'papel: auxiliar' no frontmatter")
        elif cl.classificar(d["texto"])[0] == "auxiliar":
            avisos.append(f"{n}: parece norma auxiliar (só altera ou revoga outras); confira e rode python scripts/classificar_normas.py --aplicar")
    return erros, avisos


CAMPOS_OBSERVACAO = ["Data", "Pergunta", "Conclusão", "Fundamento", "Dispositivos"]
RE_OBSERVACAO = re.compile(r"^### (Observação (\d+) – .+?) \{#(obs\d+)\}\s*$", re.M)


def observacoes(corpo):
    """Observações de aplicação da norma: [(título, id, {campo: valor})]; None se a norma não tem a seção."""
    m = re.search(r"^## Observações de aplicação \{#observacoes-aplicacao\}\s*$(.*?)(?=^## |\Z)", corpo, re.M | re.S)
    if not m:
        return None
    partes = RE_OBSERVACAO.split(m.group(1))
    return [(partes[i], partes[i + 2], dict(re.findall(r"^- \*\*([^*]+):\*\* *(.*)$", partes[i + 3], re.M)))
            for i in range(1, len(partes), 4)]


def validar_observacoes(n, corpo):
    obs = observacoes(corpo)
    if obs is None:
        return [f"{n}: seção de observações de aplicação fora do padrão (## Observações de aplicação {{#observacoes-aplicacao}})"] \
            if re.search(r"^#+ Observaç(?:ão|ões) de aplicação", corpo, re.M) else []
    erros = [] if obs else [f"{n}: seção de observações de aplicação sem nenhuma observação no padrão"]
    for i, (titulo, ident, campos) in enumerate(obs, 1):
        if ident != f"obs{i}" or not titulo.startswith(f"Observação {i} –"):
            erros.append(f"{n}: observação {ident} fora da sequência (esperado Observação {i}, obs{i})")
        faltam = [c for c in CAMPOS_OBSERVACAO if not campos.get(c, "").strip()]
        if faltam:
            erros.append(f"{n}#{ident}: observação sem {', '.join(faltam)}")
        if campos.get("Data") and not re.fullmatch(r"\d{2}/\d{2}/\d{4}", campos["Data"].strip()):
            erros.append(f"{n}#{ident}: data da observação deve ser DD/MM/AAAA")
        if campos.get("Dispositivos") and "[[#" not in campos["Dispositivos"]:
            erros.append(f"{n}#{ident}: 'Dispositivos' precisa de link para dispositivo da própria norma")
    return erros


def texto_observacoes(normas):
    """Índice de todas as observações (observacoes.md), da mais recente para a mais antiga."""
    itens = [(o[2].get("Data", ""), n, *o) for n, d in normas.items() for o in observacoes(d["corpo"]) or []]
    itens.sort(key=lambda x: (x[1], int(x[3][3:])))
    itens.sort(key=lambda x: x[0].split("/")[::-1], reverse=True)
    linhas = ["# Observações de aplicação", "", "Gerado por `python scripts/validar.py --observacoes` a partir da seção \"Observações de aplicação\" de cada norma. "
              "Análises feitas com Leo; interpretação, não texto normativo.", "", "| Data | Norma | Observação | Pergunta |", "|---|---|---|---|"]
    linhas += [f"| {data} | {normas[n]['fm'].get('norma', n)} | [[{n}#{ident}\\|{titulo}]] | {c.get('Pergunta', '')} |"
               for data, n, titulo, ident, c in itens]
    return "\n".join(linhas) + "\n"


def validar(normas):
    erros, avisos = validar_consultas(normas)
    e2, a2 = validar_papel(normas)
    erros += e2
    avisos += a2
    ids = {n: ids_de(d["corpo"]) for n, d in normas.items()}
    for n, d in normas.items():
        fm, corpo = d["fm"], d["corpo"]
        if d["erro_fm"]:
            erros.append(f"{n}: sem frontmatter"); continue
        if d.get("erro_yaml"):
            erros.append(f"{n}: frontmatter não é YAML válido ({d['erro_yaml']}); valor com ': ' ou com aspas internas vai entre aspas, com as internas escapadas (\\\")")
        e_coment = fm.get("tipo_documento") == "comentario"
        e_anexo = "norma_mae" in fm and not e_coment
        for c in (OBRIGATORIOS_COMENT if e_coment else OBRIGATORIOS_ANEXO if e_anexo else OBRIGATORIOS):
            if c not in fm:
                erros.append(f"{n}: campo '{c}' ausente no frontmatter")
        if e_anexo:
            mae = lista(fm.get("norma_mae"))
            if not mae or mae[0] not in normas:
                erros.append(f"{n}: norma_mae {mae} não está na base")
            if "Síntese do conversor (não é texto normativo)" not in corpo:
                erros.append(f"{n}: falta a seção '## Síntese do conversor (não é texto normativo)'")
        if e_coment:
            mae = lista(fm.get("norma_mae"))
            if not mae or mae[0] not in normas:
                erros.append(f"{n}: norma_mae {mae} não está na base")
            else:
                for i in ids[n]:
                    if i.endswith("_coment") and i[:-7] not in ids[mae[0]]:
                        erros.append(f"{n}: comentário {i} sem dispositivo {i[:-7]} em {mae[0]}")
        if fm.get("arquivo") and fm["arquivo"] != n:
            erros.append(f"{n}: campo 'arquivo' ({fm['arquivo']}) difere do nome do arquivo")
        if fm.get("situacao") and fm["situacao"] not in SITUACOES:
            erros.append(f"{n}: situacao '{fm['situacao']}' inválida (use {sorted(SITUACOES)})")
        tematicas = sorted(set(TAG_CORPO.findall(re.sub(r"\{#[^}]+\}|\[\[[^\]]*\]\]|`[^`]*`|\]\([^)]*\)", "", corpo))) - TAGS_CONTROLE)
        if tematicas:
            erros.append(f"{n}: tags no corpo {tematicas[:5]}; tags temáticas ficam só no frontmatter")
        if not e_anexo and not e_coment:
            titulo = next((l[2:].split(" {#", 1)[0] for l in corpo.splitlines() if l.startswith("# ")), "")
            for campo, valor in (("norma", fm.get("norma", "")), ("título", titulo)):
                if valor != formatar_titulo(valor):
                    erros.append(f"{n}: numeração de {campo} sem a formatação correta; use {formatar_titulo(valor)!r}")
            for a in cabecalho_repetido(fm, corpo):
                erros.append(f"{n}: cabeçalho duplicado: {a}")
        erros += validar_observacoes(n, corpo)
        dup = [i for i, c in collections.Counter(ids[n]).items() if c > 1]
        if dup:
            erros.append(f"{n}: IDs duplicados {dup}")
        for rot, i in re.findall(r"\*\*Art\. (\d{1,3}(?:\.\d{3})+|\d+)(?:º|-[A-Z])?[^*]*\*\* \{#(art\d+)", corpo):
            # artigos com milhar ("Art. 1.015", CPC) têm ID sem o ponto (art1015)
            if "art" + rot.replace(".", "") != re.match(r"art\d+", i).group(0):
                erros.append(f"{n}: rótulo 'Art. {rot}' com ID '{i}'")
        for i in sorted(set(re.findall(r"\[\[#([\w-]+)", corpo)) - set(ids[n])):
            erros.append(f"{n}: link interno quebrado [[#{i}]]")
        for alvo, ancora in re.findall(r"\[\[([a-z0-9-]+)#([\w-]+)", corpo):
            if alvo in normas and ancora not in ids[alvo]:
                erros.append(f"{n}: link [[{alvo}#{ancora}]] aponta para ID inexistente")
        # Incluir também alterado_por, regulamentado_por, anexos e comentários.
        pend = sorted(set(a for a in re.findall(r"\[\[([a-z0-9-]+)", "\n".join(fm.values()) + corpo) if a not in normas))
        if pend:
            avisos.append(f"{n}: {len(pend)} norma(s) citada(s) fora da base: {', '.join(pend)}")
        for campo, reciproco in [("altera", "alterado_por"), ("revoga", "revogado_por"), ("regulamenta", "regulamentado_por")]:
            for alvo in lista(fm.get(campo)):
                if alvo in normas and n not in lista(normas[alvo]["fm"].get(reciproco)):
                    erros.append(f"{n} '{campo}' {alvo}, mas {alvo} não tem {n} em '{reciproco}'")
            for alvo in lista(fm.get(reciproco)):
                if alvo in normas and n not in lista(normas[alvo]["fm"].get(campo)):
                    erros.append(f"{n} '{reciproco}' {alvo}, mas {alvo} não tem {n} em '{campo}'")
        if fm.get("situacao") == "revogada" and not lista(fm.get("revogado_por")):
            avisos.append(f"{n}: situacao 'revogada' sem 'revogado_por'")
    return erros, avisos


def afetados(normas, alvo):
    corpo = normas[alvo]["corpo"]
    mudou = set()
    for linha in corpo.splitlines():
        if re.search(r"#revogado\b|#redacao-alterada\b", linha):
            mudou.update(re.findall(r"\{#([\w-]+)\}", linha))
    fm = normas[alvo]["fm"]
    autoras = set(lista(fm.get("alterado_por")) + lista(fm.get("revogado_por")))  # quem alterou já aponta de propósito
    achou = False
    for n, d in normas.items():
        if n == alvo or n in autoras:
            continue
        for ancora in re.findall(r"\[\[" + re.escape(alvo) + r"#([\w-]+)", d["corpo"]):
            if ancora in mudou or any(ancora.startswith(m + "_") for m in mudou):
                print(f"{n} -> [[{alvo}#{ancora}]] (dispositivo revogado ou alterado)")
                achou = True
    if not achou:
        print("Nenhuma outra norma aponta para dispositivos revogados/alterados de", alvo)


def tags_fm(fm):
    return [t.strip().strip("\"'") for t in (fm.get("tags") or "").strip("[]").split(",") if t.strip()]


def gerar_tags(normas):
    # As tags ficam só no frontmatter (tabela de propriedades); o corpo não leva tags temáticas.
    uso = collections.Counter()
    for d in normas.values():
        uso.update(set(tags_fm(d["fm"])))
    linhas = ["# Tags da base", "", "Gerado por `python scripts/validar.py --tags` a partir do campo `tags` do frontmatter. Formato: minúsculas, sem acento, singular, hífen entre palavras.", "",
              "| Tag | Normas que usam |", "|---|---|"]
    linhas += [f"| `#{t}` | {c} |" for t, c in sorted(uso.items())]
    open(os.path.join(RAIZ, "tags.md"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
    print(f"tags.md gravado com {len(uso)} tags")


if __name__ == "__main__":
    normas = carregar()
    if "--tags" in sys.argv:
        gerar_tags(normas); sys.exit(0)
    if "--observacoes" in sys.argv:
        with open(os.path.join(RAIZ, "observacoes.md"), "w", encoding="utf-8") as e:
            e.write(texto_observacoes(normas))
        print("observacoes.md gravado"); sys.exit(0)
    if "--afetados" in sys.argv:
        afetados(normas, sys.argv[sys.argv.index("--afetados") + 1]); sys.exit(0)
    erros, avisos = validar(normas)
    for a in avisos:
        print("AVISO:", a)
    for e in erros:
        print("ERRO: ", e)
    n_anexos = sum("tipo_anexo" in d["fm"] for d in normas.values())
    n_coment = sum(d["fm"].get("tipo_documento") == "comentario" for d in normas.values())
    print(f"\n{len(normas)} documentos ({len(normas)-n_anexos-n_coment} normas, "
          f"{n_anexos} anexos, {n_coment} comentários), {len(erros)} erro(s), {len(avisos)} aviso(s)")
    sys.exit(1 if erros else 0)
