"use strict";
document.addEventListener("DOMContentLoaded", () => {
  const $ = id => document.getElementById(id);
  const norm = t => String(t ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
  const grid = $("resultados");
  if (grid && $("controles")) {
    const entries = [...grid.querySelectorAll(".entry")];
    const controls = [...document.querySelectorAll("#controles select[data-field]")];
    const search = $("buscar"), sort = $("orden"), confirmed = $("f-confirmada");
    const empty = $("sin-resultados"), status = $("resultado");
    const filter = () => {
      const terms = norm(search.value).trim().split(/\s+/).filter(Boolean);
      const order = sort.value;
      const sorted = [...entries].sort((a,b) => {
        const delta = Number(a.dataset.registro) - Number(b.dataset.registro);
        return order === "antiguo" ? delta : order === "anio" ? (Number(b.dataset.anio)-Number(a.dataset.anio) || -delta) : -delta;
      });
      let n = 0;
      sorted.forEach(entry => {
        const matches = controls.every(s => !s.value || entry.dataset[s.dataset.field] === s.value)
          && (!confirmed.checked || entry.dataset.confirmada === "si")
          && terms.every(term => norm(entry.dataset.busqueda).includes(term));
        entry.hidden = !matches;
        if (matches) n++;
        grid.append(entry);
      });
      empty.classList.toggle("hidden",n!==0);
      grid.append(empty);
      status.textContent = n + " de " + entries.length + " registros";
    };
    function reset() {
      search.value = "";
      confirmed.checked = false;
      controls.forEach(s => s.value = "");
      sort.value = "registro";
    }
    search.addEventListener("input",filter);
    [sort,confirmed,...controls].forEach(s => s.addEventListener("change",filter));
    $("limpiar").addEventListener("click",()=>{reset();filter();search.focus()});
    document.querySelectorAll("[data-filter-field]").forEach(link => {
      link.addEventListener("click", event => {
        const select = controls.find(s => s.dataset.field===link.dataset.filterField);
        if (!select) return;
        event.preventDefault();
        reset();
        select.value = link.dataset.filterValue;
        confirmed.checked = link.dataset.confirmedOnly === "true";
        filter();
        $("archivo").scrollIntoView({behavior: "smooth"});
      });
    });
    $("controles").classList.remove("hidden");
  }

  document.querySelectorAll("button.copy").forEach(btn => {
    if (!navigator.clipboard?.writeText) return;
    btn.classList.remove("hidden");
    btn.addEventListener("click", async () => {
      const status = btn.parentElement.querySelector(".share-status");
      try {
        await navigator.clipboard.writeText(btn.dataset.shareUrl);
        status.textContent = "Enlace copiado.";
      } catch {
        status.textContent = "No se pudo copiar. Puedes copiar la dirección desde tu navegador.";
      }
    });
  });
});
