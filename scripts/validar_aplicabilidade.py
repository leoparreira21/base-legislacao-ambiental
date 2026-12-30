#!/usr/bin/env python3
"""Valida fichas aplicabilidade/1, evidências da norma e seus anexos explícitos.

A conformidade estrutural e as evidências literais NÃO certificam interpretação
jurídica nem garantem que todas as condições de uma regra foram anotadas.
A revisão editorial por dispositivo continua obrigatória.
"""
import argparse
import hashlib
import json
import re
import sys
import tempfile
import unicodedata
import unittest
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FICHAS = ROOT / "consultas" / "aplicabilidade"
NORMS = ROOT / "normas"
ALLOWED_PAPEL = {"exigencia_direta", "procedimento", "referencia_tecnica", "diretriz_geral", "ato_interno", "fora_do_escopo"}
ALLOWED_ASPECT = {"licenciamento", "localizacao_zoneamento", "app_vegetacao", "reserva_legal_car", "unidade_conservacao", "fauna", "agua_superficial", "agua_subterranea", "outorga", "efluentes", "residuos", "solo_contaminacao", "emissoes_ar", "ruido", "produtos_perigosos", "agrotoxicos", "risco_acidentes", "patrimonio_cultural", "seguranca_trabalho", "compensacao_taxas", "infracoes_sancoes", "outro"}
ALLOWED_PHASE = {"LP", "LI", "LO", "renovacao", "fiscalizacao"}
ALLOWED_WEIGHT = {"decisivo", "importante", "complementar"}
ALLOWED_REL = {"complementa", "regulamenta", "mais_especifica_que", "mais_restritiva_que", "substitui", "depende_de"}
FIELDS = {"formato", "norma", "norma_sha256", "data_leitura", "papel", "resumo", "territorio", "atividades", "sinais", "aplicacoes", "nao_se_aplica", "relacoes", "artigos_sem_efeito_no_caso", "duvidas"}
APP_FIELDS = {"aspecto", "quando", "exige", "fase", "peso", "depende_de", "dispositivos", "trecho"}
REL_FIELDS = {"norma", "tipo", "motivo"}
ID = re.compile(r"\{#([^}]+)\}")
CONTROL = re.compile(r"(?<!\w)#(?:incluido|redacao-alterada|revogado|inconstitucional|anexo-pendente)\b")
EDITORIAL = re.compile(r"^#{1,6}\s+(?:Notas de transcrição|Relação com|Histórico de alterações|Síntese do conversor|Observações do conversor|Observações de aplicação)", re.I)
DEAD = re.compile(r"^\s*(?:Tags:\s*)?(?:#revogado|#inconstitucional)|^\s*\(?\s*(?:VETADO|REVOGADO|Revogada)\b|^\s*\(.*\bnão mantid[oa]\b", re.I)


def norm_text(s):
    # Renderização textual: preserve pontuação, acentos, números e unidades.
    s = re.sub(r"\[\[([^]|]+)(?:\|([^]]+))?\]\]", lambda m: m.group(2) or m.group(1), s)
    s = CONTROL.sub("", s)
    s = re.sub(r"\s*\*\((?:[“\"']?Caput[”\"']?|Artigo|Parágrafo|Inciso|Alínea|Item)\b[^\n]*?\)\*", "", s, flags=re.I)
    s = re.sub(r"<br\s*/?>", " ", s, flags=re.I)
    s = re.sub(r"\*\*|(?<!\w)\*|\*(?!\w)|`|~~", "", s)
    return re.sub(r"\s+", " ", s).strip()


def article_root(did):
    m = re.match(r"^(art\d+(?:-[a-z])?)(?=_|$)", did)
    return m.group(1) if m else did


