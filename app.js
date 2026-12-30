
async function iniciarArchivo() {
  const archivo = document.getElementById("archivo");
  if (!archivo) return;

  try {
    const respuesta = await fetch("apuntadas.json", {
      cache: "no-store"
    });

    if (!respuesta.ok) throw new Error("Error de carga");

    const datos = await respuesta.json();
    const apuntadas = datos.apuntadas;

    const cifras = document.querySelectorAll(".numero");
    if (cifras[1]) cifras[1].textContent = apuntadas.length;

    archivo.innerHTML = `
      <h2>Archivo nacional de apuntadas</h2>
      <div id="filtros" style="display:flex;flex-wrap:wrap;gap:10px;margin-bottom:20px"></div>
      <div id="resultados" class="grilla"></div>
      <h2>Ranking nacional de apuntadores</h2>
      <div id="ranking" class="tarjeta"></div>
    `;

    const filtros = document.getElementById("filtros");
    const resultados = document.getElementById("resultados");
    const campos = ["gobierno", "region", "anio"];

    const nombres = {
      gobierno: "Todos los gobiernos",
      region: "Todas las regiones",
      anio: "Todos los años"
    };

    const selectores = {};

    campos.forEach(campo => {
      const selector = document.createElement("select");
      selector.style.cssText = "padding:12px;border:1px solid #ccc;border-radius:4px;background:white;max-width:100%";

      selector.add(new Option(nombres[campo], ""));

      const valores = [...new Set(
        apuntadas.map(a => a[campo]).filter(Boolean)
      )].sort();

      valores.forEach(valor => {
        selector.add(new Option(valor, valor));
      });

      selector.addEventListener("change", mostrar);
      selectores[campo] = selector;
      filtros.appendChild(selector);
    });

    function textoSeguro(valor) {
      const div = document.createElement("div");
      div.textContent = valor ?? "";
      return div.innerHTML;
    }

    function urlSegura(valor) {
      try {
        const url = new URL(valor, location.href);
        return ["https:", "http:"].includes(url.protocol)
          ? url.href : "";
      } catch {
        return "";
      }
    }

    function mostrar() {
      const lista = apuntadas.filter(a =>
        campos.every(c =>
          !selectores[c].value ||
          String(a[c]) === selectores[c].value
        )
      );

      resultados.innerHTML = "";

      if (!lista.length) {
        resultados.innerHTML = `
          <div class="tarjeta">
            <h3>Archivo en construcción</h3>
            <p>Chile tiene mucho por apuntar.</p>
            <p>No hay registros para esta selección.</p>
          </div>`;
        return;
      }

      lista.forEach(a => {
        const tarjeta = document.createElement("article");
        tarjeta.className = "tarjeta";
        tarjeta.style.overflow = "hidden";

        tarjeta.innerHTML = `
          <p class="etiqueta">${textoSeguro(a.categoria)}</p>
          <h3>${textoSeguro(a.autoridad)}</h3>
          <p>${textoSeguro(a.cargo)}</p>
          <p>${textoSeguro(a.proyecto)}</p>
          <p>${textoSeguro(a.region)} · ${textoSeguro(a.fecha)}</p>
          <small>${textoSeguro(a.creditos)}</small>
        `;

        if (a.imagen && urlSegura(a.imagen)) {
          const foto = document.createElement("img");
          foto.src = urlSegura(a.imagen);
          foto.alt = a.descripcion || a.autoridad;
          foto.loading = "lazy";
          foto.style.cssText = "width:100%;border-radius:4px";
          tarjeta.prepend(foto);
        }

        if (a.fuente && urlSegura(a.fuente)) {
          const enlace = document.createElement("a");
          enlace.href = urlSegura(a.fuente);
          enlace.textContent = "Ver fuente original";
          enlace.target = "_blank";
          enlace.rel = "noopener noreferrer";
          enlace.style.display = "block";
          enlace.style.marginTop = "12px";
          tarjeta.appendChild(enlace);
        }

        resultados.appendChild(tarjeta);
      });
    }

    mostrar();

    const conteo = new Map();

    apuntadas.forEach(a => {
      if (a.autoridad) {
        conteo.set(a.autoridad,
          (conteo.get(a.autoridad) || 0) + 1);
      }
    });

    const ranking = [...conteo.entries()]
      .sort((a, b) => b[1] - a[1]);

    document.getElementById("ranking").innerHTML =
      ranking.length
      ? ranking.map(([nombre, total], i) =>
          `<p><strong>${i + 1}. ${textoSeguro(nombre)}</strong> — ${total} apuntadas</p>`
        ).join("")
      : "<p>Ranking pendiente de las primeras apuntadas oficiales.</p>";

  } catch (error) {
    console.error(error);
    archivo.textContent = "Archivo temporalmente no disponible.";
  }
}

document.addEventListener("DOMContentLoaded", iniciarArchivo);
