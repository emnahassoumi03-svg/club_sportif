/* Sélecteur tolérant : si l'élément n'existe pas sur la page courante (le site a
   plusieurs pages), on renvoie un élément vide détaché du document. Le même fichier
   app.js peut ainsi servir toutes les pages sans erreur. */
const $ = (sel) => document.querySelector(sel) || document.createElement("input");

const SEANCES_PLANNING = [
  { jour: "Lundi", horaire: "18:00 - 19:15", titre: "Cardio & HIIT", coach: "Karim Mansouri", salle: "Salle A" },
  { jour: "Mardi", horaire: "17:30 - 18:45", titre: "Core & Mobilité", coach: "Inès Trabelsi", salle: "Studio B" },
  { jour: "Mercredi", horaire: "19:00 - 20:15", titre: "Conditionnement & Technique", coach: "Youssef Gharbi", salle: "Salle A" },
  { jour: "Jeudi", horaire: "18:00 - 19:00", titre: "Renforcement musculaire", coach: "Karim Mansouri", salle: "Salle Principale" },
  { jour: "Vendredi", horaire: "17:00 - 18:15", titre: "Souplesse & Récupération", coach: "Inès Trabelsi", salle: "Studio B" },
  { jour: "Samedi", horaire: "10:00 - 11:30", titre: "Circuit Club & Technique", coach: "Youssef Gharbi", salle: "Salle Principale" },
];

