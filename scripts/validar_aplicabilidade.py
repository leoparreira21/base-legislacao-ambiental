#!/usr/bin/env python3
"""Valida fichas consultas/aplicabilidade contra as normas Markdown da base."""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FICHAS = ROOT / "consultas" / "aplicabilidade"
NORMS = ROOT / "normas"
ALLOWED_PAPEL = {"exigencia_direta", "procedimento", "referencia_tecnica", "diretriz_geral", "ato_interno", "fora_do_escopo"}
ALLOWED_ASPECT = {"licenciamento", "localizacao_zoneamento", "app_vegetacao", "reserva_legal_car", "unidade_conservacao", "fauna", "agua_superficial", "agua_subterranea", "outorga", "efluentes", "residuos", "solo_contaminacao", "emissoes_ar", "ruido", "produtos_perigosos", "agrotoxicos", "risco_acidentes", "patrimonio_cultural", "seguranca_trabalho", "compensacao_taxas", "infracoes_sancoes", "outro"}
ALLOWED_PHASE = {"LP", "LI", "LO", "renovacao", "fiscalizacao"}
ALLOWED_WEIGHT = {"decisivo", "importante", "complementar"}
ALLOWED_REL = {"complementa", "regulamenta", "mais_especifica_que", "mais_restritiva_que", "substitui", "depende_de"}

def norm_text(s):
    s = re.sub(r"\[\[([^]|]+)(?:\|([^]]+))?\]\]", lambda m: m.group(2) or m.group(1), s)
    s = re.sub(r"[*_~`]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def devices(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    out = {}
    for i, line in enumerate(lines):
        m = re.search(r"\{#([^}]+)\}", line)
        if not m:
            continue
        did = m.group(1)
        if not (did.startswith("art") or did.startswith("anexo")):
            continue
        raw = line.split("}", 1)[1].strip() if "}" in line else ""
        # Continuation lines are kept so snippets may cite the full caput.
        j = i + 1
        extra = []
        while j < len(lines) and not re.search(r"\{#[^}]+\}", lines[j]) and not lines[j].startswith("###### "):
            if lines[j].strip() and not lines[j].startswith("#"):
                extra.append(lines[j].strip())
            j += 1
        out[did] = norm_text(" ".join([raw] + extra))
    return out

def articles(path):
    vals = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("###### Art"):
            m = re.search(r"\{#([^}]+)\}", line)
            if m: vals.append(m.group(1))
    return vals

def fail(msg):
    print("ERRO:", msg)

def article_root(did):
    m = re.match(r"(art\d+(?:-[a-z])?)", did)
    return m.group(1) if m else did

def main():
    errors = []
    if not FICHAS.exists():
        print("Nenhuma ficha em", FICHAS)
        return 0
    all_text = []
    for fp in sorted(FICHAS.glob("*.json")):
        try: d = json.loads(fp.read_text(encoding="utf-8"))
        except Exception as e:
            errors.append(f"{fp.name}: JSON inválido: {e}"); continue
        required = {"formato", "norma", "norma_sha256", "data_leitura", "papel", "resumo", "territorio", "atividades", "sinais", "aplicacoes", "nao_se_aplica", "relacoes", "artigos_sem_efeito_no_caso", "duvidas"}
        missing = required - d.keys()
        if missing: errors.append(f"{fp.name}: campos ausentes {sorted(missing)}")
        slug = fp.stem
        if d.get("formato") != "aplicabilidade/1": errors.append(f"{fp.name}: formato")
        if d.get("norma") != slug: errors.append(f"{fp.name}: norma não corresponde ao nome do arquivo")
        src = NORMS / f"{slug}.md"
        if not src.exists(): errors.append(f"{fp.name}: norma ausente"); continue
        if d.get("norma_sha256") != hashlib.sha256(src.read_bytes()).hexdigest(): errors.append(f"{fp.name}: norma_sha256 divergente")
        if d.get("papel") not in ALLOWED_PAPEL: errors.append(f"{fp.name}: papel inválido")
        if len(str(d.get("resumo", "")).split()) > 60: errors.append(f"{fp.name}: resumo com mais de 60 palavras")
        if not isinstance(d.get("atividades"), list) or not isinstance(d.get("sinais"), list): errors.append(f"{fp.name}: atividades/sinais devem ser listas")
        normdev = devices(src); arts = set(articles(src)); covered = []
        for a in d.get("aplicacoes", []):
            if not isinstance(a, dict): errors.append(f"{fp.name}: aplicação não é objeto"); continue
            for k in ("aspecto", "quando", "exige", "fase", "peso", "depende_de", "dispositivos", "trecho"):
                if k not in a: errors.append(f"{fp.name}: aplicação sem {k}")
            if a.get("aspecto") not in ALLOWED_ASPECT: errors.append(f"{fp.name}: aspecto inválido {a.get('aspecto')}")
            if a.get("peso") not in ALLOWED_WEIGHT: errors.append(f"{fp.name}: peso inválido")
            if any(x not in ALLOWED_PHASE for x in a.get("fase", [])): errors.append(f"{fp.name}: fase inválida")
            for did in a.get("dispositivos", []):
                covered.append(did)
                if did not in normdev: errors.append(f"{fp.name}: dispositivo inexistente {did}")
            cited = " ".join(normdev.get(x, "") for x in a.get("dispositivos", []))
            trecho = norm_text(str(a.get("trecho", "")))
            if trecho and trecho not in cited: errors.append(f"{fp.name}: trecho não está nos dispositivos citados ({a.get('dispositivos')})")
            all_text.extend([(fp.name, str(a.get("quando", ""))), (fp.name, str(a.get("exige", "")))])
        sem = d.get("artigos_sem_efeito_no_caso", [])
        covered.extend(sem)
        if len(covered) != len(set(covered)): errors.append(f"{fp.name}: artigo repetido entre aplicações/sem efeito")
        covered_roots = {article_root(x) for x in covered if x.startswith("art")}
        if covered_roots != arts: errors.append(f"{fp.name}: cobertura de artigos divergente; faltam {sorted(arts-covered_roots)}, desconhecidos {sorted(covered_roots-arts)}")
        for r in d.get("relacoes", []):
            if r.get("tipo") not in ALLOWED_REL: errors.append(f"{fp.name}: relação inválida")
    files_by_text = {}
    for fn, value in all_text:
        if value: files_by_text.setdefault(value, set()).add(fn)
    for value, fns in files_by_text.items():
        if len(fns) >= 3: errors.append(f"frase repetida em {len(fns)} normas: {value[:120]}")
    if errors:
        print("\n".join(errors)); print(f"{len(errors)} erro(s)"); return 1
    print(f"OK: {len(list(FICHAS.glob('*.json')))} fichas de aplicabilidade validadas")
    return 0

if __name__ == "__main__": sys.exit(main())