def source_records(path, appendix=False):
    """Somente texto normativo; IDs antes OU depois do conteúdo.
    Não incorpora notas editoriais, títulos de seções seguintes, nem síntese do
    conversor de anexos. Tabelas Markdown sob um ID mantêm suas linhas literais.
    """
    records, dead, arts = {}, set(), set()
    current = None
    root = None
    article_dead = False
    inside = not appendix
    for line in path.read_text(encoding="utf-8").splitlines():
        if appendix and line.startswith("## Texto do anexo"):
            inside = True
            current = None
            continue
        if not inside:
            continue
        if EDITORIAL.match(line):
            break
        m = ID.search(line)
        if m:
            did = m.group(1)
            current = None
            if not (did.startswith("art") or did.startswith("anexo")):
                continue
            if did in records:
                raise ValueError(f"{path.name}: ID duplicado {did}")
            if line.startswith("###### Art") and not appendix:
                arts.add(did)
                root = did
                article_dead = bool(DEAD.search(line[m.end():]))
            elif article_root(did) != root and did.startswith("art"):
                root = article_root(did)
                article_dead = False
            before, after = line[:m.start()], line[m.end():].strip()
            # A maioria da base tem rótulo antes do ID e texto depois.
            # Nos anexos IV/V, a âncora vem ao final da própria frase.
            if after:
                raw = after
            elif appendix and not before.lstrip().startswith("#"):
                raw = re.sub(r"^\s*(?:[-*]\s+)?", "", before).strip()
                if re.fullmatch(r"\*\*(?:Anexo .+?|Tabela .+?)\*\*", raw, re.I):
                    raw = ""
            else:
                raw = ""
            records[did] = raw
            if article_dead or DEAD.search(raw.lstrip("*")) or re.search(r"(?<!\w)#(?:revogado|inconstitucional)\b", raw):
                dead.add(did)
            current = did
        elif line.startswith("#") and not line.startswith("#revogado") and not line.startswith("#inconstitucional"):
            current = None
        elif line.strip() == "---":
            current = None
        elif current and line.strip():
            if DEAD.search(line):
                dead.add(current)
                if current == root:
                    article_dead = True
            records[current] += " " + line.strip()
    # Exclui o conteúdo tachado (não o texto vigente do mesmo dispositivo).
    for did, raw in records.items():
        clean = re.sub(r"~~.*?~~", "", raw)
        records[did] = norm_text(clean)
        if not records[did] and raw.strip():
            dead.add(did)
    # Filhos de dispositivo integralmente revogado/inconstitucional também
    # não devem ser usados como comandos vigentes.
    for parent in tuple(dead):
        dead.update(did for did in records if did.startswith(parent + "_"))
    return records, dead, arts


def linked_annexes(src):
    return sorted(set(re.findall(r"\[\[(" + re.escape(src.stem) + r"-anexo\d+)(?:#[^]|]+)?(?:\|[^]]+)?\]\]", src.read_text(encoding="utf-8"))))

def read_sources(src, norms=NORMS):
    dev, dead, arts = source_records(src)
    slug = src.stem
    # Só anexos de fato referenciados pelo arquivo-mãe e associados no seu
    # frontmatter. Não procura um ID em outras normas por similaridade.
    for name in linked_annexes(src):
        pp = norms / "anexos" / (name + ".md")
        if not pp.is_file():
            continue  # ausência de fonte deve ficar explícita na ficha; não inventar.
        fm = pp.read_text(encoding="utf-8").split("\n---\n", 1)[0]
        if not re.search(r"^norma_mae:\s*[\"']?\[\[" + re.escape(slug) + r"\]\][\"']?\s*$", fm, re.M):
            raise ValueError(f"{name}: norma_mae não corresponde a {slug}")
        data, invalid, _ = source_records(pp, appendix=True)
        duplicate = set(dev) & set(data)
        if duplicate:
            raise ValueError(f"{name}: IDs ambíguos com a norma-mãe {sorted(duplicate)}")
        dev.update(data)
        dead.update(invalid)
    return dev, dead, arts


def devices(path):
    return source_records(path)[0]


def articles(path):
    return sorted(source_records(path)[2])


def normalized(s):
    s = unicodedata.normalize("NFKD", str(s).casefold())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", s))


# Formas que a revisão encontrou e variantes sem conteúdo verificável.
GENERIC = re.compile(
    r"\b(?:o caso apresenta a situacao descrita|situacao descrita no art|"
    r"confirmar a situacao factual descrita|o texto delimita o sentido usado|"
    r"elemento descrit[oa] no art|(?:o pedido|a vistoria|o documento) apresenta o elemento descrito|"
    r"quando aplicavel conforme o art|aplica se quando o caso se enquadra|"
    r"quando o caso apresenta a hipotese|observar o disposto no art\s*\d*\s*$|"
    r"cumprir as exigencias previstas no art\s*\d*\s*$)\b"
)


def generic(s):
    return bool(GENERIC.search(normalized(s)))