let toastTimer;
function afficherToast(message, estErreur = false) {
  const el = $("#toast");
  el.textContent = message;
  el.className = `toast visible ${estErreur ? "err" : "ok"}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    el.className = "toast";
  }, 3200);
}

async function requete(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.erreur || `Erreur HTTP ${res.status}`);
  }
  return data;
}

function echapper(texte) {
  return String(texte ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

/* ===== Animations (désactivées si prefers-reduced-motion) ===== */
const REDUIT = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
let observerReveal = null;

function preparerReveal(conteneur) {
  if (REDUIT || !observerReveal) return;
  [...conteneur.children].forEach((el, i) => {
    el.classList.add("reveal");
    el.style.setProperty("--d", `${Math.min(i * 70, 420)}ms`);
    observerReveal.observe(el);
  });
}

/* Chiffres qui défilent quand ils apparaissent */
const dejaVus = new WeakSet();
const observerChiffres = new IntersectionObserver((entries) => {
  entries.forEach((e) => {
    if (e.isIntersecting) {
      dejaVus.add(e.target);
      observerChiffres.unobserve(e.target);
      lancerCompteur(e.target);
    }
  });
}, { threshold: 0.5 });

function lancerCompteur(el) {
  const cible = Number(el.dataset.cible || 0);
  if (REDUIT || !cible) { el.textContent = cible; return; }
  const debut = performance.now();
  const duree = 1200;
  function pas(t) {
    const p = Math.min(1, (t - debut) / duree);
    el.textContent = Math.round(cible * (1 - Math.pow(1 - p, 3)));
    if (p < 1) requestAnimationFrame(pas);
  }
  requestAnimationFrame(pas);
}

function definirChiffre(el, valeur) {
  el.dataset.cible = valeur;
  if (dejaVus.has(el)) lancerCompteur(el);
  else if (!el.dataset.obs) { el.dataset.obs = "1"; observerChiffres.observe(el); }
}

/* Effet magnétique sur les boutons */
function initialiserMagnetique() {
  if (REDUIT) return;
  document.querySelectorAll(".hero-actions .btn, .nav-cta").forEach((el) => {
    el.classList.add("magnetic");
    el.addEventListener("pointermove", (e) => {
      if (e.pointerType !== "mouse") return;
      const r = el.getBoundingClientRect();
      const dx = (e.clientX - (r.left + r.width / 2)) * 0.25;
      const dy = (e.clientY - (r.top + r.height / 2)) * 0.35;
      el.style.setProperty("--mx", `${dx.toFixed(1)}px`);
      el.style.setProperty("--my", `${dy.toFixed(1)}px`);
    });
    el.addEventListener("pointerleave", () => {
      el.style.setProperty("--mx", "0px");
      el.style.setProperty("--my", "0px");
    });
  });
}

/* Header qui se compacte au défilement */
function initialiserHeader() {
  const topbar = document.querySelector(".topbar");
  let attente = false;
  const maj = () => { topbar.classList.toggle("is-compact", window.scrollY > 40); attente = false; };
  window.addEventListener("scroll", () => {
    if (!attente) { attente = true; requestAnimationFrame(maj); }
  }, { passive: true });
  maj();
}

function initialiserAnimations() {
  initialiserHeader();
  if (REDUIT) return;
  observerReveal = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      const el = entry.target;
      el.classList.add("is-visible");
      observerReveal.unobserve(el);
      // Après l'apparition, on retire la classe pour retrouver les effets de survol
      setTimeout(() => el.classList.remove("reveal", "is-visible"), 1000);
    });
  }, { threshold: 0.12 });
  document.querySelectorAll(".reveal").forEach((el) => observerReveal.observe(el));
  document.querySelectorAll(".coaches-grid, .hero-kpis").forEach((g) =>
    [...g.children].forEach((el, i) => el.style.setProperty("--d", `${i * 90}ms`)));
  initialiserMagnetique();
}

/* ===== Authentification ===== */
function majAuth(u) {
  $("#auth-connecte").hidden = !u;
  $("#auth-forms").hidden = !!u;
  if (u) {
    $("#auth-nom").textContent = u.nom;
    $("#auth-role").textContent = u.role;
  }
}

function basculerModeAuth(login) {
  $("#form-login").hidden = !login;
  $("#form-register").hidden = login;
  $("#btn-mode-login").classList.toggle("active", login);
  $("#btn-mode-register").classList.toggle("active", !login);
}

$("#btn-mode-login").addEventListener("click", () => basculerModeAuth(true));
$("#btn-mode-register").addEventListener("click", () => basculerModeAuth(false));

$("#form-login").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const res = await requete("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email: $("#login-email").value, mot_de_passe: $("#login-mdp").value }),
    });
    majAuth(res.utilisateur);
    $("#form-login").reset();
    afficherToast(res.message);
  } catch (err) { afficherToast(err.message, true); }
});

$("#form-register").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const res = await requete("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({ nom: $("#reg-nom").value, email: $("#reg-email").value, mot_de_passe: $("#reg-mdp").value }),
    });
    majAuth(res.utilisateur);
    $("#form-register").reset();
    afficherToast(res.message);
  } catch (err) { afficherToast(err.message, true); }
});

$("#btn-logout").addEventListener("click", async () => {
  try {
    await requete("/api/auth/logout", { method: "POST" });
    majAuth(null);
    afficherToast("Déconnexion effectuée.");
  } catch (err) { afficherToast(err.message, true); }
});

/* Planning interactif */
function afficherPlanning(jour = "Tous") {
  const conteneur = $("#planning-liste");
  const lignes = jour === "Tous"
    ? SEANCES_PLANNING
    : SEANCES_PLANNING.filter((s) => s.jour === jour);

  conteneur.innerHTML = lignes
    .map(
      (s) => `
      <article class="slot-card">
        <span class="pill">${echapper(s.jour)} · ${echapper(s.horaire)}</span>
        <h4 style="margin:0.65rem 0 0.25rem;">${echapper(s.titre)}</h4>
        <p class="muted" style="margin:0 0 0.35rem;">Coach : ${echapper(s.coach)}</p>
        <small class="muted">Espace : ${echapper(s.salle)}</small>
      </article>
    `
    )
    .join("");
  preparerReveal(conteneur);
}

document.querySelectorAll(".filter-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".filter-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    afficherPlanning(btn.dataset.jour);
  });
});

/* Espace adhérent */
$("#form-espace-adherent").addEventListener("submit", async (e) => {
  e.preventDefault();
  const q = $("#adherent-query").value.trim();
  const box = $("#adherent-resultat");
  try {
    const membres = await requete(`/api/membres?q=${encodeURIComponent(q)}`);
    if (!membres.length) {
      box.hidden = false;
      box.innerHTML = `<strong>Aucun membre trouvé</strong> pour « ${echapper(q)} ».`;
      return;
    }
    const m = membres[0];
    const inscriptions = await requete("/api/inscriptions");
    const mesActivites = inscriptions.filter((i) => Number(i.id_membre) === Number(m.id));
    box.hidden = false;
    box.innerHTML = `
      <div><strong>${echapper(m.prenom)} ${echapper(m.nom)}</strong> (ID #${m.id}) — Tél : ${echapper(m.telephone)}</div>
      <div class="muted" style="margin-top:0.4rem;">
        Activités inscrites (${mesActivites.length}) :
        ${
          mesActivites.length
            ? mesActivites.map((a) => `${echapper(a.nom_act)} (${echapper(a.date_inscription)})`).join(", ")
            : "Aucune activité pour le moment."
        }
      </div>
    `;
  } catch (err) {
    afficherToast(err.message, true);
  }
});

/* Onglets de gestion */
document.querySelectorAll(".tab[data-tab]").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab[data-tab]").forEach((t) => t.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
    tab.classList.add("active");
    $(`#panel-${tab.dataset.tab}`).classList.add("active");
    if (tab.dataset.tab === "statistiques") chargerStatistiques();
  });
});

