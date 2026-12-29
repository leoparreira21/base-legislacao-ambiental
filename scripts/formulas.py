"""Subconjunto explícito de LaTeX para as fórmulas da base, sem dependências."""
import html
import re
import unicodedata

GREGAS = {unicodedata.name(chr(c)).split('LETTER ')[-1].lower(): chr(c)
          for c in range(0x3b1, 0x3ca) if c != 0x3c2}
GREGAS.update({unicodedata.name(chr(c)).split('LETTER ')[-1].title(): chr(c)
               for c in range(0x391, 0x3aa) if c != 0x3a2})
GREGAS.update({'lambda': 'λ', 'Lambda': 'Λ'})
OPERADORES = dict(times='×', cdot='·', div='÷', pm='±', leq='≤', geq='≥',
                   neq='≠', approx='≈', lvert='|', rvert='|', sum='∑', prod='∏')
FUNCOES = {'log', 'ln', 'exp', 'min', 'max'}
TOKENS = re.compile(r'\\[A-Za-z]+|\\.|\d+(?:[.,]\d+)*|\s+|.', re.S)
# Fórmulas são delimitadas por cifrões separados do texto. Cifrões de
# moeda (R$, US$, U$S, Cr$, 2:000$0) não são abertura de fórmula.
TRECHOS = re.compile(r'`[^`]*`|(?<![\w$\\:])\$(?![\s$])([^$\n]+?)\$(?![\w$])|<(sub|sup)>([^<>]*?)</\2>')


def elemento(tag, texto, attrs=''):
    return f'<{tag}{attrs}>{html.escape(texto)}</{tag}>'


def grupo(partes):
    return '<mrow>' + ''.join(p[0] for p in partes) + '</mrow>', ''.join(p[1] for p in partes)


class Parser:
    def __init__(self, texto):
        self.tokens = TOKENS.findall(texto)
        self.i = 0

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else None

    def take(self):
        t = self.peek()
        if t is None:
            raise ValueError('fim inesperado da fórmula')
        self.i += 1
        return t

    def skip(self):
        while self.peek() and self.peek().isspace():
            self.take()

    def exigir(self, t):
        self.skip()
        if self.take() != t:
            raise ValueError(f'esperado {t}')

    def argumento(self):
        self.skip()
        self.exigir('{')
        par = self.sequencia('}')
        self.exigir('}')
        return par

    def literal(self):
        self.exigir('{')
        partes = []
        while self.peek() != '}':
            t = self.take()
            if t.startswith('\\') or t == '{':
                raise ValueError('texto literal não admite comandos ou grupos internos')
            partes.append(t)
        self.exigir('}')
        return ''.join(partes)

    def delimitador(self):
        self.skip()
        t = self.take()
        m = {'\\lvert':'|', '\\rvert':'|', r'\{':'{', r'\}':'}',
             '(': '(', ')': ')', '[':'[', ']':']', '{':'{', '}':'}'}
        if t not in m:
            raise ValueError(f'delimitador não suportado: {t}')
        return m[t]

    def atomo(self):
        t = self.take()
        if t == '{':
            p = self.sequencia('}')
            self.exigir('}')
            return p
        if t == r'\frac':
            n, d = self.argumento(), self.argumento()
            return f'<mfrac>{n[0]}{d[0]}</mfrac>', f'({n[1]}) / ({d[1]})'
        if t == r'\sqrt':
            n = self.argumento()
            return f'<msqrt>{n[0]}</msqrt>', f'√({n[1]})'
        if t in (r'\text', r'\mathrm'):
            valor = self.literal()
            return elemento('mtext' if t == r'\text' else 'mi', valor,
                            '' if t == r'\text' else ' mathvariant="normal"'), valor
        if t == r'\left':
            a = self.delimitador()
            conteudo = self.sequencia(r'\right')
            self.exigir(r'\right')
            b = self.delimitador()
            return grupo([(elemento('mo', a, ' stretchy="true"'), a), conteudo,
                          (elemento('mo', b, ' stretchy="true"'), b)])
        if t.startswith('\\'):
            cmd = t[1:]
            if cmd in GREGAS:
                return elemento('mi', GREGAS[cmd]), GREGAS[cmd]
            if cmd in OPERADORES:
                operador = OPERADORES[cmd]
                return elemento('mo', operador), f' {operador} ' if cmd not in ('lvert', 'rvert') else operador
            if cmd in FUNCOES:
                return elemento('mi', cmd, ' mathvariant="normal"'), cmd
            if cmd == '%':
                return '<mo>%</mo>', '%'
            if cmd == ',':
                return '<mspace width="0.167em"/>', ' '
            raise ValueError(f'comando não suportado: {t}')
        if t.isspace():
            return '', ' '
        if t[0].isdigit():
            return elemento('mn', t), t
        if t.isalpha():
            return elemento('mi', t), t
        if t in '+-–−=×·*/()[]<>≤≥≠≈±.,:;!%’⁻¹²³₀₁₂₃₄₅₆₇₈₉':
            return elemento('mo', t), f' {t} ' if t in '+-–−=×·*/<>≤≥≠≈±' else t
        raise ValueError(f'símbolo não suportado: {t}')

    def sequencia(self, fim=None):
        partes = []
        while self.peek() is not None and self.peek() != fim:
            base = self.atomo()
            if not base[0]:
                partes.append(base)
                continue
            indices = {}
            while self.peek() in ('_', '^'):
                marca = self.take()
                if marca in indices:
                    raise ValueError(f'índice repetido: {marca}')
                self.skip()
                indices[marca] = self.atomo()
            if indices:
                sub, sup = indices.get('_'), indices.get('^')
                tag = 'msubsup' if sub and sup else 'msub' if sub else 'msup'
                base = (f'<{tag}>' + base[0] + (sub[0] if sub else '') +
                        (sup[0] if sup else '') + f'</{tag}>',
                        base[1] + (f'_({sub[1]})' if sub else '') + (f'^({sup[1]})' if sup else ''))
            partes.append(base)
        return grupo(partes)


def mathml(texto):
    try:
        p = Parser(texto)
        corpo, plano = p.sequencia()
        if not plano.strip():
            raise ValueError('fórmula vazia')
        alt = html.escape(re.sub(r'\s+', ' ', plano).strip(), quote=True)
        return f'<span class="formula" tabindex="0"><math xmlns="http://www.w3.org/1998/Math/MathML" alttext="{alt}" display="inline">{corpo}</math></span>'
    except ValueError as exc:
        raise ValueError(f'Fórmula inválida ${texto}$: {exc}') from exc


def proteger(texto):
    """Reserva fórmulas antes de o Markdown mexer em barras/índices."""
    formulas = []
    def substituir(m):
        if m.group(1) is not None:
            formulas.append(mathml(m.group(1)))
        elif m.group(2) is not None:
            formulas.append(elemento(m.group(2), m.group(3)))
        else:
            return m.group(0)
        return f'\x01{len(formulas)-1}\x02'
    return TRECHOS.sub(substituir, texto), formulas


def restaurar(texto, formulas):
    return re.sub(r'\x01(\d+)\x02', lambda m: formulas[int(m.group(1))], texto)
