# PLAYBOOK — Confere Link, da pasta vazia ao verificador com testes

Guia (o que é e por que importa): https://linnoff88-dev.github.io/arckhe-confere-link/guia/ · Kit pronto: https://github.com/linnoff88-dev/arckhe-confere-link

## 1. O que você vai construir

Um verificador local de **ataque homográfico** (endereço com letra de outro alfabeto que imita a de uma loja ou banco).
Você cola um endereço e ele mostra a letra impostora, a forma `xn--` (o nome como o computador vê) e avisa a mistura
de alfabetos. A mesma função entra no cadastro do seu sistema para recusar o endereço disfarçado.

```text
endereço colado ──> extrair o domínio ──> desfazer xn-- (o que a pessoa vê)
                                     └──> refazer xn-- (o que o computador vê)
                    cada letra fora do ASCII ──> alfabeto (nome Unicode) + "parece com"
                    ──> SUSPEITO (saída 1) · Atenção / OK (saída 0) · erro (saída 2)
```

## 2. Antes de começar

- Python 3.8 ou mais novo, só a biblioteca padrão. Para os testes: `pytest` (ou o `unittest` que já vem no Python).
- Custo: zero. Sem internet na hora de conferir, sem API.
- Testado em Linux, Python 3.12, em 09/12/2026, numa pasta vazia, com os passos abaixo.

## 3. A árvore final

```text
confere-link/
├── confere_link.py            # o verificador: CLI + função conferir()
├── tests/test_confere_link.py # 8 testes
└── CHECKLIST.md               # folha para leigo (3 passos + como ler o resultado)
```

## 4. Passos

Quem faz: 🧠 você · ⚙️ script · 🤖 Claude Code/Codex.

### Passo 1 — Criar a pasta (🧠)

```bash
mkdir -p ~/projetos/arckhe-confere-link/tests && cd ~/projetos/confere-link
```

Conferência: `pwd` → termina em `confere-link`.

### Passo 2 — Escrever o verificador (🤖 ou cópia)

Pedido para o Claude Code ou o Codex, aberto na pasta:

```text
Crie confere_link.py em Python 3.8+, só biblioteca padrão, sem internet. Ele recebe um ou mais endereços (URL completa, domínio solto ou já na forma xn--) e, para cada um: extrai o domínio com urllib.parse.urlsplit (acrescente "http://" se faltar o esquema); desfaz os rótulos "xn--" com o codec "punycode" para mostrar o que a pessoa vê, e refaz a forma xn-- para mostrar o que o computador vê; lista cada letra fora do ASCII com posição, código U+XXXX, alfabeto (primeira palavra de unicodedata.name) e a letra latina com que ela se parece, a partir de uma tabela curta de letras cirílicas e gregas parecidas. Marque SUSPEITO quando um rótulo misturar alfabetos, ou quando for todo num alfabeto não latino usando letras da tabela. Acento do português (açaí.com.br) não é suspeito: só "Atenção" por ter forma xn--. Exponha a função conferir(entrada) -> dict com as chaves entrada, visivel, codigo, tem_xn, suspeito, alertas, impostoras, parece_com, e levante ValueError para entrada vazia. Na CLI: --json imprime uma linha JSON por endereço; saída 0 = nada suspeito, 1 = suspeito, 2 = entrada inválida; a letra impostora em vermelho no terminal e entre colchetes fora dele. Não gere nem sugira domínios falsos para uso.
```

Ou copie o arquivo pronto do kit:

```bash
curl -fsSLO https://raw.githubusercontent.com/linnoff88-dev/arckhe-confere-link/main/confere_link.py
```

O trecho que decide (de `confere_link.py` no repo):

```python
for rotulo in visivel.split("."):
    alfs = {alfabeto(c) for c in rotulo} - {""}
    if len(alfs) > 1:
        alerta.append("mistura de alfabetos em '%s': %s" % (rotulo, ", ".join(sorted(alfs))))
    elif alfs and alfs != {"LATIN"} and any(c in PARECIDAS for c in rotulo):
        alerta.append("'%s' é todo em %s, mas imita letras latinas" % (rotulo, alfs.pop()))
```

Conferência: `python3 confere_link.py amazon.com; echo $?` → `OK: só letras simples…` e `0`.

### Passo 3 — Escrever os testes (🧠 ou 🤖)