/* Membres */
async function chargerMembres() {
  const q = encodeURIComponent($("#recherche-membre").value.trim());
  const tri = encodeURIComponent($("#tri-membre").value);
  const membres = await requete(`/api/membres?q=${q}&tri=${tri}`);

  $("#tbody-membres").innerHTML = membres.length
    ? membres
        .map(
          (m) => `
          <tr>
            <td>${m.id}</td>
            <td>${echapper(m.nom)}</td>
            <td>${echapper(m.prenom)}</td>
            <td>${m.age}</td>
            <td>${echapper(m.telephone)}</td>
            <td>
              <button class="btn btn-ghost btn-sm" onclick="preparerModification(${m.id}, '${echapper(m.nom)}', '${echapper(m.prenom)}', ${m.age}, '${echapper(m.telephone)}')">Modifier</button>
              <button class="btn btn-danger btn-sm" onclick="supprimerMembre(${m.id})">Supprimer</button>
            </td>
          </tr>
        `
        )
        .join("")
    : `<tr><td colspan="6" class="muted">Aucun membre.</td></tr>`;

  const selectIns = $("#ins-membre");
  const valeurActuelle = selectIns.value;
  selectIns.innerHTML =
    `<option value="">-- Choisir un membre --</option>` +
    membres.map((m) => `<option value="${m.id}">#${m.id} - ${echapper(m.prenom)} ${echapper(m.nom)}</option>`).join("");
  if (valeurActuelle) selectIns.value = valeurActuelle;

  if (!$("#recherche-membre").value.trim()) definirChiffre($("#hero-nb-membres"), membres.length);
}

window.preparerModification = function (id, nom, prenom, age, telephone) {
  $("#membre-id").value = id;
  $("#membre-nom").value = nom;
  $("#membre-prenom").value = prenom;
  $("#membre-age").value = age;
  $("#membre-tel").value = telephone;
  $("#btn-sauver-membre").textContent = "Mettre à jour";
  $("#btn-annuler-edition").hidden = false;
  $("#form-membre").scrollIntoView({ behavior: "smooth", block: "center" });
};

function reinitialiserFormMembre() {
  $("#membre-id").value = "";
  $("#form-membre").reset();
  $("#btn-sauver-membre").textContent = "Enregistrer";
  $("#btn-annuler-edition").hidden = true;
}

$("#btn-annuler-edition").addEventListener("click", reinitialiserFormMembre);

$("#form-membre").addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = $("#membre-id").value;
  const payload = {
    nom: $("#membre-nom").value.trim(),
    prenom: $("#membre-prenom").value.trim(),
    age: Number($("#membre-age").value),
    telephone: $("#membre-tel").value.trim(),
  };
  try {
    if (id) {
      await requete(`/api/membres/${id}`, { method: "PUT", body: JSON.stringify(payload) });
      afficherToast("Membre modifié.");
    } else {
      const res = await requete("/api/membres", { method: "POST", body: JSON.stringify(payload) });
      afficherToast(res.message || "Membre ajouté.");
    }
    reinitialiserFormMembre();
    await chargerMembres();
  } catch (err) {
    afficherToast(err.message, true);
  }
});

