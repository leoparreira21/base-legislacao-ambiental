"""Auditoria conservadora de revogações. Não modifica o acervo."""
import hashlib
import re
import json
import csv
import subprocess
from datetime import date
from pathlib import Path

import yaml

LINK = re.compile(r"\[\[([a-z0-9-]+)(?:#([\w-]+))?(?:\|([^\]]+))?\]\]")
ID = re.compile(r"\{#([\w-]+)\}")
VERBO = re.compile(r"\b(?:revog(?:a(?:m-se|da[s]?|do[s]?|r)?|am|ou)|torn(?:a|am)(?:-se)?\s+sem\s+efeito|ficam?\s+sem\s+efeito)\b", re.I)
GENERICO = re.compile(r"disposiç(?:ões|ão)\s+(?:em\s+)?contrári[ao]s?", re.I)
REMISSAO = re.compile(r"conforme|nos termos|de acordo com|critérios|observad[oa]s?|previst[oa]s?", re.I)
PARCIAL = re.compile(r"\b(?:arts?\.|artigos?|incisos?|parágrafos?|alíneas?|itens?|anexos?|§|somente|apenas|no que (?:se )?refere|quanto a|relativ[oa]s? (?:a|à|ao)|no tocante)\b|§", re.I)
EDITORIAL = re.compile(r"^#{1,6}\s+(?:Notas de transcrição|Histórico de alterações|Relação com|Síntese|Comentários|Comparação|Correspondência)", re.I)


def links(text):
    return [(m[0], m[1]) for m in LINK.findall(text or "")]


def norm(text):
    text = LINK.sub(lambda m: m[3] or m[1], text)
    return " ".join(text.split())


def fingerprint(record):
    return hashlib.sha256(json.dumps({k: v for k, v in record.items()
        if k not in ("revisao",)}, sort_keys=True, ensure_ascii=False,
        separators=(",", ":")).encode()).hexdigest()


def nodes(body):
    """Segmenta por ID, excluindo citações históricas e seções editoriais."""
    result, current = {}, None
    editorial = False
    for line in body.splitlines():
        if EDITORIAL.match(line):
            editorial, current = True, None
        if editorial:
            continue
        if line.lstrip().startswith(">") or line.lstrip().startswith("Alterações:"):
            continue
        match = ID.search(line)
        if match:
            current = match[1]
            if "_alt" in current or current.endswith("_coment"):
                current = None
                continue
            result[current] = line[match.end():].strip()
        elif current and not line.startswith("# "):
            result[current] += "\n" + line
    return result


def operative(text):
    """Retira notas editoriais de compilação e redações históricas."""
    text = re.sub(r"~~.*?~~", "", text, flags=re.S)
    text = re.sub(r"\*?\((?:Revogad[oa]s?|Redação dada|Incluíd[oa]s?)\s+(?:pel[oa]|por).*?\)\*?", "", text, flags=re.I|re.S)
    return text


def clauses(body):
    """Candidatos por segmento; nunca deduz revogação por tema ou hierarquia."""
    for anchor, raw in nodes(body).items():
        text = operative(raw)
        # A relação precisa ocorrer depois do verbo, não em uma remissão precedente.
        m = VERBO.search(text)
        if not m:
            # Listas de revogação: filhos examinados pelo chamador.
            continue
        tail = text[m.end():]
        yield anchor, text, tail, links(tail)


def parse_date(value):
    try:
        return date.fromisoformat(str(value))
    except (ValueError, TypeError):
        return None


