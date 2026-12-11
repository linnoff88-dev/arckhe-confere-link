# Confere Link

[![Confere Link: detecta la letra falsa antes de hacer clic](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-confere-link/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

🎬 Video: https://www.youtube.com/watch?v=nY8Mji2bWhE

## Qué es

**Ataque homográfico: la estafa de las letras que te engañan.** El estafador cambia una letra de la dirección de una tienda o un banco
por otra de un alfabeto distinto que se ve igual (la «&#x430;» rusa en lugar de la «a»). El enlace te lleva a un sitio que pertenece a otra persona.
Confere Link es un kit gratis para quienes reciben enlaces por mensaje, orientan a su familia o tienen un sistema que recibe direcciones.
Pega la dirección y el kit te muestra la letra falsa y la dirección real (en la forma `xn--`). También te avisa si hay una mezcla de alfabetos.
El kit funciona en tu computadora, sin internet y sin API. Solo necesitas Python 3.8 o una versión más reciente.

## 📖 Guía de uso

Guía completa (página de presentación y paso a paso, sin tecnicismos): **https://linnoff88-dev.github.io/arckhe-confere-link/guia/es/**

[Comprobar un enlace en la guía](https://linnoff88-dev.github.io/arckhe-confere-link/guia/es/#verificar). Pega una dirección para buscar indicios de homógrafos. El navegador la comprueba sin abrir ni enviar la dirección.

- Lista de verificación para principiantes (3 pasos y cómo leer el resultado): [CHECKLIST.md](CHECKLIST.md) (en portugués)
- Cómo crear el verificador desde cero: [PLAYBOOK.md](PLAYBOOK.md) (en portugués)

## Para empezar sin programar

Abre Claude Code o Codex en una carpeta tuya y pega lo siguiente:

```text
Lee el repositorio https://github.com/linnoff88-dev/arckhe-confere-link (el README, el CHECKLIST.md y el confere_link.py). Explícame con palabras sencillas qué comprueba y qué no comprueba. No instales ni cambies nada hasta que te dé permiso. Cuando te diga que sí, descarga el kit en una carpeta mía, ejecuta las pruebas y muéstrame que pasaron. Después, cada vez que pegue una dirección, ejecuta Confere Link sin abrir el enlace. Explícame qué significa la respuesta (SUSPEITO, Atenção u OK) y qué debo hacer. Si tengo un sistema que recibe direcciones o enlaces, como un formulario de registro, revisa mi proyecto y dime dónde agregarías la verificación para rechazar la dirección sospechosa. No cambies nada hasta que te dé permiso.
Responde en español.
```

## Qué no hace

- No detecta imitaciones hechas solo con letras comunes (una palabra de más, «rn» en lugar de «m» o un cero en lugar de «o»).
- No te dice si un sitio es seguro. **OK** solo quiere decir «sin letras de otro alfabeto».
- No consulta listas de sitios fraudulentos ni abre el enlace.
- La lista de letras parecidas es corta. Incluye las más usadas de los alfabetos cirílico y griego. El kit siempre te avisa si hay una mezcla de alfabetos.

---

## Instalación técnica

### Requisitos previos

- Python 3.8+ (solo la biblioteca estándar, sin dependencias).
- Para las pruebas: `pytest` (o `python3 -m unittest`).
- Probado en Linux con Python 3.12 el 9 de diciembre de 2026.

### Descargar

```bash
git clone https://github.com/linnoff88-dev/arckhe-confere-link.git
cd confere-link
```

### Verificar una dirección

```bash
python3 confere_link.py "https://exemplo.com/caminho"
python3 confere_link.py --json "endereço"        # una línea JSON por dirección
python3 confere_link.py "end1" "end2" "end3"      # varias a la vez
```

Salida real (la «&#x430;» inicial es la letra cirílica U+0430):

```text
Endereço que você vê : [а]mazon.com
Endereço de verdade  : xn--mazon-3ve.com
SUSPEITO:
  - mistura de alfabetos em 'аmazon': CYRILLIC, LATIN
  - letra 1: 'а' (U+0430, CYRILLIC) parece 'a'
  Imita: amazon.com  -> NÃO é esse endereço.
```

En la terminal, la letra falsa aparece en rojo. Si rediriges la salida a un archivo, aparece entre corchetes.

| Respuesta | Cuándo | Código de salida |
|---|---|---|
| `SUSPEITO` | (Sospechoso) Una letra de otro alfabeto imita a una letra latina, o hay una mezcla de alfabetos en la misma etiqueta. | 1 |
| `Atenção` | (Atención) Hay una letra especial (forma `xn--`) sin mezcla de alfabetos, como en `açaí.com.br`. | 0 |
| `OK` | (De acuerdo) Solo hay letras simples. | 0 |
| error | La entrada está vacía o no tiene dominio. | 2 |

Si verificas varias direcciones, el programa devuelve el código de salida más alto.

### En tu sistema (formulario de registro que recibe direcciones)

```python
from confere_link import conferir

r = conferir(endereco)          # aceita URL completa, domínio solto ou a forma xn--
if r["suspeito"]:
    recusar(r["codigo"], r["alertas"])
```

El diccionario que devuelve contiene `entrada`, `visivel` (como la ve la persona), `codigo` (forma `xn--`), `tem_xn`, `suspeito`,
`alertas`, `impostoras` (posición, letra, código `U+XXXX`, alfabeto y letra latina a la que se parece) y `parece_com`
(la dirección imitada o `None`). `conferir()` genera un `ValueError` si la entrada está vacía o no tiene dominio.

### Cómo funciona por dentro

1. `extrair_host` extrae el dominio de la entrada. Acepta direcciones sin `https://`, con puerto y ruta.
2. `de_punycode` decodifica la forma `xn--` para mostrar lo que vería una persona. `para_punycode` hace la conversión inversa.
3. El programa marca cada letra fuera de ASCII como «impostora» e identifica su alfabeto a partir del nombre Unicode (`unicodedata`).
4. Te avisa si una etiqueta mezcla alfabetos o si está escrita por completo en un alfabeto no latino y usa letras de la tabla `PARECIDAS`.

### Pruebas

```bash
python3 -m pytest -q tests        # o: python3 -m unittest discover tests
```

8 casos en `tests/test_confere_link.py`: dirección común con letras latinas, «&#x430;» cirílica, nombre escrito por completo en cirílico (el caso
de apple.com de 2017), entrada ya en la forma `xn--`, acento legítimo (`açaí.com.br` no es sospechoso), dirección sin esquema
y con puerto, entrada vacía (salida 2) y códigos de salida 0/1.

### Archivos

| Archivo | Qué es |
|---|---|
| `confere_link.py` | El verificador (línea de comandos y función `conferir`). |
| `tests/test_confere_link.py` | Las 8 pruebas. |
| `CHECKLIST.md` | Hoja para principiantes con 3 pasos y cómo leer el resultado. |
| `PLAYBOOK.md` | Cómo pasar de una carpeta vacía a un verificador con pruebas. |
| `guia/` | La página de la guía (PT, `en/`, `es/`), alojada en GitHub Pages. |

## El proceso, de principio a fin

Quién interviene: 🧠 tú en una sesión con la IA · ⚙️ script · 🤖 `claude -p` (no se usa en este kit).

| # | Paso | Comando | Quién |
|---|---|---|---|
| 1 | Pide a la IA que lea el kit y te lo explique (no cambia nada sin tu permiso). | Pega el pedido de «Para empezar sin programar». | 🧠 |
| 2 | Descarga el kit. | `git clone https://github.com/linnoff88-dev/arckhe-confere-link.git` | ⚙️ |
| 3 | Ejecuta las pruebas. | `python3 -m pytest -q tests` | ⚙️ |
| 4 | Verifica una dirección que recibiste. | `python3 confere_link.py "<endereço>"` | ⚙️ |
| 5 | Decide según el resultado (SUSPEITO: no entres. Atenção: revisa la dirección. OK: sigue la lista de verificación). | Lee la salida o consulta `CHECKLIST.md`. | 🧠 |
| 6 | (Sistema) Agrega la verificación al formulario de registro. | `from confere_link import conferir` | 🧠 |
| 7 | (Mantenimiento) Publica un cambio en la guía. | `git push` → GitHub Pages (Actions) publica `guia/`. | ⚙️ |

## Fuentes

- Ataque homográfico (IDN homograph attack) y el caso de apple.com de 2017: https://en.wikipedia.org/wiki/IDN_homograph_attack
- Alerta de la ICANN, febrero de 2005: https://www.icann.org/en/announcements/details/icann-statement-on-idn-homograph-attacks-and-request-for-public-comment-23-2-2005-en
- Forma punycode (`xn--`): RFC 3492.

Este kit defensivo te muestra la letra falsa. No genera ni sugiere direcciones falsas.

**ARCKHÉ AI** · https://linnoff88-dev.github.io/arckhe-confere-link