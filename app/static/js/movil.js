// Celulares: las tablas se leen como tarjetas.
// A cada celda se le pone el nombre de su columna (data-label) para mostrarlo al lado del dato.
// Las tablas con la clase "sin-tarjetas" se dejan como están.
(function () {
  function nombres(tabla) {
    const fila = tabla.tHead && tabla.tHead.rows[tabla.tHead.rows.length - 1];
    if (!fila) return null;
    const lista = [];
    for (const th of fila.cells) {
      const texto = th.textContent.replace(/\s+/g, ' ').trim();
      for (let i = 0; i < (th.colSpan || 1); i++) lista.push(texto);
    }
    return lista;
  }
  // Todo el contenido de la celda va en un solo bloque, para que quede junto al lado derecho
  function envolver(celda) {
    const nodos = [...celda.childNodes].filter((n) => n.nodeType === 1 || n.textContent.trim());
    if (nodos.length < 2) return;
    const caja = document.createElement('span');
    caja.className = 'celda-valor';
    while (celda.firstChild) caja.appendChild(celda.firstChild);
    celda.appendChild(caja);
  }
  function etiquetar(tabla, lista) {
    for (const cuerpo of [...tabla.tBodies, tabla.tFoot].filter(Boolean)) {
      for (const fila of cuerpo.rows) {
        let col = 0;
        for (const celda of fila.cells) {
          if (!celda.hasAttribute('data-label')) {
            celda.setAttribute('data-label', lista[col] || '');
            envolver(celda);
          }
          col += celda.colSpan || 1;
        }
      }
    }
  }
  function preparar(tabla) {
    if (tabla.matches('.sin-tarjetas, .tabla-deudas') || tabla.dataset.tarjetas) return;
    const lista = nombres(tabla);
    if (!lista || lista.length < 2) return;
    tabla.dataset.tarjetas = '1';
    tabla.classList.add('tabla-tarjetas');
    etiquetar(tabla, lista);
    // Filas que se agregan después (formularios dinámicos) también quedan etiquetadas
    new MutationObserver(() => etiquetar(tabla, lista)).observe(tabla, { childList: true, subtree: true });
  }
  function iniciar() {
    document.querySelectorAll('.contenido table.table').forEach(preparar);

    // "Ver más": muestra el resto de una lista larga
    document.querySelectorAll('[data-ver-mas]').forEach((boton) => {
      boton.addEventListener('click', () => {
        const objetivo = document.querySelector(boton.dataset.verMas);
        if (objetivo) objetivo.classList.add('mostrar-todo');
        boton.remove();
      });
    });
    // Botón "Filtros" que abre/cierra el formulario en el celular
    document.querySelectorAll('.boton-filtros').forEach((boton) => {
      boton.addEventListener('click', () => {
        const caja = boton.closest('.filtros-plegables');
        const abierto = caja.classList.toggle('abiertos');
        boton.setAttribute('aria-expanded', abierto ? 'true' : 'false');
      });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();
