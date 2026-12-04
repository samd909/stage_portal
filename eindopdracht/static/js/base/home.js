// Interactie op de homepage: galerij uitklappen, rondleiding en ervaringen-carrousel.
function toonMeerStages() {
  document.querySelectorAll('.extra-stage').forEach(el => el.classList.remove('hidden'));
  document.getElementById('meer-laden-btn')?.classList.add('hidden');
}

const rondleiding = [
  '[Ondertiteling] Stap 1: open het stage-aanbod en bekijk instelling en periode.',
  '[Ondertiteling] Stap 2: open een stage en vul het formulier "Interesse in deze stage?" in.',
  '[Ondertiteling] Stap 3: het stagebureau koppelt je; je ziet de stage onder "Mijn stages".'
];
let videoStap = 0;
let videoTimer = null;

function toonVideoStap() {
  document.getElementById('video-ondertiteling').textContent = rondleiding[videoStap];
  document.getElementById('video-voortgang').style.width = `${((videoStap + 1) / rondleiding.length) * 100}%`;
  document.getElementById('video-status').textContent =
    `${videoTimer ? 'Speelt af' : 'Gepauzeerd'} • Stap ${videoStap + 1}/${rondleiding.length}`;
}

function wisselVideoFragment() {
  const knop = document.getElementById('video-toggle-btn');
  if (videoTimer) {
    clearInterval(videoTimer);
    videoTimer = null;
    knop.innerHTML = '&#9654; Afspelen';
  } else {
    videoTimer = setInterval(() => { videoStap = (videoStap + 1) % rondleiding.length; toonVideoStap(); }, 3500);
    knop.innerHTML = '&#10074;&#10074; Pauzeren';
  }
  toonVideoStap();
}

const reacties = [
  { citaat: '“Binnen vijf minuten had ik een passende ICT-stage gevonden en mijn interesse doorgegeven.”',
    auteur: 'Sanne de Vries — Student HBO-ICT' },
  { citaat: '“Ik zie in één oogopslag mijn instelling, begeleider en eindcijfer.”',
    auteur: 'Mark Bakker — Student Marketing' },
  { citaat: '“Stages toevoegen, cijfers invoeren en interesses toewijzen gaat nu in een paar klikken.”',
    auteur: 'L. Jansen — Stagebureau' }
];
let huidigeReactie = 0;

function renderReactie() {
  const citaat = document.getElementById('reactie-citaat');
  citaat.style.opacity = 0;
  setTimeout(() => {
    citaat.textContent = reacties[huidigeReactie].citaat;
    document.getElementById('reactie-auteur').textContent = reacties[huidigeReactie].auteur;
    citaat.style.opacity = 1;
  }, 150);
}
function volgendeReactie() { huidigeReactie = (huidigeReactie + 1) % reacties.length; renderReactie(); }
function vorigeReactie() { huidigeReactie = (huidigeReactie - 1 + reacties.length) % reacties.length; renderReactie(); }

// Knoppen koppelen via data-actie (geen JavaScript in de HTML).
// Het script staat onderaan de pagina, dus de knoppen bestaan al.
const acties = {
  'meer-laden': toonMeerStages,
  'video': wisselVideoFragment,
  'vorige-reactie': vorigeReactie,
  'volgende-reactie': volgendeReactie
};
document.querySelectorAll('[data-actie]').forEach(knop => {
  knop.addEventListener('click', acties[knop.dataset.actie]);
});