def audit(normas, records, today=None, csv_rows=(), catalog=(), strict=False,
          changed=None, changed_pairs=(), baseline=None):
    today = today or date.today()
    changed = set(changed or ())
    changed_pairs = set(changed_pairs)
    findings = []
    main = {n: d for n, d in normas.items()
            if "norma_mae" not in d["fm"] and not d.get("erro_fm")}
    fms = {n: d["fm"] for n, d in main.items()}
    nd = {n: nodes(d["corpo"]) for n, d in main.items()}
    evidence = {}
    def add(code, a, b, msg, review=False, force=False):
        blocking = force or strict or a in changed or b in changed or (a,b) in changed_pairs
        findings.append(dict(codigo=code, revogadora=a, afetada=b,
            mensagem=msg, revisao=review, bloqueia=blocking))
    def relation(a, field, b):
        return any(t == b for t, _ in links(fms.get(a, {}).get(field, "")))
    total = {(a,b) for a,fm in fms.items() for b,_ in links(fm.get("revoga"))}
    total |= {(a,b) for b,fm in fms.items() for a,_ in links(fm.get("revogado_por"))}
    for rec in records:
        if not isinstance(rec, dict):
            add("REV003", "", "", "Registro não é objeto", force=True)
            continue
        a,b = rec.get("norma_revogadora"),rec.get("norma_afetada")
        if not isinstance(a,str) or not isinstance(b,str) or not a or not b:
            add("REV003","","","Identidade de norma ausente",force=True)
            continue
        key = a,b
        if key in evidence:
            add("REV003",a,b,"Par duplicado no registro",force=True)
            continue
        evidence[key] = rec
    for a,b in sorted(total - evidence.keys()):
        add("REV001",a,b,"Revogação total sem evidência estruturada")
    for a,b in sorted(total | evidence.keys()):
        r = evidence.get((a,b), {})
        scope = r.get("alcance")
        basis = r.get("fundamento")
        marked = (a,b) in total
        target_ids = r.get("dispositivos_afetados", [])
        if not isinstance(target_ids,list) or not all(isinstance(i,str) for i in target_ids):
            add("REV003",a,b,"IDs afetados inválidos",force=True)
            target_ids = []
        partial = scope == "parcial"
        approved = r.get("revisao") or {}
        approved = isinstance(approved,dict) and bool(approved.get("por") and
            approved.get("justificativa") and parse_date(approved.get("data")) and
            approved.get("hash_evidencia") == fingerprint(r))
        if not r:
            approved = False
        matches = []
        for anchor, raw in nd.get(a, {}).items():
            clean = operative(raw)
            if any(t == b for t,_ in links(clean)) and REMISSAO.search(clean) and not VERBO.search(clean):
                matches.append(anchor)
        if marked and matches and not approved:
            add("REV004",a,b,"Remissão possivelmente incompatível: "+", ".join(matches),True)
        if not r:
            continue
        if a == b or (a in fms and b in fms and
                parse_date(fms[a].get("data_assinatura")) and parse_date(fms[b].get("data_assinatura")) and
                parse_date(fms[a]["data_assinatura"]) < parse_date(fms[b]["data_assinatura"])):
            add("REV007",a,b,"Cronologia ou identidade exige conferência",True)
        if scope not in ("total","parcial") or basis not in ("expresso","incompatibilidade","regulamentacao_integral"):
            add("REV005",a,b,"Alcance ou fundamento indeterminado",True)
        if basis != "expresso" and not approved:
            add("REV005",a,b,"Revogação não expressa exige análise humana fundamentada",True)
        if partial and (marked or not target_ids and not r.get("limitacao_material")):
            add("REV002",a,b,"Revogação parcial registrada como total ou sem delimitação")
        if scope == "total" and (target_ids or r.get("limitacao_material")):
            add("REV002",a,b,"Alcance total contradiz delimitação parcial")
        publication = r.get("publicacao") or {}
        source_ok = (isinstance(publication,dict) and publication.get("veiculo") and
            publication.get("numero") and parse_date(publication.get("data")) and
            r.get("fonte_oficial") and r.get("estado_verificacao") == "conferida")
        if not source_ok:
            add("REV001",a,b,"Publicação oficial ainda não conferida")
        effect = parse_date(r.get("data_efeito"))
        if not effect or (isinstance(publication,dict) and parse_date(publication.get("data")) and effect < parse_date(publication["data"])):
            add("REV007",a,b,"Data de efeito ausente ou anterior à publicação",True)
        future = effect is not None and effect > today
        if future and (marked or (partial and relation(a,"altera",b))):
            add("REV007",a,b,"Efeito futuro registrado como já aplicado")
        valid = False
        evs = r.get("evidencias", [])
        if not isinstance(evs,list):
            evs = []
        for ev in evs:
            if not isinstance(ev,dict):
                add("REV003",a,b,"Evidência inválida")
                continue
            n,anchor,quote = ev.get("norma"),ev.get("dispositivo"),ev.get("trecho")
            if not isinstance(n,str) or not isinstance(anchor,str) or not isinstance(quote,str):
                add("REV003",a,b,"Campos da evidência inválidos")
                continue
            raw = operative(nd.get(n,{}).get(anchor,""))
            if not quote.strip() or norm(quote) not in norm(raw):
                add("REV003",a,b,"Trecho ausente no dispositivo normativo "+anchor)
                continue
            if n != a:
                continue
            if basis == "expresso":
                m = VERBO.search(raw)
                parents = [v for i,v in nd.get(a,{}).items()
                    if anchor.startswith(i+"_") and VERBO.search(operative(v))]
                if not m and not parents:
                    continue
                tail = raw[m.end():] if m else raw
                direct = [(t,i) for t,i in links(tail) if t == b]
                if not direct:
                    continue
                # A cláusula genérica não prova um alvo específico.
                if GENERICO.search(tail) and not approved:
                    add("REV005",a,b,"Cláusula genérica exige revisão",True)
                if scope == "total" and (any(i for _,i in direct) or PARCIAL.search(LINK.sub("",tail))) and not approved:
                    add("REV002",a,b,"Cláusula contém delimitação de dispositivo/matéria")
                if partial and target_ids and any(i and i not in target_ids for _,i in direct):
                    add("REV002",a,b,"Âncora citada diverge dos IDs afetados")
            valid = True
        if not valid:
            add("REV003",a,b,"Nenhum trecho normativo sustenta o vínculo declarado")
        if r.get("revisao") and not approved:
            add("REV005",a,b,"Revisão ausente, incompleta ou invalidada pelo hash",True)
        if b not in fms:
            add("REV009",a,b,"Alvo fora do acervo: conferir publicação e extensão",True)
        if not future and effect and valid and source_ok and scope == "total":
            if not marked or (b in fms and fms[b].get("situacao") != "revogada"):
                add("REV006",a,b,"Revogação total eficaz não refletida na situação")
        if marked and b in fms and fms[b].get("situacao") != "revogada":
            add("REV006",a,b,"Vínculo total com norma vigente")
        if partial and not future and b in fms:
            if not relation(a,"altera",b) and a in fms or not relation(b,"alterado_por",a):
                add("REV002",a,b,"Faltam relações de alteração recíprocas")
            for i in target_ids:
                if i not in nd[b] or "#revogado" not in nd[b][i] or not any(t==a for t,_ in links(nd[b][i])):
                    add("REV009",a,b,"ID sem marca/anotação correspondente: "+i)
    for b,fm in fms.items():
        if fm.get("situacao") == "revogada" and not links(fm.get("revogado_por")):
            add("REV006","",b,"Situação revogada sem revogadora")
        for anchor, raw in nd[b].items():
            if not re.search(r"#revogado\b",raw):
                continue
            authors = [a for a,_ in links(raw) if (a,b) in evidence and
                       anchor in evidence[a,b].get("dispositivos_afetados",[])]
            if not authors:
                add("REV009","",b,"Dispositivo sem evidência estruturada: "+anchor)
    for a,d in main.items():
        for anchor, raw, tail, targets in clauses(d["corpo"]):
            if GENERICO.search(tail) and not targets:
                add("REV005",a,"","Cláusula genérica: "+anchor,True)
            for b,i in targets:
                if a==b or (a,b) in total or (a,b) in evidence or relation(a,"altera",b):
                    continue
                add("REV011",a,b,"Candidato a revogação não registrado: "+anchor,True)
    if baseline:
        for a,b in baseline:
            if b in fms and fms[b].get("situacao") == "vigente" and (a,b) not in total and a in fms and fms[a].get("situacao") == "revogada":
                r = evidence.get((a,b),{})
                # A remoção de uma relação histórica exige decisão fundamentada;
                # não supor repristinação apenas pela perda de vigência da autora.
                review = r.get("revisao") or {}
                if not (isinstance(review,dict) and review.get("hash_evidencia")==fingerprint(r) and review.get("justificativa")):
                    add("REV008",a,b,"Relação histórica removida; justificar correção ou repristinação",True)
    for rows, name in ((csv_rows,"CSV"),(catalog,"catálogo")):
        for row in rows:
            b = row.get("slug")
            if b in fms and row.get("situacao") != fms[b].get("situacao"):
                add("REV010","",b,"Situação divergente no "+name)
    return findings


