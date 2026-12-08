#!/usr/bin/env python3
"""Confere Link — verificador local de endereços com letras de outro alfabeto (ataque homográfico).

Uso:
  python3 confere_link.py "https://exemplo.com/caminho"
  python3 confere_link.py --json "endereço"
Sem internet, sem API, só a biblioteca padrão do Python 3.8+.
Saída 0 = nada suspeito; 1 = suspeito; 2 = entrada inválida.
"""
import json
import sys
import unicodedata
from urllib.parse import urlsplit

__version__ = "1.0.0"

# Letras de outros alfabetos com o mesmo desenho de letras latinas (lista curta, das mais usadas).
PARECIDAS = {
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "і": "i", "ј": "j",
    "ѕ": "s", "һ": "h", "ӏ": "l", "ԁ": "d", "ԛ": "q", "ԝ": "w", "ʏ": "y",
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O", "Р": "P", "С": "C", "Т": "T", "Х": "X",
    "α": "a", "ο": "o", "ν": "v", "τ": "t", "ι": "i", "κ": "k", "ρ": "p", "υ": "u",
    "Α": "A", "Β": "B", "Ε": "E", "Ζ": "Z", "Η": "H", "Ι": "I", "Κ": "K", "Μ": "M", "Ν": "N", "Ο": "O", "Ρ": "P", "Τ": "T", "Χ": "X", "Υ": "Y",
}


def alfabeto(ch):
    """Nome do alfabeto da letra: LATIN, CYRILLIC, GREEK... ('' para dígito, ponto, hífen)."""
    if ch.isascii() and not ch.isalpha():
        return ""
    nome = unicodedata.name(ch, "")
    return nome.split(" ")[0] if nome else "DESCONHECIDO"


def extrair_host(entrada):
    entrada = entrada.strip()
    if not entrada:
        raise ValueError("entrada vazia")
    if "://" not in entrada:
        entrada = "http://" + entrada
    host = urlsplit(entrada).hostname
    if not host:
        raise ValueError("não achei o endereço (domínio) nessa entrada")
    return host.rstrip(".")


def para_punycode(host):
    partes = []
    for rotulo in host.split("."):
        if rotulo.isascii():
            partes.append(rotulo.lower())
        else:
            partes.append("xn--" + rotulo.lower().encode("punycode").decode("ascii"))
    return ".".join(partes)


def de_punycode(host):
    partes = []
    for rotulo in host.split("."):
        if rotulo.lower().startswith("xn--"):
            try:
                partes.append(rotulo[4:].encode("ascii").decode("punycode"))
            except Exception:
                partes.append(rotulo)
        else:
            partes.append(rotulo)
    return ".".join(partes)


def conferir(entrada):
    host_bruto = extrair_host(entrada)
    visivel = de_punycode(host_bruto)          # como a pessoa vê
    codigo = para_punycode(visivel)            # como o computador vê
    impostoras = []
    alerta = []
    for i, ch in enumerate(visivel):
        if not ch.isascii():
            impostoras.append({
                "posicao": i, "letra": ch, "codigo": "U+%04X" % ord(ch),
                "alfabeto": alfabeto(ch), "parece": PARECIDAS.get(ch),
            })
    for rotulo in visivel.split("."):
        alfs = {alfabeto(c) for c in rotulo} - {""}
        if len(alfs) > 1:
            alerta.append("mistura de alfabetos em '%s': %s" % (rotulo, ", ".join(sorted(alfs))))
        elif alfs and alfs != {"LATIN"} and any(c in PARECIDAS for c in rotulo):
            alerta.append("'%s' é todo em %s, mas imita letras latinas" % (rotulo, alfs.pop()))
    if any(imp["parece"] for imp in impostoras) and not alerta:
        alerta.append("letra de outro alfabeto que imita letra latina")
    imitacao = "".join(PARECIDAS.get(c, c) for c in visivel)
    return {
        "entrada": entrada, "visivel": visivel, "codigo": codigo,
        "tem_xn": "xn--" in codigo, "suspeito": bool(alerta),
        "alertas": alerta, "impostoras": impostoras,
        "parece_com": imitacao if imitacao != visivel else None,
    }


def marcar(visivel, impostoras, cor=True):
    pos = {i["posicao"] for i in impostoras}
    if not cor:
        return "".join("[%s]" % c if i in pos else c for i, c in enumerate(visivel))
    return "".join("\033[1;31m%s\033[0m" % c if i in pos else c for i, c in enumerate(visivel))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    como_json = "--json" in argv
    argv = [a for a in argv if a != "--json"]
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    codigo_saida = 0
    for entrada in argv:
        try:
            r = conferir(entrada)
        except ValueError as e:
            print("erro: %s (%s)" % (e, entrada), file=sys.stderr)
            codigo_saida = max(codigo_saida, 2)
            continue
        if como_json:
            print(json.dumps(r, ensure_ascii=False))
        else:
            cor = sys.stdout.isatty()
            print("Endereço que você vê : %s" % marcar(r["visivel"], r["impostoras"], cor))
            print("Endereço de verdade  : %s" % r["codigo"])
            if r["suspeito"]:
                print("SUSPEITO:")
                for a in r["alertas"]:
                    print("  - " + a)
                for i in r["impostoras"]:
                    print("  - letra %d: '%s' (%s, %s)%s" % (i["posicao"] + 1, i["letra"], i["codigo"], i["alfabeto"],
                          " parece '%s'" % i["parece"] if i["parece"] else ""))
                if r["parece_com"]:
                    print("  Imita: %s  -> NÃO é esse endereço." % r["parece_com"])
            elif r["tem_xn"]:
                print("Atenção: tem letra especial (forma xn--), sem mistura de alfabetos. Confira se é o site que você queria.")
            else:
                print("OK: só letras simples, sem letra de outro alfabeto.")
            print()
        if r["suspeito"]:
            codigo_saida = max(codigo_saida, 1)
    return codigo_saida


if __name__ == "__main__":
    sys.exit(main())