`tests/test_confere_link.py` (as letras `а`, `р`, `ӏ`, `е` abaixo são cirílicas: copie e cole, não digite):

```python
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from confere_link import conferir, main

class T(unittest.TestCase):
    def test_latino_ok(self):
        r = conferir("https://amazon.com/ofertas")
        self.assertFalse(r["suspeito"]); self.assertEqual(r["codigo"], "amazon.com")
    def test_a_cirilico(self):
        r = conferir("https://аmazon.com")
        self.assertTrue(r["suspeito"]); self.assertTrue(r["codigo"].startswith("xn--"))
        self.assertEqual(r["impostoras"][0]["codigo"], "U+0430"); self.assertEqual(r["impostoras"][0]["parece"], "a")
        self.assertEqual(r["parece_com"], "amazon.com")
    def test_todo_cirilico(self):
        r = conferir("аррӏе.com")   # exemplo público de 2017
        self.assertTrue(r["suspeito"]); self.assertEqual(r["parece_com"], "apple.com")
    def test_forma_xn_de_entrada(self):
        r = conferir(conferir("аmazon.com")["codigo"])
        self.assertTrue(r["suspeito"]); self.assertEqual(r["visivel"], "аmazon.com")
    def test_acento_legitimo(self):
        r = conferir("https://açaí.com.br")
        self.assertFalse(r["suspeito"]); self.assertTrue(r["tem_xn"])
    def test_sem_esquema_e_porta(self):
        self.assertFalse(conferir("https://linnoff88-dev.github.io/arckhe-confere-link/arckhe-confere-link:443/x")["suspeito"])
    def test_vazio(self):
        self.assertEqual(main([""]), 2)
    def test_saida(self):
        self.assertEqual(main(["amazon.com"]), 0); self.assertEqual(main(["аmazon.com"]), 1)

if __name__ == "__main__":
    unittest.main()
```

Ou: `curl -fsSL -o tests/test_confere_link.py https://raw.githubusercontent.com/linnoff88-dev/arckhe-confere-link/main/tests/test_confere_link.py`

Conferência: `python3 -m unittest discover tests` → `Ran 8 tests` e `OK` (com pytest: `8 passed`).

### Passo 4 — Ligar no cadastro do seu sistema (🧠 + 🤖)

Exemplo mínimo (`cadastro_exemplo.py`, na mesma pasta):

```python
from confere_link import conferir

def aceitar(endereco):
    r = conferir(endereco)
    if r["suspeito"]:
        return "RECUSADO: " + "; ".join(r["alertas"]) + " (" + r["codigo"] + ")"
    return "aceito: " + r["codigo"]

print(aceitar("loja-exemplo.com.br"))
print(aceitar("xn--mazon-3ve.com"))
```

Conferência: `python3 cadastro_exemplo.py` → `aceito: loja-exemplo.com.br` e
`RECUSADO: mistura de alfabetos em 'аmazon': CYRILLIC, LATIN (xn--mazon-3ve.com)`.

Pedido para a IA no seu projeto: "Ache onde o meu sistema recebe endereços ou links do usuário e mostre onde chamar
`conferir()` do Confere Link para recusar o suspeito. Não mude nada antes do meu sim; com o sim, acrescente um teste
que prove a recusa."

## 5. Agendamento e monitoramento

Não há agendamento: ele roda quando você chama (à mão ou dentro do cadastro). No sistema, registre no log o `codigo`
e os `alertas` de cada recusa; o código de saída da CLI (0/1/2) serve para scripts.

## 6. Quando der errado

- `erro: entrada vazia` ou `não achei o endereço` (saída 2): a entrada não tem domínio. Cole o link inteiro ou o domínio.
- Teste do "а" cirílico falhando com `suspeito` falso: a letra do teste virou "a" comum ao ser digitada. Copie e cole o arquivo.
- Letra suspeita sem "parece com": a tabela `PARECIDAS` é curta. A mistura de alfabetos ainda dá SUSPEITO; acrescente a letra na tabela se quiser o "parece com".

## 7. Próximos passos

- Conferir uma lista de links de uma vez: `python3 confere_link.py $(cat links.txt)`; o código de saída é o pior deles.
- Usar `--json` para levar o resultado a planilha ou painel.
- Ampliar a tabela `PARECIDAS` com outros alfabetos (e um teste para cada letra nova).