window.supprimerMembre = async function (id) {
  if (!confirm("Supprimer ce membre et toutes ses inscriptions ?")) return;
  try {
    await requete(`/api/membres/${id}`, { method: "DELETE" });
    afficherToast("Membre supprimé.");
    await chargerMembres();
    await chargerInscriptions();
    await chargerActivites();
  } catch (err) {
    afficherToast(err.message, true);
  }
};

$("#recherche-membre").addEventListener("input", chargerMembres);
$("#tri-membre").addEventListener("change", chargerMembres);

/* Activités + Grille de tarifs */
async function chargerActivites() {
  const activites = await requete("/api/activites");

  $("#grille-tarifs").innerHTML = activites.length
    ? activites
        .map(
          (a) => `
          <article class="price-card">
            <span class="pill">${echapper(a.code_act)}</span>
            <h3 style="margin:0.65rem 0 0.25rem;">${echapper(a.nom_act)}</h3>
            <div class="price-amount">${Number(a.tarif_mensuel).toFixed(2)} <small>/ mois</small></div>
            <p class="muted" style="margin:0;">Places disponibles : <strong>${a.places_restantes}</strong> / ${a.capacite}</p>
          </article>
        `
        )
        .join("")
    : `<p class="muted">Ajoutez une activité dans l'onglet Activités pour afficher la grille des tarifs.</p>`;
  preparerReveal($("#grille-tarifs"));

  $("#tbody-activites").innerHTML = activites.length
    ? activites
        .map(
          (a) => `
          <tr>
            <td><strong>${echapper(a.code_act)}</strong></td>
            <td>${echapper(a.nom_act)}</td>
            <td>${Number(a.tarif_mensuel).toFixed(2)}</td>
            <td>${a.capacite}</td>
            <td>${a.inscrits}</td>
            <td>${a.places_restantes}</td>
            <td>
              <button class="btn btn-danger btn-sm" onclick="supprimerActivite('${echapper(a.code_act)}')">Supprimer</button>
            </td>
          </tr>
        `
        )
        .join("")
    : `<tr><td colspan="7" class="muted">Aucune activité.</td></tr>`;

  const optionsAct = `<option value="">-- Choisir une activité --</option>` +
    activites.map((a) => `<option value="${echapper(a.code_act)}">${echapper(a.code_act)} - ${echapper(a.nom_act)}</option>`).join("");
  $("#ins-activite").innerHTML = optionsAct;
  $("#export-act-code").innerHTML = optionsAct;

  const filtreAct = $("#filtre-ins-activite");
  const valFiltre = filtreAct.value;
  filtreAct.innerHTML =
    `<option value="">Toutes les activités</option>` +
    activites.map((a) => `<option value="${echapper(a.code_act)}">${echapper(a.nom_act)}</option>`).join("");
  filtreAct.value = valFiltre;

  definirChiffre($("#hero-nb-activites"), activites.length);
}

$("#form-activite").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    code_act: $("#act-code").value.trim().toUpperCase(),
    nom_act: $("#act-nom").value.trim(),
    tarif_mensuel: Number($("#act-tarif").value),
    capacite: Number($("#act-cap").value),
  };
  try {
    await requete("/api/activites", { method: "POST", body: JSON.stringify(payload) });
    afficherToast("Activité ajoutée.");
    $("#form-activite").reset();
    await chargerActivites();
  } catch (err) {
    afficherToast(err.message, true);
  }
});

window.supprimerActivite = async function (code) {
  if (!confirm(`Supprimer l'activité ${code} et ses inscriptions ?`)) return;
  try {
    await requete(`/api/activites/${encodeURIComponent(code)}`, { method: "DELETE" });
    afficherToast("Activité supprimée.");
    await chargerActivites();
    await chargerInscriptions();
  } catch (err) {
    afficherToast(err.message, true);
  }
};

