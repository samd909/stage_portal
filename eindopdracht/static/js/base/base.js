// Algemene interactie voor alle pagina's.
document.addEventListener('DOMContentLoaded', () => {
  // Mobiel menu openen/sluiten
  const menuKnop = document.querySelector('[data-menu-knop]');
  const menu = document.getElementById('mobiel-menu');
  if (menuKnop && menu) {
    menuKnop.addEventListener('click', () => {
      const open = menu.classList.toggle('hidden') === false;
      menuKnop.setAttribute('aria-expanded', open);
    });
  }

  // Elementen tonen/verbergen, bijv. filters op mobiel: data-toggle="<id>"
  document.querySelectorAll('[data-toggle]').forEach(knop => {
    knop.addEventListener('click', () => document.getElementById(knop.dataset.toggle).classList.toggle('hidden'));
  });

  // Meldingen sluiten (en succesmeldingen na 6 s automatisch)
  document.querySelectorAll('[data-melding]').forEach(melding => {
    const sluit = () => { melding.classList.add('weg'); setTimeout(() => melding.remove(), 300); };
    melding.querySelector('[data-sluit]')?.addEventListener('click', sluit);
    if (melding.className.includes('emerald')) setTimeout(sluit, 6000);
  });

  // Bevestiging vragen voor verwijderen e.d.: <form data-bevestig="...">
  document.querySelectorAll('form[data-bevestig]').forEach(form => {
    form.addEventListener('submit', e => { if (!confirm(form.dataset.bevestig)) e.preventDefault(); });
  });

  // Modal vullen met de data-attributen van de knop: data-modal="<dialog-id>"
  document.querySelectorAll('[data-modal]').forEach(knop => {
    knop.addEventListener('click', () => {
      const modal = document.getElementById(knop.dataset.modal);
      modal.querySelectorAll('[data-veld]').forEach(el => { el.textContent = knop.dataset[el.dataset.veld]; });
      modal.showModal();
    });
  });
  document.querySelectorAll('dialog').forEach(modal => {
    modal.addEventListener('click', e => {
      // sluiten via de knoppen of door naast de modal te klikken
      if (e.target === modal || e.target.closest('[data-modal-sluit]')) modal.close();
    });
  });

  // Dubbel versturen voorkomen
  document.querySelectorAll('form[method="POST"]').forEach(form => {
    form.addEventListener('submit', e => {
      if (e.defaultPrevented) return;
      form.querySelectorAll('button[type="submit"], input[type="submit"]').forEach(b => {
        setTimeout(() => { b.disabled = true; b.classList.add('opacity-60'); }, 0);
      });
    });
  });

  // Tabel direct filteren: <input data-tabel-filter> filtert de eerstvolgende tabel
  document.querySelectorAll('[data-tabel-filter]').forEach(input => {
    const tabel = input.closest('div').parentElement.querySelector('table');
    input.addEventListener('input', () => {
      const zoek = input.value.toLowerCase().trim();
      tabel.querySelectorAll('tbody tr').forEach(rij => {
        rij.hidden = zoek !== '' && !rij.textContent.toLowerCase().includes(zoek);
      });
    });
  });

  // Tabellen sorteren door op de kolomkop te klikken: <table data-sorteerbaar>
  document.querySelectorAll('table[data-sorteerbaar]').forEach(tabel => {
    tabel.querySelectorAll('thead th').forEach((th, kolom) => {
      if (th.hasAttribute('data-niet-sorteren')) return;
      th.dataset.sorteer = '';
      th.tabIndex = 0;
      const sorteer = () => {
        const richting = th.dataset.sorteer === 'asc' ? 'desc' : 'asc';
        tabel.querySelectorAll('th[data-sorteer]').forEach(t => { t.dataset.sorteer = ''; });
        th.dataset.sorteer = richting;
        const tbody = tabel.tBodies[0];
        const rijen = [...tbody.rows].filter(r => r.cells.length > 1);
        rijen.sort((a, b) => {
          const x = a.cells[kolom].textContent.trim(), y = b.cells[kolom].textContent.trim();
          const nx = parseFloat(x.replace(',', '.')), ny = parseFloat(y.replace(',', '.'));
          const cmp = (!isNaN(nx) && !isNaN(ny)) ? nx - ny : x.localeCompare(y, 'nl');
          return richting === 'asc' ? cmp : -cmp;
        });
        rijen.forEach(r => tbody.appendChild(r));
      };
      th.addEventListener('click', sorteer);
      th.addEventListener('keydown', e => { if (e.key === 'Enter') sorteer(); });
    });
  });

  // Zoekfilters direct toepassen bij wijzigen van een keuzelijst
  document.querySelectorAll('form[data-auto-submit] select').forEach(select => {
    select.addEventListener('change', () => select.form.submit());
  });

  // Registratie: beheercode alleen tonen bij rol admin
  const rol = document.getElementById('role');
  const codeVeld = document.querySelector('[data-toon-bij-rol]');
  if (rol && codeVeld) {
    const update = () => codeVeld.classList.toggle('hidden', rol.value !== codeVeld.dataset.toonBijRol);
    rol.addEventListener('change', update);
    update();
  }

  // Voorbeeld tonen van een gekozen logo vóór het uploaden
  const bestand = document.getElementById('afbeelding');
  const voorbeeld = document.getElementById('logo-voorbeeld');
  if (bestand && voorbeeld) {
    bestand.addEventListener('change', () => {
      if (bestand.files[0]) voorbeeld.src = URL.createObjectURL(bestand.files[0]);
    });
  }
});