def copia_truncada(valor, textos):
    """Detecta recorte literal interrompido dentro de palavra EM quando/exige.

    Não restringe o tamanho de paráfrases ou trechos de evidência. Um sufixo
    suficientemente longo deve ocorrer literalmente numa fonte citada e
    terminar antes de outra letra da mesma palavra. Isso é um teste de
    integridade, não uma prova de que a interpretação preservou exceções.
    """
    valor = norm_text(str(valor)).rstrip()
    if not valor or not valor[-1].isalpha():
        return False
    # Use a janela literal inteira quando curta; em textos longos, a última
    # sequência de ao menos 48 caracteres preserva o contexto do recorte.
    if len(valor) < 48:
        return False
    sufixo = valor[-min(96, len(valor)):]
    if len(valor) > 96 and " " in sufixo:
        sufixo = sufixo.split(" ", 1)[1]
    if len(sufixo) < 48:
        return False
    padrao = re.compile(re.escape(sufixo) + r"(?=[^\W\d_])", re.I)
    return any(padrao.search(fonte) for fonte in textos)


def ficha_sem_discriminacao(aplicacoes):
    # Uma regra individual pode abranger todas as fases ou ser incondicional.
    # O lote inteiro de aplicações operacionais não pode repetir ambas as
    # escolhas mecanicamente. Não use esta regra para fichas administrativas.
    return (len(aplicacoes) >= 5
            and all(isinstance(a, dict) and isinstance(a.get("fase"), list)
                    and set(map(str, a["fase"])) == ALLOWED_PHASE
                    and a.get("depende_de") == [] for a in aplicacoes))


def string_list(v):
    return isinstance(v, list) and all(isinstance(x, str) and x.strip() for x in v)


