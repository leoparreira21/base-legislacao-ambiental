"""Formata a numeração de atos em títulos, sem alterar identificadores ou transcrições."""
import re

# O número segue o marcador nº (ou variantes); o ano aparece depois de / ou por extenso.
_NUMERO = re.compile(r"(\bn\.?\s*[º°o]\.?\s*)([0-9]+(?:\.[0-9]+)*)(?=(?:-[0-9]+|[A-Za-z])?(?:\s*[/,]|\s|$|[\x22']))", re.I)
_ANO = re.compile(r"(?<=/)\d\.\d{3}\b|(?<= de )\d\.\d{3}\b", re.I)


def formatar_numero(numero):
    """Separador brasileiro de milhar, preservando zeros à esquerda e sufixos."""
    digitos = numero.replace(".", "")
    return re.sub(r"(?<=\d)(?=(\d{3})+$)", ".", digitos)


def formatar_titulo(titulo):
    """Só para rótulos de atos: não aplicar ao texto de dispositivos."""
    titulo = _NUMERO.sub(lambda m: m[1] + formatar_numero(m[2]), titulo, count=1)
    return _ANO.sub(lambda m: m[0].replace(".", ""), titulo, count=1)
