// Demo local do DAS MEI 2027: nucleo espelhado da API, contrato testado.
function formatarReais(centavos) {
  if (centavos == null) return "";
  const inteiro = String(Math.floor(centavos / 100)).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  return "R$ " + inteiro + "," + String(centavos % 100).padStart(2, "0");
}
function paraCentavos(texto, campo) {
  const limpo = String(texto).trim().replace(/\./g, "").replace(",", ".");
  if (!/^\d+(\.\d{1,2})?$/.test(limpo)) throw new Error(campo + ": informe um valor em reais, por exemplo 1000 ou 1000,50.");
  const centavos = Math.round(Number(limpo) * 100);
  if (centavos <= 0 || centavos > 99999999999) throw new Error(campo + ": valor fora do intervalo suportado.");
  return centavos;
}
function vencimento(ano, mes) {
  let a = ano, m = mes + 1;
  if (m === 13) { a += 1; m = 1; }
  const d = new Date(Date.UTC(a, m - 1, 20));
  while (d.getUTCDay() === 0 || d.getUTCDay() === 6) d.setUTCDate(d.getUTCDate() + 1);
  return d.toISOString().slice(0, 10);
}
function consultar(entrada) {
  const data = entrada.dataEmissao;
  const ano = Number(data.slice(0, 4)), mes = Number(data.slice(5, 7));
  if (data < "2026-01-01" || data > "2027-12-31") throw new Error("Competencia fora do recorte suportado de 2026-01 a 2027-12: valor nao publicado para esta competencia.");
  const minimo = data >= "2027-01-01" ? 174300 : 162100;
  const percentual = entrada.regime === "caminhoneiro" ? 12 : 5;
  const inss = Math.round(minimo * percentual / 100);
  const icms = ["comercio", "industria", "comercio_servicos", "caminhoneiro"].includes(entrada.regime) ? 100 : 0;
  const iss = ["servicos", "comercio_servicos"].includes(entrada.regime) ? 500 : 0;
  const adicional = entrada.operacao === "com_adicional_cbs_ibs" ? 100 : 0;
  const total = inss + icms + iss + adicional;
  const avisos = ["Confira o valor final no PGMEI antes de pagar. Nao substitui orientacao contabil."];
  if (adicional) avisos.push("Cenario com adicional de R$ 1 de CBS e IBS: inicio adiado para 01/03/2027 e pendente de confirmacao.");
  if (data < "2027-01-01") avisos.push("Competencia de 2026: salario minimo antigo de R$ 1.621.");
  return {
    atividade: entrada.regime, competencia: data.slice(0, 7),
    salario_minimo_centavos: minimo, inss_percentual: percentual,
    inss_centavos: inss, icms_centavos: icms, iss_centavos: iss,
    adicional_cbs_ibs_centavos: adicional, total_centavos: total,
    total: formatarReais(total), vencimento: vencimento(ano, mes),
    vigencia: "Salario minimo de R$ 1.743 desde 01/01/2027 (Decreto 13.219/2026).",
    fundamento: "Decreto 13.219/2026; INSS de 5% do minimo (12% caminhoneiro); ICMS R$ 1 e ISS R$ 5 conforme a atividade.",
    fontes: ["decreto-13219-2026", "pgmei-simples-nacional"], avisos, versao_dados: "2026.12.31",
  };
}
if (typeof module !== "undefined" && module.exports) {
  module.exports = { consultar, paraCentavos, formatarReais };
}
if (typeof document !== "undefined") {
  const $ = (id) => document.getElementById(id);
  function lerEntrada() {
    const data = $("data-emissao").value;
    if (!/^\d{4}-\d{2}-\d{2}$/.test(data)) throw new Error("Competencia: informe a data, por exemplo 15/01/2027.");
    const bruto = $("valor-base").value.trim();
    return { regime: $("regime").value, documento: $("documento").value,
      operacao: $("operacao").value, dataEmissao: data,
      valorBaseCentavos: bruto === "" ? null : paraCentavos(bruto, "Faturamento") };
  }
  function atualizar() {
    const erro = $("erro"); const carregando = $("carregando");
    if (carregando) carregando.hidden = true;
    document.querySelector(".resultado").setAttribute("aria-busy", "false");
    try {
      const r = consultar(lerEntrada());
      erro.hidden = true;
      $("fase").textContent = "Competencia " + r.competencia + ": DAS de " + r.total + ", vencimento em " + r.vencimento.split("-").reverse().join("/") + ".";
      $("carimbo").textContent = "guia de janeiro";
      $("cbs").textContent = formatarReais(r.inss_centavos);
      $("ibs-estadual").textContent = formatarReais(r.icms_centavos);
      $("ibs-municipal").textContent = formatarReais(r.iss_centavos);
      $("ibs-total").textContent = formatarReais(r.adicional_cbs_ibs_centavos);
      $("valor-cbs").textContent = " INSS " + r.inss_percentual + "%";
      $("valor-ibs").textContent = " total " + r.total;
      $("destaque").textContent = r.vencimento.split("-").reverse().join("/");
      $("vigencia").textContent = r.vigencia;
      $("destaque-obs").textContent = "Confira a guia no PGMEI: a API calcula, nao emite guia.";
      $("fundamento").textContent = "Fundamento: " + r.fundamento;
      $("avisos").replaceChildren(...r.avisos.map((texto) => {
        const item = document.createElement("li"); item.textContent = texto; return item;
      }));
      $("json-resposta").textContent = JSON.stringify(r, null, 2);
    } catch (falha) { erro.textContent = falha.message; erro.hidden = false; $("cbs").textContent = "não publicado para esta competencia"; }
  }
  const EXEMPLOS = {
    janeiro: { regime: "comercio", documento: "das_mensal", operacao: "sem_adicional", data: "2027-01-15", valor: "1000" },
    teste: { regime: "servicos", documento: "das_mensal", operacao: "sem_adicional", data: "2026-12-15", valor: "1000" },
    reduzida: { regime: "comercio_servicos", documento: "das_mensal", operacao: "com_adicional_cbs_ibs", data: "2027-03-15", valor: "250" },
    simples: { regime: "caminhoneiro", documento: "das_mensal", operacao: "sem_adicional", data: "2027-01-15", valor: "1000" },
  };
  function aplicarExemplo(nome) {
    const e = EXEMPLOS[nome];
    $("regime").value = e.regime; $("documento").value = e.documento;
    $("operacao").value = e.operacao; $("data-emissao").value = e.data;
    $("valor-base").value = e.valor; atualizar();
  }
  document.querySelectorAll("[data-exemplo]").forEach((botao) => {
    botao.addEventListener("click", () => aplicarExemplo(botao.dataset.exemplo));
  });
  $("formulario").addEventListener("input", atualizar);
  $("formulario").addEventListener("submit", (evento) => evento.preventDefault());
  aplicarExemplo("janeiro");
}
