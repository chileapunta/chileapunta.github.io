"use strict";

document.addEventListener("DOMContentLoaded", iniciarArchivo);

async function iniciarArchivo() {
  const $ = id => document.getElementById(id);
  const resultados = $("resultados");
  if (!resultados) return;

  const elemento = (tag, text, clase) => {
    const e = document.createElement(tag);
    if (clase) e.className = clase;
    if (text !== undefined && text !== null) e.textContent = String(text);
    return e;
  };

  function urlSegura(valor) {
    if (!valor) return "";
    try {
      const url = new URL(valor, document.baseURI);
      return ["https:", "http:"].includes(url.protocol) ? url.href : "";
    } catch { return ""; }
  }

  function normalizar(texto) {
    return String(texto ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  }

  function crearFoto(a, destacada = false) {
    const url = urlSegura(a.imagen);
    if (!url) return null;
    const img = elemento("img", null, destacada ? "" : "entry-photo");
    img.src = url;
    img.alt = a.descripcion || a.titulo || "Fotografía de una apuntada";
    img.loading = destacada ? "eager" : "lazy";
    img.decoding = "async";
    img.width = 800;
    img.height = 533;
    img.addEventListener("error", () => {
      img.replaceWith(elemento("p", "Fotografía temporalmente no disponible.", "notice"));
    });
    return img;
  }

  function fichaTecnica(a) {
    const dl = elemento("dl", null, "ficha");
    [
      ["Técnica", a.tecnica],
      ["Modalidad", a.modalidad],
      ["Soporte", a.soporte],
      ["Postura", a.postura],
      ["Equipamiento", a.equipamiento]
    ].filter(([, valor]) => valor).forEach(([nombre, valor]) => {
      const div = elemento("div");
      div.append(elemento("dt", nombre), elemento("dd", valor));
      dl.append(div);
    });
    return dl;
  }

  function crearTarjeta(a) {
    const article = elemento("article", null, "entry");
    if (a.id) article.id = a.id;
    const foto = crearFoto(a);
    if (foto) article.append(foto);
    if (a.creditos) article.append(elemento("div", "Crédito/fuente fotográfica: " + a.creditos, "photo-credit"));
    const body = elemento("div", null, "entry-body");

    const meta = elemento("div", null, "entry-meta");
    meta.append(elemento("span", a.id || "Registro"), elemento("span", a.gobierno ? "Gobierno " + a.gobierno : ""));
    body.append(meta, elemento("h3", a.titulo || a.categoria || a.autoridad || "Apuntada", "entry-title"));
    body.append(elemento("p", (a.autor_confirmado === false ? "Autoridad asociada: " : "") + (a.autoridad || "No identificada"), "entry-person"));
    if (a.cargo) body.append(elemento("p", a.cargo, "entry-role"));
    if (a.acompanante) body.append(elemento("p", "Acompañante: " + a.acompanante, "entry-role"));
    const lugarFecha = [a.region, a.fecha || a.anio].filter(Boolean).join(" · ");
    if (lugarFecha) body.append(elemento("p", lugarFecha, "entry-role"));
    if (a.proyecto) body.append(elemento("p", a.proyecto, "entry-context"));
    body.append(elemento("h4", "Contexto documental", "subhead"));
    body.append(elemento("p", a.descripcion || "Contexto pendiente de completar.", "entry-context"));
    if (a.nota_verificacion) body.append(elemento("p", a.nota_verificacion, "status"));

    const ficha = fichaTecnica(a);
    if (ficha.children.length) {
      body.append(elemento("h4", "Ficha apuntológica · clasificación satírica", "subhead"), ficha);
    }
    if (a.analisis || a.comentario) {
      const satira = elemento("div", null, "satira");
      satira.append(elemento("h4", "Análisis del Departamento · sátira", "subhead"));
      if (a.analisis) satira.append(elemento("p", a.analisis));
      if (a.comentario) satira.append(elemento("span", a.comentario, "remate"));
      body.append(satira);
    }
    const fuente = urlSegura(a.fuente);
    if (fuente) {
      const aFuente = elemento("a", "Consultar fuente original ↗", "source");
      aFuente.href = fuente;
      aFuente.target = "_blank";
      aFuente.rel = "noopener noreferrer";
      body.append(aFuente);
    }
    article.append(body);
    return article;
  }

  function conteo(lista, campo) {
    const mapa = new Map();
    for (const a of lista) {
      const valor = a[campo];
      if (valor) mapa.set(String(valor), (mapa.get(String(valor)) || 0) + 1);
    }
    return [...mapa.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "es"));
  }

  function barras(contenedor, pares, total) {
    contenedor.replaceChildren();
    if (!pares.length) {
      contenedor.append(elemento("p", "Aún no hay registros.", "nota"));
      return;
    }
    for (const [nombre, cantidad] of pares) {
      const div = elemento("div", null, "bar-row");
      const label = elemento("div", null, "bar-label");
      label.append(elemento("span", nombre), elemento("strong", cantidad));
      const track = elemento("div", null, "bar-track");
      track.setAttribute("aria-hidden", "true");
      const fill = elemento("div", null, "bar-fill");
      fill.style.width = (total ? cantidad / total * 100 : 0) + "%";
      track.append(fill);
      div.append(label, track);
      contenedor.append(div);
    }
  }

  function observatorio(apuntadas) {
    const total = apuntadas.length;
    $("total").textContent = total;
    $("gobiernos").textContent = conteo(apuntadas, "gobierno").length;
    $("regiones").textContent = conteo(apuntadas, "region").length;
    $("tecnicas").textContent = conteo(apuntadas, "tecnica").length;
    barras($("por-gobierno"), conteo(apuntadas, "gobierno"), total);
    barras($("por-region"), conteo(apuntadas, "region"), total);
    barras($("por-tecnica"), conteo(apuntadas, "tecnica"), total);
    const identificadas = apuntadas.filter(a => a.autor_confirmado === true);
    const pares = conteo(identificadas, "autoridad");
    const ranking = $("ranking");
    ranking.replaceChildren();
    if (!pares.length) ranking.append(elemento("li", "Sin ejecutores del gesto identificados."));
    else {
      let puesto = 0;
      let cantidadAnterior;
      pares.forEach(([nombre, cantidad], i) => {
        if (cantidad !== cantidadAnterior) puesto = i + 1;
        cantidadAnterior = cantidad;
        const li = elemento("li");
        li.append(elemento("span", puesto + ". " + nombre), elemento("strong", cantidad + (cantidad === 1 ? " apuntada" : " apuntadas")));
        ranking.append(li);
      });
    }
    const excluidas = total - identificadas.length;
    $("ranking-nota").textContent = excluidas
      ? (excluidas === 1 ? "1 registro no incluido" : excluidas + " registros no incluidos") + " por autoría del gesto no confirmada. El ranking solo cuenta registros del archivo."
      : "Solo cuenta ejecutores identificados en las fotografías del archivo.";
  }

  function mostrarDestacada(datos, apuntadas) {
    const a = apuntadas.find(x => x.id === datos.destacada && x.imagen) || apuntadas.find(x => x.imagen);
    if (!a) return;
    const box = $("destacada");
    const foto = crearFoto(a, true);
    if (foto) box.append(foto);
    const texto = elemento("div", null, "feature-text");
    texto.append(elemento("div", "Apuntada destacada · Selección editorial", "eyebrow"),
      elemento("h2", a.titulo || a.categoria || a.autoridad),
      elemento("p", a.comentario || a.descripcion || ""));
    const link = elemento("a", "Consultar ficha completa →");
    link.href = "#" + a.id;
    link.addEventListener("click", () => {
      resetear(false);
    });
    texto.append(link);
    box.append(texto);
    box.classList.remove("hidden");
  }

  const campos = ["gobierno", "region", "anio", "tecnica"];
  let registros = [];

  function mostrar() {
    const consulta = normalizar($("buscar").value).trim();
    const terminos = consulta.split(/\s+/).filter(Boolean);
    let lista = registros.filter(a => {
      const cumple = campos.every(c => !$("f-" + c).value || String(a[c]) === $("f-" + c).value);
      const texto = normalizar([
        a.id, a.autoridad, a.acompanante, a.cargo, a.gobierno, a.region, a.anio, a.proyecto,
        a.categoria, a.titulo, a.tecnica, a.soporte, a.modalidad, a.postura, a.equipamiento,
        a.descripcion, a.analisis, a.comentario
      ].filter(Boolean).join(" "));
      return cumple && terminos.every(t => texto.includes(t));
    });
    if ($("orden").value === "registro") lista.reverse();
    if ($("orden").value === "anio") lista.sort((a,b) => Number(b.anio || 0) - Number(a.anio || 0) || String(b.id).localeCompare(String(a.id)));
    $("resultado").textContent = lista.length + " de " + registros.length + " " + (registros.length === 1 ? "registro" : "registros");
    resultados.replaceChildren();
    if (!lista.length) resultados.append(elemento("div", "No hay apuntadas para esta selección. Prueba con otros filtros.", "empty"));
    else lista.forEach(a => resultados.append(crearTarjeta(a)));
  }

  function resetear(cambiarOrden = true) {
    $("buscar").value = "";
    campos.forEach(c => $("f-" + c).value = "");
    if (cambiarOrden) $("orden").value = "registro";
    mostrar();
  }

  try {
    const respuesta = await fetch("apuntadas.json", { cache: "no-store" });
    if (!respuesta.ok) throw new Error("No se pudo cargar el archivo");
    const datos = await respuesta.json();
    if (!Array.isArray(datos.apuntadas)) throw new Error("Formato incorrecto de apuntadas.json");
    registros = datos.apuntadas.filter(a => a && typeof a === "object");
    for (const campo of campos) {
      const select = $("f-" + campo);
      const valores = [...new Set(registros.map(a => a[campo]).filter(Boolean).map(String))];
      valores.sort((a,b) => campo === "anio" ? Number(b) - Number(a) : a.localeCompare(b, "es"));
      valores.forEach(valor => select.add(new Option(valor, valor)));
      select.addEventListener("change", mostrar);
    }
    $("buscar").addEventListener("input", mostrar);
    $("orden").addEventListener("change", mostrar);
    $("limpiar").addEventListener("click", () => resetear());
    $("controles").classList.remove("hidden");
    observatorio(registros);
    mostrar();
    mostrarDestacada(datos, registros);
    if (location.hash && document.getElementById(location.hash.slice(1))) {
      requestAnimationFrame(() => document.getElementById(location.hash.slice(1)).scrollIntoView());
    }
  } catch (error) {
    console.error(error);
    $("resultado").textContent = "No se pudo cargar el archivo.";
    resultados.replaceChildren(elemento("div", "El archivo está temporalmente no disponible. Intenta actualizar la página en unos momentos.", "empty"));
  }
}
