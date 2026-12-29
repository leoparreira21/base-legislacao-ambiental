"""Reaplica a revisão das Portarias IAT 492 e 560/2025 após conversão pelo SIA."""
import csv
import io
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
DADOS = {
    "portaria-iat-492-2025": (
        "11973", "33–34", "16089/34",
        ["embalagem de agrotoxico", "triplice lavagem", "devolucao de embalagens de agrotoxicos",
         "logistica reversa de embalagens de agrotoxicos"],
    ),
    "portaria-iat-560-2025": (
        "11988", "65–66", "16213/66",
        ["outorga de direito", "outorga previa", "prazo de outorga", "uso independente de outorga",
         "intervencao independente de outorga", "anuencia previa para outorga"],
    ),
}


def aplicar():
    arquivo = RAIZ / "consultas/ambitos.json"
    ambitos = arquivo.read_text()
    planilha = RAIZ / "consultas/uso-normas.csv"
    original = planilha.read_bytes()
    quebra = b"\r\n" if b"\r\n" in original else b"\n"
    linhas = original.decode("utf-8-sig").splitlines()
    for slug, (edicao, paginas, pagina_final, termos) in DADOS.items():
        norma = RAIZ / "normas" / (slug + ".md")
        texto = norma.read_text()
        if "\npublicacao:" not in texto:
            texto = texto.replace("\norgao:", f'\npublicacao: "Diário Oficial nº {edicao}, pp. {paginas}"\norgao:', 1)
        if slug == "portaria-iat-560-2025":
            # A Portaria 46 é do Instituto das Águas do Paraná, não do IAP.
            texto = texto.replace('"[[portaria-iap-46-2010]]", ', "")
            texto = texto.replace("[[portaria-iap-46-2010|Portaria nº 46/2010]]", "Portaria nº 46/2010")
            texto = texto.replace("Ficam revogadas as Portarias IAT nº 125/2022 e nº 226/2022.",
                                  "Ficam revogadas as [[portaria-iat-125-2022|Portarias IAT nº 125/2022]] e [[portaria-iat-226-2022|nº 226/2022]].")
        url = "https://dioe.pr.gov.br/portal/edicoes/download/" + pagina_final
        if url not in texto:
            texto += f"\n- Continuação da publicação no [DIOE nº {edicao}, p. {paginas.split('–')[1]}]({url}), com a cláusula de revogação e a assinatura.\n"
        nota = NOTAS_DOE[slug.split("-")[2]]
        if nota not in texto:
            texto = texto.rstrip() + "\n\n" + nota + "\n"
        norma.write_text(texto)
        if slug not in json.loads(ambitos)["ambitos"]:
            campo = f'  "{slug}": ' + json.dumps(termos, ensure_ascii=False)
            ambitos = ambitos.replace(' "ambitos": {\n', ' "ambitos": {\n' + campo + ',\n', 1)
        if not any(linha.startswith(slug + ";") for linha in linhas):
            ementa = next(l for l in texto.splitlines() if l.startswith("ementa: "))[8:].strip('"')
            numero = slug.split("-")[2]
            linha = io.StringIO()
            csv.writer(linha, delimiter=";", lineterminator="\n").writerow([
                slug, f"Portaria IAT nº {numero}/2025", "portaria", "estadual", "vigente", ementa,
                "norma", " | ".join(termos), "setorial em ambitos.json", "",
            ])
            linhas.append(linha.getvalue().rstrip("\n"))
    arquivo.write_text(ambitos)
    planilha.write_bytes(b"\xef\xbb\xbf" + quebra.join(l.encode() for l in linhas) + quebra)


NOTAS_DOE = {'492': '- Conferência integral com o DOE 11.973, 26/08/2025, pp. 33–34. Os incisos III e IV do art. 2º reaparecem na virada da página. Mantida uma ocorrência de cada, preservadas as aglutinações tipográficas do art. 5º. O art. 7º revoga a [[portaria-iat-116-2023]].\n- No [[#art3|art. 3º]], conferir rigidez da embalagem, miscibilidade ou dispersibilidade em água, rótulo e bula antes de exigir tríplice lavagem ou tecnologia equivalente. No art. 4º, verificar tampas, resíduos, canal autorizado e datas de compra e vencimento para apurar o prazo de até um ano ou autorização superior do registrante.\n- Para o [[#art5|art. 5º]], reunir recibos e laudo de constatação. Distinguir a ação de entrega (R$ 5.000,00) da quantidade de embalagens atestadas irregulares (R$ 100,00 por unidade). Verificar antes a advertência do § 4º para consumidores não reincidentes e a conversão dos autos do período do art. 6º, ressalvada a reincidência específica comprovada.', '560': '- Conferência integral com o DOE 11.988, 17/09/2025, pp. 65–66. A repetição parcial dos considerandos na mudança de página foi contada uma vez. O [[#art5|art. 5º]] revoga [[portaria-iat-125-2022]] e [[portaria-iat-226-2022]].\n- Os prazos do [[#art1|art. 1º]] são máximos. Anuência prévia até um ano, com revogação por ato superveniente. Declaração de uso independente até seis anos. Para intervenção independente, distinguir desassoreamento (dois anos, renovável) das demais intervenções (dez anos).\n- Outorga prévia de até três anos para aproveitamento hidrelétrico e lançamento de saneamento, dois nas demais hipóteses do inciso IV. Na outorga de direito, separar os casos de dez anos das alíneas a e b, seis da c e cinco da d. Conferir hipóteses de redução no art. 2º, inclusive compatibilidade com a licença e prazo residual na transferência. Aplicar os limites do contrato de concessão e da autorização ou concessão da ANEEL nos arts. 3º–4º. A classificação da intervenção deve preceder a escolha do prazo.'}


if __name__ == "__main__":
    aplicar()