def validate(d, slug, src, norms=NORMS):
    errors = []
    repeated = []
    def err(s):
        errors.append(f"{slug}.json: {s}")
    if not isinstance(d, dict):
        err("ficha deve ser objeto")
        return errors, repeated
    if set(d) != FIELDS:
        err(f"campos divergentes: faltam {sorted(FIELDS-set(d))}; extras {sorted(set(d)-FIELDS)}")
    if d.get("formato") != "aplicabilidade/1" or d.get("norma") != slug:
        err("formato ou identificação da norma inválido")
    if d.get("norma_sha256") != hashlib.sha256(src.read_bytes()).hexdigest():
        err("norma_sha256 divergente")
    if not isinstance(d.get("papel"), str) or d["papel"] not in ALLOWED_PAPEL:
        err("papel inválido")
    for k in ("resumo", "territorio", "data_leitura"):
        if not isinstance(d.get(k), str) or not d[k].strip():
            err(f"{k} deve ser texto não vazio")
    try:
        if date.fromisoformat(d.get("data_leitura", "")).isoformat() != d["data_leitura"]:
            raise ValueError()
    except (ValueError, TypeError):
        err("data_leitura deve ser AAAA-MM-DD")
    resumo = d.get("resumo", "")
    if len(str(resumo).split()) > 60:
        err("resumo com mais de 60 palavras")
    if generic(resumo):
        err("resumo genérico")
    repeated.append((slug, normalized(resumo)))
    for k in ("atividades", "sinais", "nao_se_aplica", "artigos_sem_efeito_no_caso", "duvidas"):
        if not string_list(d.get(k)):
            err(f"{k} deve ser lista de textos não vazios")
    if not isinstance(d.get("aplicacoes"), list):
        err("aplicacoes deve ser lista")
        return errors, repeated
    if d.get("papel") in {"ato_interno", "fora_do_escopo"} and d["aplicacoes"]:
        err("ato interno/fora de escopo não ganha exigências ao empreendedor")
    if d.get("papel") in {"exigencia_direta", "procedimento", "referencia_tecnica"} and not d["aplicacoes"]:
        err("ficha operacional sem aplicações")
    try:
        normdev, dead, arts = read_sources(src, norms)
    except ValueError as ex:
        err(str(ex))
        return errors, repeated
    if ficha_sem_discriminacao(d["aplicacoes"]):
        err("todas as aplicações usam todas as fases e nenhuma dependência: reavaliar as condições reais")
    covered = set()
    cited_ids = set()
    seen = set()
    for i, a in enumerate(d["aplicacoes"], 1):
        label = f"aplicacao {i}"
        if not isinstance(a, dict) or set(a) != APP_FIELDS:
            err(f"{label}: campos inválidos")
            continue
        if not isinstance(a["aspecto"], str) or a["aspecto"] not in ALLOWED_ASPECT or not isinstance(a["peso"], str) or a["peso"] not in ALLOWED_WEIGHT:
            err(f"{label}: aspecto/peso inválido")
        if not string_list(a["fase"]) or not a["fase"] or set(a["fase"]) - ALLOWED_PHASE:
            err(f"{label}: fase inválida")
        if not string_list(a["depende_de"]) or any(generic(v) for v in a["depende_de"]):
            err(f"{label}: depende_de inválido ou genérico")
        for k in ("quando", "exige", "trecho"):
            if not isinstance(a[k], str) or not a[k].strip():
                err(f"{label}: {k} deve ser texto não vazio")
        for k in ("quando", "exige"):
            if generic(a[k]):
                err(f"{label}: {k} genérico")
            repeated.append((slug, normalized(a[k])))
        pair = (normalized(a["quando"]), normalized(a["exige"]))
        if pair in seen:
            err(f"{label}: aplicação duplicada")
        seen.add(pair)
        ids = a["dispositivos"]
        if not string_list(ids) or not ids or len(ids) != len(set(ids)):
            err(f"{label}: dispositivos devem ser lista não vazia de IDs únicos")
            continue
        cited_ids.update(ids)
        for did in ids:
            if did not in normdev:
                err(f"{label}: dispositivo inexistente {did}")
            elif did in dead:
                err(f"{label}: dispositivo revogado/vetado/inconstitucional {did}")
            if did.startswith("art"):
                covered.add(article_root(did))
        fontes = [normdev[x] for x in ids if x in normdev and x not in dead]
        for k in ("quando", "exige"):
            if copia_truncada(a[k], fontes):
                err(f"{label}: {k} termina em recorte literal no meio de palavra")
        trecho = norm_text(str(a["trecho"]))
        # Não aceita citação artificial que cola fragmentos de IDs diferentes.
        if not trecho or not any(trecho in normdev.get(x, "") for x in ids if x not in dead):
            err(f"{label}: trecho não está literalmente em um dispositivo citado ({ids})")
    # Anexo próprio da norma não pode ficar representado apenas pelo título
    # "Texto do Anexo": exigir pelo menos um ID normativo do arquivo vinculado.
    if d.get("papel") in {"exigencia_direta", "procedimento", "referencia_tecnica"}:
        for annex in linked_annexes(src):
            pp = norms / "anexos" / (annex + ".md")
            if pp.is_file():
                annex_ids, annulled, _ = source_records(pp, appendix=True)
                concrete = {did for did, val in annex_ids.items() if val and did not in annulled and "_sec" not in did}
                if concrete and not (concrete & cited_ids):
                    err(f"anexo vinculado sem dispositivo citado: {annex}")
    sem = d.get("artigos_sem_efeito_no_caso", [])
    if string_list(sem):
        if len(sem) != len(set(sem)):
            err("artigos sem efeito repetidos")
        if set(sem) & covered:
            err(f"artigos simultaneamente aplicáveis e sem efeito: {sorted(set(sem)&covered)}")
        if set(sem) - arts:
            err(f"artigos sem efeito inexistentes: {sorted(set(sem)-arts)}")
        covered |= set(sem)
    if covered != arts:
        err(f"cobertura divergente; faltam {sorted(arts-covered)}, desconhecidos {sorted(covered-arts)}")
    rel = d.get("relacoes")
    if not isinstance(rel, list):
        err("relacoes deve ser lista")
    else:
        for r in rel:
            if not isinstance(r, dict) or set(r) != REL_FIELDS or not isinstance(r.get("tipo"), str) or r["tipo"] not in ALLOWED_REL or not all(isinstance(r[k], str) and r[k].strip() for k in REL_FIELDS):
                err("relação inválida")
    return errors, repeated


