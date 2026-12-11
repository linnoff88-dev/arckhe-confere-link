# Confere Link

[![Confere Link: veja a letra falsa antes de clicar](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-confere-link/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

🎬 Vídeo: https://www.youtube.com/watch?v=nY8Mji2bWhE

## O que é

**Ataque homográfico: o golpe das letras que te enganam.** O golpista troca uma letra do endereço da loja ou do banco
por outra de outro alfabeto, com o mesmo desenho (o "&#x430;" russo no lugar do "a"), e o link leva você ao site de outro dono.
O Confere Link é um kit grátis para quem recebe link por mensagem, para quem orienta a família e para quem tem um sistema
que recebe endereços: você cola o endereço e ele mostra a letra impostora, o endereço de verdade (a forma `xn--`) e avisa
a mistura de alfabetos. O kit roda no seu computador, sem internet e sem API; precisa só do Python 3.8 ou mais novo.

## 📖 Guia de uso

Guia completo (landing + passo a passo, sem nada técnico): **https://linnoff88-dev.github.io/arckhe-confere-link/guia/**

[Conferir um link no guia](https://linnoff88-dev.github.io/arckhe-confere-link/guia/#verificar). Cole o endereço para procurar sinais de homógrafo. A análise ocorre no navegador, sem abrir nem enviar o endereço.

- Checklist para leigo (3 passos + como ler o resultado): [CHECKLIST.md](CHECKLIST.md)
- Construir do zero: [PLAYBOOK.md](PLAYBOOK.md)

## Para começar sem programar

Abra o Claude Code ou o Codex numa pasta sua e cole:

```text
Leia o repositório https://github.com/linnoff88-dev/arckhe-confere-link (o README, o CHECKLIST.md e o confere_link.py). Me explique em linguagem simples o que ele confere e o que ele não confere. Não instale nem mude nada antes do meu sim. Com o meu sim: baixe o kit numa pasta minha, rode os testes e me mostre que passaram. Depois, cada vez que eu colar um endereço, rode o Confere Link sem abrir o link e me explique a resposta (SUSPEITO, Atenção ou OK) e o que eu devo fazer. Se eu tiver um sistema que recebe endereços ou links (um cadastro, por exemplo), olhe o meu projeto e me diga onde a checagem entraria para recusar o endereço suspeito, sem mudar nada antes do meu sim.
```

## O que ele não faz

- Não pega imitação feita só com letras comuns (uma palavra a mais, "rn" no lugar de "m", zero no lugar do "o").
- Não diz se um site é seguro: **OK** quer dizer só "sem letra de outro alfabeto".
- Não consulta lista de sites de golpe e não abre o link.
- A lista de letras parecidas é curta (as mais usadas do cirílico e do grego). A mistura de alfabetos ele avisa sempre.

---

## Instalação técnica

### Pré-requisitos

- Python 3.8+ (só a biblioteca padrão; nenhuma dependência).
- Para os testes: `pytest` (ou `python3 -m unittest`).
- Testado em Linux com Python 3.12, em 09/12/2026.

### Baixar

```bash
git clone https://github.com/linnoff88-dev/arckhe-confere-link.git
cd confere-link
```

### Conferir um endereço

```bash
python3 confere_link.py "https://exemplo.com/caminho"
python3 confere_link.py --json "endereço"        # uma linha JSON por endereço
python3 confere_link.py "end1" "end2" "end3"      # vários de uma vez
```

Saída de verdade (o "&#x430;" da primeira letra é o cirílico U+0430):

```text
Endereço que você vê : [а]mazon.com
Endereço de verdade  : xn--mazon-3ve.com
SUSPEITO:
  - mistura de alfabetos em 'аmazon': CYRILLIC, LATIN
  - letra 1: 'а' (U+0430, CYRILLIC) parece 'a'
  Imita: amazon.com  -> NÃO é esse endereço.
```

No terminal a letra impostora sai em vermelho; redirecionada para arquivo, entre colchetes.

| Resposta | Quando | Código de saída |
|---|---|---|
| `SUSPEITO` | letra de outro alfabeto que imita uma latina, ou alfabetos misturados no mesmo rótulo | 1 |
| `Atenção` | letra especial (forma `xn--`) sem mistura de alfabetos, ex.: `açaí.com.br` | 0 |
| `OK` | só letras simples | 0 |
| erro | entrada vazia ou sem domínio | 2 |

Com vários endereços, o código de saída é o pior deles.

### No seu sistema (cadastro que recebe endereços)

```python
from confere_link import conferir

r = conferir(endereco)          # aceita URL completa, domínio solto ou a forma xn--
if r["suspeito"]:
    recusar(r["codigo"], r["alertas"])
```

O dicionário devolvido tem: `entrada`, `visivel` (como a pessoa vê), `codigo` (forma `xn--`), `tem_xn`, `suspeito`,
`alertas`, `impostoras` (posição, letra, código `U+XXXX`, alfabeto, com que letra latina se parece) e `parece_com`
(o endereço imitado, ou `None`). `conferir()` levanta `ValueError` para entrada vazia ou sem domínio.

### Como funciona por dentro

1. `extrair_host` tira o domínio da entrada (aceita sem `https://`, com porta e caminho).
2. `de_punycode` desfaz a forma `xn--` para ver o que a pessoa veria; `para_punycode` faz o caminho inverso.
3. Cada letra fora do ASCII vira uma "impostora" com o alfabeto tirado do nome Unicode (`unicodedata`).
4. Alerta quando um rótulo mistura alfabetos, ou quando é todo num alfabeto não latino e usa letras da tabela `PARECIDAS`.

### Testes

```bash
python3 -m pytest -q tests        # ou: python3 -m unittest discover tests
```

8 casos em `tests/test_confere_link.py`: endereço latino comum, "&#x430;" cirílico, nome todo em cirílico (o caso
apple.com de 2017), entrada já na forma `xn--`, acento legítimo (`açaí.com.br` não é suspeito), endereço sem esquema
e com porta, entrada vazia (saída 2) e códigos de saída 0/1.

### Arquivos

| Arquivo | O que é |
|---|---|
| `confere_link.py` | o verificador (CLI + função `conferir`) |
| `tests/test_confere_link.py` | os 8 testes |
| `CHECKLIST.md` | folha para leigo: 3 passos e como ler o resultado |
| `PLAYBOOK.md` | da pasta vazia ao verificador com testes |
| `guia/` | a página do guia (PT, `en/`, `es/`), servida pelo GitHub Pages |

## O processo, do início ao fim

Quem faz: 🧠 você numa sessão com a IA · ⚙️ script · 🤖 `claude -p` (não usado neste kit).

| # | Passo | Comando | Quem |
|---|---|---|---|
| 1 | Pedir à IA que leia o kit e explique (não muda nada sem o seu sim) | colar o pedido de "Para começar sem programar" | 🧠 |
| 2 | Baixar o kit | `git clone https://github.com/linnoff88-dev/arckhe-confere-link.git` | ⚙️ |
| 3 | Rodar os testes | `python3 -m pytest -q tests` | ⚙️ |
| 4 | Conferir um endereço que chegou | `python3 confere_link.py "<endereço>"` | ⚙️ |
| 5 | Decidir pelo resultado (SUSPEITO: não entrar; Atenção: conferir; OK: seguir o checklist) | ler a saída / `CHECKLIST.md` | 🧠 |
| 6 | (sistema) Pôr a checagem no cadastro | `from confere_link import conferir` | 🧠 |
| 7 | (manutenção) Publicar mudança do guia | `git push` → GitHub Pages (Actions) publica `guia/` | ⚙️ |

## Fontes

- Ataque homográfico (IDN homograph attack) e o caso apple.com de 2017: https://en.wikipedia.org/wiki/IDN_homograph_attack
- Alerta da ICANN, fevereiro de 2005: https://www.icann.org/en/announcements/details/icann-statement-on-idn-homograph-attacks-and-request-for-public-comment-23-2-2005-en
- Forma punycode (`xn--`): RFC 3492.

Kit defensivo: ele mostra a letra falsa; não gera nem sugere endereços falsos.

**ARCKHÉ AI** · https://linnoff88-dev.github.io/arckhe-confere-link