/* Inscriptions */
async function chargerInscriptions() {
  const code = encodeURIComponent($("#filtre-ins-activite").value);
  const liste = await requete(`/api/inscriptions?code=${code}`);
  $("#tbody-inscriptions").innerHTML = liste.length
    ? liste
        .map(
          (i) => `
          <tr>
            <td>#${i.id_membre} - ${echapper(i.prenom)} ${echapper(i.nom)}</td>
            <td>${echapper(i.code_act)} - ${echapper(i.nom_act)}</td>
            <td>${echapper(i.date_inscription)}</td>
            <td>
              <button class="btn btn-danger btn-sm" onclick="annulerInscription(${i.id_membre}, '${echapper(i.code_act)}')">Annuler</button>
            </td>
          </tr>
        `
        )
        .join("")
    : `<tr><td colspan="4" class="muted">Aucune inscription.</td></tr>`;
}

$("#form-inscription").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    id_membre: Number($("#ins-membre").value),
    code_act: $("#ins-activite").value,
  };
  try {
    const res = await requete("/api/inscriptions", { method: "POST", body: JSON.stringify(payload) });
    afficherToast(res.message || "Inscription enregistrée.");
    await chargerInscriptions();
    await chargerActivites();
  } catch (err) {
    afficherToast(err.message, true);
  }
});

window.annulerInscription = async function (idMembre, codeAct) {
  try {
    await requete(`/api/inscriptions/${idMembre}/${encodeURIComponent(codeAct)}`, { method: "DELETE" });
    afficherToast("Inscription annulée.");
    await chargerInscriptions();
    await chargerActivites();
  } catch (err) {
    afficherToast(err.message, true);
  }
};

$("#filtre-ins-activite").addEventListener("change", chargerInscriptions);

/* Statistiques */
async function chargerStatistiques() {
  const stats = await requete("/api/statistiques");
  const popTexte = stats.populaires.length
    ? `${stats.populaires.map((p) => echapper(p.nom_act)).join(", ")} (${stats.maximum})`
    : "Aucune";

  $("#stats-resume").innerHTML = `
    <div class="stat-card"><div class="muted">Total membres</div><div class="valeur">${stats.nombre_membres}</div></div>
    <div class="stat-card"><div class="muted">Activité la plus populaire</div><div class="valeur" style="font-size:1.2rem;">${popTexte}</div></div>
  `;

  $("#stats-barres").innerHTML = stats.par_activite.length
    ? stats.par_activite
        .map(
          (a) => `
          <div class="barre-ligne">
            <div class="barre-label">
              <span><strong>${echapper(a.code_act)}</strong> — ${echapper(a.nom_act)} (${a.inscrits}/${a.capacite})</span>
              <strong>${a.taux}%</strong>
            </div>
            <div class="barre-fond">
              <div class="barre-remplie" style="width:${Math.min(100, a.taux)}%"></div>
            </div>
          </div>
        `
        )
        .join("")
    : `<p class="muted">Aucune activité enregistrée.</p>`;
}

/* Exports inscrits */
function telechargerInscrits(fmt) {
  const code = $("#export-act-code").value;
  if (!code) {
    afficherToast("Choisissez une activité.", true);
    return;
  }
  window.location.href = `/api/export/inscrits/${fmt}?code=${encodeURIComponent(code)}`;
}

$("#btn-export-ins-csv").addEventListener("click", () => telechargerInscrits("csv"));
$("#btn-export-ins-pdf").addEventListener("click", () => telechargerInscrits("pdf"));

/* Démarrage */
(async function init() {
  initialiserAnimations();
  definirChiffre($("#hero-nb-seances"), SEANCES_PLANNING.length);
  afficherPlanning("Tous");
  try {
    const me = await requete("/api/auth/me");
    majAuth(me.utilisateur);
  } catch (err) { /* non connecté */ }
  try {
    const present = (...sels) => sels.some((x) => document.querySelector(x));
    const taches = [];
    if (present("#tbody-membres", "#hero-nb-membres", "#ins-membre")) taches.push(chargerMembres());
    if (present("#grille-tarifs", "#tbody-activites", "#hero-nb-activites")) taches.push(chargerActivites());
    if (present("#tbody-inscriptions")) taches.push(chargerInscriptions());
    await Promise.all(taches);
  } catch (err) {
    afficherToast(err.message, true);
  }
})();