def validate_all(fichas=FICHAS, norms=NORMS):
    errors = []
    repeated = defaultdict(set)
    for fp in sorted(fichas.glob("*.json")):
        try:
            d = json.loads(fp.read_text(encoding="utf-8"))
        except (ValueError, OSError) as ex:
            errors.append(f"{fp.name}: JSON inválido: {ex}")
            continue
        src = norms / (fp.stem + ".md")
        if not src.exists():
            errors.append(f"{fp.name}: norma ausente")
            continue
        e, values = validate(d, fp.stem, src, norms)
        errors.extend(e)
        for slug, value in values:
            if value:
                repeated[value].add(slug)
    for value, files in repeated.items():
        if len(files) >= 3:
            errors.append(f"frase repetida em {len(files)} normas: {value[:120]}")
    return errors


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.norms = Path(self.tmp.name)
        self.src = self.norms / "norma-teste.md"
        self.src.write_text("###### Art. 1 {#art1}\n\n**Art. 1, caput** {#art1_cpt} curso perene e intermitente, excluídos os efêmeros.\n- **alínea a** {#art1_cpt_alia} 30 metros se inferior a 10 metros.\n###### Art. 2 {#art2}\n**Art. 2, caput** {#art2_cpt} #revogado ~~exige 99 metros~~\n### ANEXO II {#anexo2}\n[[norma-teste-anexo2|Texto do Anexo II]]\n## Notas de transcrição\nNão é obrigação de 1000 metros.\n", encoding="utf-8")
        (self.norms / "anexos").mkdir()
        (self.norms / "anexos/norma-teste-anexo2.md").write_text('---\nnorma_mae: "[[norma-teste]]"\n---\n## Texto do anexo\n- Medição de gases em tanque horizontal até 3 metros. {#anexo2_lin20}\n## Síntese do conversor (não é texto normativo)\n- Texto inventado {#anexo2_lin21}\n', encoding="utf-8")
        self.app = {"aspecto":"app_vegetacao", "quando":"Curso natural intermitente com largura inferior a 10 m", "exige":"Faixa de 30 metros", "fase":["LP"],"peso":"decisivo","depende_de":["Largura e perenidade"],"dispositivos":["art1_cpt_alia","art1_cpt"],"trecho":"30 metros se inferior a 10 metros"}
        self.annex_app = dict(self.app, aspecto="solo_contaminacao", quando="Tanque horizontal a remover sem bacia impermeável", exige="Medição até 3 metros", dispositivos=["anexo2_lin20"], trecho="Medição de gases em tanque horizontal até 3 metros.")
        self.d = {"formato":"aplicabilidade/1","norma":"norma-teste","norma_sha256":hashlib.sha256(self.src.read_bytes()).hexdigest(),"data_leitura":"2026-12-29","papel":"exigencia_direta","resumo":"Curso natural e atividade de tanque em um caso específico.","territorio":"Paraná","atividades":["curso natural"],"sinais":["tanque aéreo"],"aplicacoes":[self.app,self.annex_app],"nao_se_aplica":["Curso efêmero fora do inciso"],"relacoes":[],"artigos_sem_efeito_no_caso":["art2"],"duvidas":[]}
    def tearDown(self):
        self.tmp.cleanup()
    def check(self):
        return validate(self.d, "norma-teste", self.src, self.norms)[0]
    def test_originais_e_anexo_com_id_apos_texto(self):
        self.assertEqual([], self.check())
    def test_anexo_alterado_sem_alterar_hash_mae(self):
        self.assertEqual([], self.check())
        pp = self.norms / "anexos/norma-teste-anexo2.md"
        pp.write_text(pp.read_text().replace("até 3 metros", "até 4 metros"), encoding="utf-8")
        self.assertTrue(any("trecho não" in e for e in self.check()))
    def test_falha_anexo_vinculado_somente_titulo(self):
        self.d["aplicacoes"] = [self.app]
        self.assertTrue(any("anexo vinculado sem dispositivo" in e for e in self.check()))
    def test_anexo_nao_vinculado_nao_evidencia(self):
        self.app.update(dispositivos=["art1_cpt","anexo2_lin20"], trecho="Medição de gases em tanque horizontal até 3 metros.")
        self.src.write_text(self.src.read_text().replace("[[norma-teste-anexo2|Texto do Anexo II]]","sem link"), encoding="utf-8")
        self.d["norma_sha256"] = hashlib.sha256(self.src.read_bytes()).hexdigest()
        self.assertTrue(any("inexistente" in e for e in self.check()))
    def test_tipo_malformado(self):
        self.app["aspecto"] = ["app_vegetacao"]
        self.app["fase"] = "LP"
        self.assertTrue(self.check())
    def test_falha_citacao_sintese_e_notas(self):
        self.app.update(dispositivos=["art1_cpt", "anexo2_lin21"], trecho="Texto inventado")
        self.assertTrue(self.check())
        self.app.update(dispositivos=["art1_cpt", "anexo2"], trecho="Não é obrigação de 1000 metros.")
        self.assertTrue(self.check())
    def test_falha_revogado(self):
        self.app.update(dispositivos=["art1_cpt","art2_cpt"], trecho="exige 99 metros")
        self.assertTrue(any("revogado" in e for e in self.check()))
    def test_falha_generico_interpolado(self):
        self.app["quando"] = "O caso apresenta a situação descrita no art. 123."
        self.assertTrue(any("genérico" in e for e in self.check()))
    def test_falha_elemento_descrita_novo_lote(self):
        self.app["quando"] = "O pedido, a vistoria ou o documento apresenta o elemento descrito no art. 40: melhoria do sistema."
        self.assertTrue(any("genérico" in e for e in self.check()))
        self.app["quando"] = "Obra que melhora o sistema sem ampliar o porte"
        self.assertFalse(generic(self.app["quando"]))

    def test_copia_truncada_exigencia(self):
        fonte = ("Para melhorias em sistemas ou execução de obras diversas, deverá ser solicitada uma Autorização Ambiental específica, "
                 "desde que não haja alteração no porte do empreendimento, diversificação da atividade, aumento do potencial poluidor/degrador "
                 "ou qualquer mudança que implique na alteração da modalidade de licenciamento.")
        recorte = fonte.split("alteração da modalidade")[0] + "a"
        self.assertTrue(copia_truncada(recorte, [fonte]))
        self.assertTrue(copia_truncada("Na IN o art. 40 determina: " + recorte, [fonte]))
        self.assertFalse(copia_truncada(fonte, [fonte]))
        self.assertFalse(copia_truncada("Solicitar AA quando as quatro alterações estiverem ausentes.", [fonte]))
        self.assertFalse(copia_truncada("Trecho curto", [fonte]))

    def test_ficha_todas_fases_sem_dependencias(self):
        a = dict(self.app, fase=sorted(ALLOWED_PHASE), depende_de=[])
        self.assertTrue(ficha_sem_discriminacao([a]*5))
        self.assertFalse(ficha_sem_discriminacao([a]*4))
        self.assertFalse(ficha_sem_discriminacao([a]*4 + [dict(a, fase=["LP"])]))
        self.assertFalse(ficha_sem_discriminacao([a]*4 + [dict(a, depende_de=["Porte"])]))

    def test_falha_trecho_colado(self):
        self.app["trecho"] = "10 metros. curso perene"
        self.assertTrue(self.check())
    def test_falha_hash_and_coverage(self):
        self.d["norma_sha256"] = "0"*64
        self.d["artigos_sem_efeito_no_caso"] = []
        errors = self.check()
        self.assertTrue(any("sha256" in e for e in errors))
        self.assertTrue(any("cobertura" in e for e in errors))
    def test_permite_dividir_artigo_mesmo_dispositivo(self):
        self.d["aplicacoes"].append(dict(self.app, quando="Outro cenário de curso", exige="Outra regra comprovada"))
        self.assertEqual([], self.check())
    def test_repeticao_de_resumos_normas_distintas(self):
        fichas = self.norms / "fichas"
        fichas.mkdir()
        for slug in ["a", "b", "c"]:
            src = self.norms / (slug + ".md")
            src.write_text("###### Art. 1 {#art1}\n**Art. 1, caput** {#art1_cpt} Texto.\n", encoding="utf-8")
            d = dict(self.d, norma=slug, norma_sha256=hashlib.sha256(src.read_bytes()).hexdigest(), papel="ato_interno", aplicacoes=[], artigos_sem_efeito_no_caso=["art1"])
            (fichas / (slug+".json")).write_text(json.dumps(d), encoding="utf-8")
        self.assertTrue(any("frase repetida" in e for e in validate_all(fichas, self.norms)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--autoteste", action="store_true", help="testes de regressão do validador")
    args = parser.parse_args()
    if args.autoteste:
        result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ValidatorTests))
        return 0 if result.wasSuccessful() else 1
    if not FICHAS.exists():
        print("Nenhuma ficha em", FICHAS)
        return 0
    errors = validate_all()
    if errors:
        print("\n".join(errors))
        print(f"{len(errors)} erro(s)")
        return 1
    print(f"OK: {len(list(FICHAS.glob('*.json')))} fichas de aplicabilidade validadas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
