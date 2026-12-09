(() => {
  "use strict";

  // Mesma tabela de letras parecidas do kit Python.
  const parecidas = {
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "і": "i",
    "ј": "j", "ѕ": "s", "һ": "h", "ӏ": "l", "ԁ": "d", "ԛ": "q", "ԝ": "w", "ʏ": "y",
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O", "Р": "P",
    "С": "C", "Т": "T", "Х": "X", "α": "a", "ο": "o", "ν": "v", "τ": "t", "ι": "i",
    "κ": "k", "ρ": "p", "υ": "u", "Α": "A", "Β": "B", "Ε": "E", "Ζ": "Z", "Η": "H",
    "Ι": "I", "Κ": "K", "Μ": "M", "Ν": "N", "Ο": "O", "Ρ": "P", "Τ": "T", "Χ": "X",
    "Υ": "Y",
  };
  const alfabetos = [
    /\p{Script=Latin}/u, /\p{Script=Cyrillic}/u, /\p{Script=Greek}/u,
    /\p{Script=Arabic}/u, /\p{Script=Hebrew}/u, /\p{Script=Devanagari}/u,
    /[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}]/u,
    /\p{Script=Hangul}/u, /\p{Script=Thai}/u, /\p{Script=Armenian}/u,
    /\p{Script=Georgian}/u,
  ];

  // RFC 3492, seção 6.2. O URL do navegador valida o rótulo antes da decodificação.
  function decodificar(rotulo) {
    if (!rotulo.startsWith("xn--")) return rotulo;
    const codigo = rotulo.slice(4);
    const delimitador = codigo.lastIndexOf("-");
    const pontos = [...codigo.slice(0, Math.max(0, delimitador))].map(letra => letra.codePointAt(0));
    let cursor = delimitador + 1;
    let valor = 128;
    let indice = 0;
    let vies = 72;
    while (cursor < codigo.length) {
      const anterior = indice;
      let peso = 1;
      for (let base = 36; ; base += 36) {
        const digito = "abcdefghijklmnopqrstuvwxyz0123456789".indexOf(codigo[cursor++]);
        if (digito < 0 || cursor > codigo.length) throw new Error("Punycode inválido");
        indice += digito * peso;
        const limite = Math.max(1, Math.min(26, base - vies));
        if (digito < limite) break;
        peso *= 36 - limite;
      }
      const tamanho = pontos.length + 1;
      let delta = Math.floor((indice - anterior) / (anterior === 0 ? 700 : 2));
      delta += Math.floor(delta / tamanho);
      vies = 0;
      while (delta > 455) {
        delta = Math.floor(delta / 35);
        vies += 36;
      }
      vies += Math.floor(36 * delta / (delta + 38));
      valor += Math.floor(indice / tamanho);
      indice %= tamanho;
      pontos.splice(indice++, 0, valor);
    }
    return String.fromCodePoint(...pontos);
  }

  function conferir(entrada) {
    const texto = entrada.trim();
    if (!texto || /[\u0000-\u0020\u007f\\]/u.test(texto)) throw new Error("Endereço inválido");
    const endereco = texto.startsWith("//") ? "https:" + texto :
      /^[a-z][a-z\d+.-]*:\/\//i.test(texto) ? texto : "https://" + texto;
    const url = new URL(endereco);
    const codigo = url.hostname.replace(/\.$/, "");
    if (!["http:", "https:"].includes(url.protocol) || url.username || url.password || codigo.length > 253) {
      throw new Error("Endereço inválido");
    }
    const rotulos = codigo.split(".");
    if (rotulos.length < 2 || rotulos.some(rotulo =>
      !/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/i.test(rotulo))) {
      throw new Error("Domínio inválido");
    }
    const legiveis = rotulos.map(decodificar);
    const dominio = legiveis.join(".");
    const parecidasNoDominio = Array.from(dominio, (letra, indice) => ({
      letra, posicao: indice + 1, equivalente: parecidas[letra],
    })).filter(item => item.equivalente);
    const misturado = legiveis.some(rotulo => {
      const scripts = [...rotulo].filter(letra => /\p{L}/u.test(letra))
        .map(letra => alfabetos.findIndex(alfabeto => alfabeto.test(letra)));
      return new Set(scripts).size > 1;
    });
    return {
      codigo,
      dominio,
      parecidas: parecidasNoDominio,
      misturado,
      estado: misturado || parecidasNoDominio.length ? "suspeito" :
        rotulos.some(rotulo => rotulo.startsWith("xn--")) ? "atencao" : "comum",
    };
  }

  const form = document.querySelector("#form-verificador");
  const campo = form.querySelector("input");
  const resultado = document.querySelector("#resultado-verificador");
  const titulo = resultado.querySelector("strong");
  const detalhe = resultado.querySelector("p");

  form.addEventListener("submit", evento => {
    evento.preventDefault();
    campo.removeAttribute("aria-invalid");
    try {
      const retorno = conferir(campo.value);
      titulo.textContent = form.dataset[retorno.estado];
      const campos = [form.dataset.dominio + " " + retorno.dominio];
      if (retorno.codigo !== retorno.dominio) campos.push(form.dataset.codigo + " " + retorno.codigo);
      if (retorno.parecidas.length) {
        const letras = retorno.parecidas.map(({letra, posicao, equivalente}) => {
          const codigo = letra.codePointAt(0).toString(16).toUpperCase().padStart(4, "0");
          return form.dataset.posicao + " " + posicao + " — " + letra + " (U+" + codigo + ") " +
            form.dataset.equivale + " “" + equivalente + "”";
        });
        campos.push(form.dataset.parecidas + "\n" + letras.join("\n"));
      }
      if (retorno.misturado) campos.push(form.dataset.mistura);
      detalhe.textContent = campos.join("\n");
    } catch {
      titulo.textContent = form.dataset.invalido;
      detalhe.textContent = "";
      campo.setAttribute("aria-invalid", "true");
    }
  });

  campo.addEventListener("input", () => {
    campo.removeAttribute("aria-invalid");
    titulo.textContent = "";
    detalhe.textContent = "";
  });

  form.hidden = false;
})();