def run(root, normas, base=None, strict=False, catalog=False):
    root=Path(root)
    path="consultas/evidencias-revogacoes.json"
    data=json.loads((root/path).read_text(encoding="utf-8"))
    if data.get("versao") != 1 or not isinstance(data.get("registros"),list):
        raise ValueError("Banco de evidências inválido")
    changed, pairs, baseline = set(), set(), set()
    if base:
        def git(*args):
            return subprocess.check_output(["git",*args],cwd=root,text=True,encoding="utf-8")
        files=git("diff","--name-only",base,"--").splitlines()
        changed={Path(p).stem for p in files if p.startswith("normas/") and p.endswith(".md")}
        # Inclui novos arquivos ainda não rastreados em execução local.
        changed.update(Path(p).stem for p in git("ls-files","--others","--exclude-standard","normas").splitlines() if p.endswith(".md"))
        try:
            old=json.loads(git("show",base+":"+path)).get("registros",[])
        except subprocess.CalledProcessError:
            old=[]
        def index(rs):
            return {(r["norma_revogadora"],r["norma_afetada"]):r for r in rs}
        x,y=index(old),index(data["registros"])
        pairs={k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)}
        for p in files:
            if p.startswith("normas/") and p.endswith(".md") and p.count("/")==1:
                try:
                    previous=git("show",base+":"+p)
                except subprocess.CalledProcessError:
                    continue
                if previous.startswith("---\n"):
                    fm=yaml.safe_load(previous.split("---",2)[1]) or {}
                    for ref in fm.get("revogado_por",[]) or []:
                        baseline.update((a,Path(p).stem) for a,_ in links(ref))
    with (root/"consultas/uso-normas.csv").open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f,delimiter=";"))
    cat=[]
    if catalog:
        raw=(root/"html/catalogo.js").read_text(encoding="utf-8")
        cat=json.loads(raw.split("=",1)[1].strip().rstrip(";"))
    return audit(normas,data["registros"],csv_rows=rows,catalog=cat,strict=strict,
                 changed=changed,changed_pairs=pairs,baseline=baseline)
