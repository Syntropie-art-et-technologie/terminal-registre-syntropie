async function chargerQualite() {
  const r = await fetch('/api/qualite');
  const q = await r.json();
  document.getElementById('panneau-qualite').innerHTML =
    `<p>Total : <strong>${q.total}</strong></p>` +
    `<p>Groupes de doublons : ${q.nombre_groupes_doublons} (${q.lignes_en_doublon} lignes)</p>` +
    `<p>Statuts incohérents ou absents : ${q.nombre_statuts_incoherents_ou_absents}</p>` +
    `<p>Contacts à vérifier : ${q.contacts_a_verifier}</p>` +
    `<p>Contacts — email : ${q.contacts.email} · formulaire : ${q.contacts.formulaire} · absent : ${q.contacts.absent}</p>` +
    `<p>Taux de contacts vérifiés : ${(q.taux_contacts_verifies * 100).toFixed(1)} %</p>` +
    `<p>Écrans — déjà contactés : ${q.ecrans.deja_contactes} · ne plus contacter : ${q.ecrans.ne_plus_contacter}</p>`;
}
async function rechercher(ev) {
  if (ev) ev.preventDefault();
  const p = new URLSearchParams({
    q: document.getElementById('q').value,
    type: document.getElementById('f-type').value,
    section: document.getElementById('f-section').value,
    priorite: document.getElementById('f-priorite').value,
    statut: document.getElementById('f-statut').value,
    par_page: '50'
  });
  const r = await fetch('/api/recherche?' + p);
  const d = await r.json();
  document.getElementById('resume').textContent = d.total + ' résultat(s)';
  document.getElementById('resultats').innerHTML = d.resultats.map(e =>
    `<tr><td>${e.nom}</td><td>${e.type}</td><td>${e.ville_pays}</td><td>${e.thematiques}</td><td>${e.contact}</td><td>${e.priorite}</td><td>${e.statut}</td><td>${e.section}</td></tr>`
  ).join('');
}
document.getElementById('form-recherche').addEventListener('submit', rechercher);
chargerQualite();
rechercher();
