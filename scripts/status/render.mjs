// Renders the status model as one self-contained Spanish HTML page (REQ-STA-001/005/007).

const esc = (t) =>
  String(t).replace(
    /[&<>"]/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c],
  );

const ESTADOS = ['Completo', 'Parcial', 'Pendiente'];
const SIMBOLO = { Completo: '●', Parcial: '◐', Pendiente: '○' };

const badge = (estado) =>
  `<span class="b ${esc(estado.toLowerCase())}">${SIMBOLO[estado]} ${esc(estado)}</span>`;

const count = (rows, estado) => rows.filter((r) => r.estado === estado).length;

function resumen(titulo, rows) {
  const partes = ESTADOS.map((e) => `${badge(e)} ${count(rows, e)}`).join(' · ');
  return `<p><strong>${esc(titulo)} (${rows.length}):</strong> ${partes}</p>`;
}

function filaPantalla(p) {
  const informes = p.informes
    .map((f) => `<a href="../${esc(f.replace(/^docs\//, ''))}">${esc(f.split('/').pop())}</a>`)
    .join(', ');
  const demo =
    p.reqProbados === p.req.length
      ? `con pruebas (${p.reqProbados}/${p.req.length})`
      : `sin pruebas de demo (${p.reqProbados}/${p.req.length})`;
  return `<tr data-pantalla="${esc(p.key)}"><td>${esc(p.titulo)}<br><small>${esc(p.path)}</small></td><td>${badge(p.estado)}</td>
<td>${esc(demo)}</td><td>${esc(p.v)} · ${esc(p.epica)}</td><td>${informes}</td>
<td><small>${esc(p.req.join(', '))}<br>Captura: <code>pnpm evidence</code> → ${esc(p.tablero ?? '—')}.app.png</small></td></tr>`;
}

function filaOperacion(o) {
  const dato = o.implementada ? 'implementada (datos del simulador)' : 'responde «no implementado»';
  return `<tr data-operacion="${esc(o.id)}"><td><code>${esc(o.metodo)} ${esc(o.ruta)}</code><br><small>${esc(o.id)}</small></td>
<td>${badge(o.estado)}</td><td>${esc(dato)}</td><td>${esc(o.pantalla)}</td><td>${esc(o.v)}</td></tr>`;
}

function filaValidacion([id, v]) {
  const quien = v.estado === 'validada' ? ` por ${esc(v.por)} el ${esc(v.fecha)}` : '';
  return `<tr><td>${esc(id)}</td><td>${esc(v.que)}</td><td>${esc(v.estado)}${quien}</td></tr>`;
}

const CSS = `body{font:15px/1.5 system-ui,sans-serif;margin:2rem auto;max-width:72rem;padding:0 1rem;color:#242424}
table{border-collapse:collapse;width:100%;margin:.5rem 0 2rem}th,td{border:1px solid #d1d1d1;padding:.4rem .6rem;text-align:left;vertical-align:top}
th{background:#f0f0f0}.b{font-weight:600;white-space:nowrap}.completo{color:#0b6a0b}.parcial{color:#8a5a00}.pendiente{color:#a4262c}
small{color:#616161}`;

export function renderHtml(model) {
  const vals = Object.entries(model.validaciones);
  return `<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Estado funcional — Consola PM</title>
<style>${CSS}</style></head><body>
<h1>Estado funcional de la consola</h1>
<p>Generado desde el repositorio con <code>pnpm status</code>; no se edita a mano.</p>
<h2>Qué significa cada estado</h2>
<ul>
<li>${badge('Completo')}: funciona contra la API y tú has validado su V-xx.</li>
<li>${badge('Parcial')}: funciona (en modo demo, o la API ya la atiende con datos del simulador) pero falta validarla o completar operaciones.</li>
<li>${badge('Pendiente')}: la operación responde «no implementado», o la pantalla no tiene pruebas de demo.</li>
</ul>
<h2>Resumen</h2>
${resumen('Pantallas', model.pantallas)}
${resumen('Operaciones de la API', model.operaciones)}
<h2>Pantallas</h2>
<table><thead><tr><th>Pantalla</th><th>Estado</th><th>Modo demo</th><th>Validación · épica</th><th>Informe</th><th>Detalle técnico</th></tr></thead><tbody>
${model.pantallas.map(filaPantalla).join('\n')}
</tbody></table>
<h2>Operaciones de la API</h2>
<table><thead><tr><th>Operación</th><th>Estado</th><th>Situación</th><th>Pantalla</th><th>Validación</th></tr></thead><tbody>
${model.operaciones.map(filaOperacion).join('\n')}
</tbody></table>
<h2>Validaciones tuyas</h2>
<table><thead><tr><th>Id</th><th>Qué se valida</th><th>Estado</th></tr></thead><tbody>
${vals.map(filaValidacion).join('\n')}
</tbody></table>
</body></html>
`;
}
