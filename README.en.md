# Confere Link

[![Confere Link: spot the fake letter before you click](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-confere-link/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

🎬 Video: https://www.youtube.com/watch?v=nY8Mji2bWhE

## What it is

**Homograph attack: a scam that tricks you with lookalike letters.** A scammer replaces a letter in a store or bank’s web address
with a letter from another alphabet that looks the same (the Russian "&#x430;" in place of "a"). The link takes you to a site someone else owns.
Confere Link is a free kit for anyone who gets links in messages, helps family members stay safe, or runs a system that accepts web addresses.
Paste the address and the kit shows you the fake letter and the actual address (the `xn--` form). It also warns you when alphabets are mixed.
The kit runs on your computer without internet access or an API. All you need is Python 3.8 or later.

## 📖 User guide

Full guide (landing page and step-by-step instructions in plain language): **https://linnoff88-dev.github.io/arckhe-confere-link/guia/en/**

[Check a link in the guide](https://linnoff88-dev.github.io/arckhe-confere-link/guia/en/#verificar). Paste an address to check for signs of a homograph. The browser checks it without opening or transmitting the address.

- Beginner’s checklist (3 steps and how to read the result): [CHECKLIST.md](CHECKLIST.md) (in Portuguese)
- Build it from scratch: [PLAYBOOK.md](PLAYBOOK.md) (in Portuguese)

## Get started without coding

Open Claude Code or Codex in one of your folders and paste this:

```text
Read the repository at https://github.com/linnoff88-dev/arckhe-confere-link (the README, CHECKLIST.md, and confere_link.py). Explain in plain language what it checks and what it doesn’t check. Don’t install or change anything until I say yes. Once I say yes, download the kit into one of my folders, run the tests, and show me that they passed. Then, whenever I paste an address, run Confere Link without opening the link. Explain the result (SUSPEITO, Atenção, or OK) and what I should do. If I have a system that accepts addresses or links (a signup form, for example), look at my project and tell me where to add the check to reject suspicious addresses. Don’t change anything until I say yes.
Respond in English.
```

## What it doesn’t do

- It doesn’t catch lookalikes made with ordinary letters and digits, such as an extra word, "rn" in place of "m", or a zero in place of "o".
- It doesn’t tell you whether a site is safe. **OK** only means there are no letters from another alphabet.
- It doesn’t check a list of scam sites or open the link.
- The list of lookalike letters is short. It covers the most commonly used Cyrillic and Greek lookalikes. The kit always warns you when alphabets are mixed.

---

## Technical installation

### Prerequisites

- Python 3.8+ (standard library only, with no dependencies).
- For tests: `pytest` (or `python3 -m unittest`).
- Tested on Linux with Python 3.12 on December 9, 2026.

### Download

```bash
git clone https://github.com/linnoff88-dev/arckhe-confere-link.git
cd confere-link
```

### Check an address

```bash
python3 confere_link.py "https://exemplo.com/caminho"
python3 confere_link.py --json "endereço"        # one JSON line per address
python3 confere_link.py "end1" "end2" "end3"      # several addresses at once
```

Actual output. The first letter, "&#x430;", is Cyrillic U+0430.

```text
Endereço que você vê : [а]mazon.com
Endereço de verdade  : xn--mazon-3ve.com
SUSPEITO:
  - mistura de alfabetos em 'аmazon': CYRILLIC, LATIN
  - letra 1: 'а' (U+0430, CYRILLIC) parece 'a'
  Imita: amazon.com  -> NÃO é esse endereço.
```

In the terminal, the fake letter appears in red. If you redirect the output to a file, it appears in square brackets.

| Result | When | Exit code |
|---|---|---|
| `SUSPEITO` | (Suspicious) A letter from another alphabet looks like a Latin letter, or one domain label mixes alphabets | 1 |
| `Atenção` | (Caution) A special letter (`xn--` form) appears without mixed alphabets, as in `açaí.com.br` | 0 |
| `OK` | (OK) Only ordinary letters | 0 |
| error | Empty input or missing domain | 2 |

When you check several addresses, the command returns the highest exit code.

### In your system (a signup form that accepts addresses)

```python
from confere_link import conferir

r = conferir(endereco)          # aceita URL completa, domínio solto ou a forma xn--
if r["suspeito"]:
    recusar(r["codigo"], r["alertas"])
```

The returned dictionary contains `entrada`, `visivel` (what the user sees), `codigo` (the `xn--` form), `tem_xn`, `suspeito`,
`alertas`, `impostoras` (position, letter, `U+XXXX` code, alphabet, and the Latin letter it resembles), and `parece_com`
(the address it imitates, or `None`). `conferir()` raises `ValueError` if the input is empty or has no domain.

### How it works

1. `extrair_host` extracts the domain from the input. It accepts addresses without `https://` and addresses with a port and path.
2. `de_punycode` decodes the `xn--` form to show what the user would see. `para_punycode` converts it back.
3. Each non-ASCII letter is recorded as a potential lookalike. Its alphabet comes from its Unicode name (`unicodedata`).
4. The checker warns you when a domain label mixes alphabets or uses only non-Latin letters and includes a lookalike from the `PARECIDAS` table.

### Tests

```bash
python3 -m pytest -q tests        # or: python3 -m unittest discover tests
```

`tests/test_confere_link.py` covers 8 cases. They include an ordinary Latin-script address, a Cyrillic "&#x430;", a name written entirely in Cyrillic (the 2017
apple.com case), input already in `xn--` form, a legitimate accent (`açaí.com.br` is safe to mark as `Atenção`), an address with a port
and no scheme, empty input (exit code 2), and exit codes 0 and 1.

### Files

| File | What it is |
|---|---|
| `confere_link.py` | The checker (CLI and `conferir` function) |
| `tests/test_confere_link.py` | The 8 tests |
| `CHECKLIST.md` | A beginner’s handout with 3 steps and help reading the result (in Portuguese) |
| `PLAYBOOK.md` | A walkthrough from an empty folder to a working checker with tests (in Portuguese) |
| `guia/` | The guide page (PT, `en/`, `es/`), hosted on GitHub Pages |

## The process, start to finish

🧠 You in a session with the AI · ⚙️ Script · 🤖 `claude -p` (unused in this kit).

| # | Step | Command | Who |
|---|---|---|---|
| 1 | Ask the AI to read and explain the kit (changes require your approval) | Paste the prompt from “Get started without coding” | 🧠 |
| 2 | Download the kit | `git clone https://github.com/linnoff88-dev/arckhe-confere-link.git` | ⚙️ |
| 3 | Run the tests | `python3 -m pytest -q tests` | ⚙️ |
| 4 | Check an address you received | `python3 confere_link.py "<endereço>"` | ⚙️ |
| 5 | Act on the result (`SUSPEITO`: don’t visit the site, `Atenção`: double-check the address, `OK`: follow the checklist) | Read the output or `CHECKLIST.md` (in Portuguese) | 🧠 |
| 6 | Add the check to your system’s signup form | `from confere_link import conferir` | 🧠 |
| 7 | Publish a guide update as part of maintenance | `git push` → GitHub Pages (Actions) publishes `guia/` | ⚙️ |

## Sources

- IDN homograph attacks and the 2017 apple.com case: https://en.wikipedia.org/wiki/IDN_homograph_attack
- ICANN alert, February 2005: https://www.icann.org/en/announcements/details/icann-statement-on-idn-homograph-attacks-and-request-for-public-comment-23-2-2005-en
- Punycode (`xn--`): RFC 3492.

This defensive kit shows you the fake letter without generating or suggesting fake addresses.

**ARCKHÉ AI** · https://linnoff88-dev.github.io/arckhe-confere-link