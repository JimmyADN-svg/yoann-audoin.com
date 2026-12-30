/* yoann-audoin.com — script commun à toutes les pages */
{
const SITE = {
  showreel: "ZROdQUvRqIo",
  imdb: "https://www.imdb.com/name/nm7848372/",
  instagram: "https://www.instagram.com/yoann_audoin/",
  youtube: "https://www.youtube.com/@yoannaudoin7303",
  dm: "https://ig.me/m/yoann_audoin",
  mail: "audoin.yoann@gmail.com",
  cv: "docs/CV-Yoann-Audoin-2027.pdf",   // CV (PDF dans docs/, vide = bouton masqué)
  sedcard: "docs/Sedcard-Yoann-Audoin-2026.pdf"   // Sedcard (PDF dans docs/, vide = bouton masqué)
};
const IGI = '<svg class="igi" viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5" fill="none" stroke="currentColor" stroke-width="2.2"/><circle cx="12" cy="12" r="4.3" fill="none" stroke="currentColor" stroke-width="2.2"/><circle cx="17.4" cy="6.6" r="1.35" fill="currentColor"/></svg>';
const MENU = [
  ["ACTU", "index.html#actu"], ["COMÉDIEN", "comedien.html"], ["VIDÉOS", "videos.html"],
  ["TOURNAGES", "tournage.html"], ["MODÈLE", "modele.html"], ["CONTACT", "#contact"]
];
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const page = location.pathname.split("/").pop() || "index.html";
const onHome = page === "index.html" || page === "";

/* En-tête */
const top = $("#top");
if (top) {
  top.className = "top";
  top.innerHTML = `<div class="wrap"><a class="logo" href="index.html">YOANN AUDOIN</a>
  <button class="burger" aria-label="Menu" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span></button>
  <nav class="nav" id="nav">${MENU.map(([t, h]) => {
    const href = onHome && h.startsWith("index.html#") ? h.slice(10) : h;
    return `<a href="${href}"${h === page ? ' aria-current="page"' : ""}>${t}</a>`;
  }).join("")}</nav></div>`;
  const b = $(".burger", top);
  b.addEventListener("click", () => { const o = top.classList.toggle("open"); b.setAttribute("aria-expanded", o); });
  $$(".nav a", top).forEach(a => a.addEventListener("click", () => { top.classList.remove("open"); b.setAttribute("aria-expanded", false); }));
  /* menu mobile : se ferme au toucher / clic en dehors, ou dès qu'on fait défiler */
  const fermer = () => { if (top.classList.contains("open")) { top.classList.remove("open"); b.setAttribute("aria-expanded", false); } };
  document.addEventListener("click", e => { if (!top.contains(e.target)) fermer(); });
  document.addEventListener("touchstart", e => { if (!top.contains(e.target)) fermer(); }, { passive: true });
  let y0 = 0; b.addEventListener("click", () => { y0 = scrollY; });
  addEventListener("scroll", () => { if (Math.abs(scrollY - y0) > 10) fermer(); }, { passive: true });
  const solid = () => top.classList.toggle("solid", scrollY > 40 || !onHome);
  addEventListener("scroll", solid, {passive: true}); solid();
}

/* Contact + pied de page */
const foot = $("#contact");
if (foot) {
  foot.innerHTML = `<div class="wrap"><div class="contact"><div>
    <h2>Contact</h2>
    <a class="mail" href="mailto:${SITE.mail}">${SITE.mail}</a>
    <a class="dm" href="${SITE.dm}" target="_blank" rel="noopener" aria-label="M’écrire en privé sur Instagram">M’écrire en privé${IGI}</a></div>
    <div class="links"><a class="l-ig" href="${SITE.instagram}" target="_blank" rel="noopener">INSTAGRAM</a><a class="l-yt" href="${SITE.youtube}" target="_blank" rel="noopener">YOUTUBE</a><a class="l-im" href="${SITE.imdb}" target="_blank" rel="noopener">IMDb</a>${SITE.cv ? `<a href="${SITE.cv}" target="_blank" rel="noopener">C.V.<span class="dl" aria-hidden="true">↓</span></a>` : ""}${SITE.sedcard ? `<a href="${SITE.sedcard}" target="_blank" rel="noopener">SEDCARD<span class="dl" aria-hidden="true">↓</span></a>` : ""}</div></div>
    <div class="foot">© ${new Date().getFullYear()} Yoann Audoin · Paris<span class="ml">Éditeur : Yoann Audoin · Hébergement : GitHub Inc., 88 Colin P. Kelly Jr. St, San Francisco, CA 94107, USA</span></div></div>`;
}

/* Boutons et liens qui dépendent de SITE */
$$("[data-link]").forEach(a => {
  const k = a.dataset.link;
  if (k !== "showreel" && !SITE[k]) { a.remove(); return; }
  a.href = k === "showreel" ? `https://www.youtube.com/watch?v=${SITE.showreel}` : SITE[k];
  if (k !== "mail") { a.target = "_blank"; a.rel = "noopener"; }
});

/* Showreel en fond : boucle muette hébergée avec le site (assets/video/), format 2.39 non recadré */
const hero = $(".hero"), media = $(".hero .media");
if (media && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const v = document.createElement("video");
  const big = Math.max(screen.width, screen.height) * (devicePixelRatio || 1) > 1400 && innerWidth >= 900;
  Object.assign(v, {src: `assets/video/showreel-${big ? 1920 : 960}.mp4`, poster: "assets/img/showreel-poster.jpg", muted: true, loop: true, autoplay: true, playsInline: true, preload: "auto"});
  v.setAttribute("muted", ""); v.setAttribute("playsinline", ""); v.setAttribute("aria-hidden", "true");
  media.prepend(v);
  v.play?.().catch(() => {});
  /* un clic sur la vidéo la met en pause / la relance */
  const pp = document.createElement("span"); pp.className = "pp"; pp.setAttribute("aria-hidden", "true"); media.append(pp);
  const sync = () => { const p = v.paused; hero.classList.toggle("paused", p); pp.textContent = p ? "▶" : "❚❚"; };
  v.addEventListener("play", sync); v.addEventListener("pause", sync);
  hero.addEventListener("click", e => {
    if (e.target.closest("a,button") || (!e.target.closest(".media") && !matchMedia("(min-width: 900px)").matches)) return;
    v.paused ? v.play() : v.pause();
    pp.classList.add("show"); clearTimeout(pp.t); pp.t = setTimeout(() => pp.classList.remove("show"), 900);
  });
}

/* Sur ordinateur, les textes s'effacent après quelques secondes sans bouger, et reviennent au moindre mouvement */
if (hero) {
  const wide = matchMedia("(min-width: 900px)");
  let t;
  const wake = () => {
    hero.classList.remove("idle"); clearTimeout(t);
    t = setTimeout(() => { if (wide.matches && !$(".txt", hero)?.matches(":hover") && !hero.matches(":focus-within") && scrollY < innerHeight * .5) hero.classList.add("idle"); }, 2000);
  };
  ["pointermove", "pointerdown", "touchstart", "keydown", "scroll", "wheel"].forEach(e => addEventListener(e, wake, {passive: true}));
  wake();
}

/* « ACTEUR · ACTEUR DE MOUVEMENT · PARIS » exactement de la largeur de « YOANN AUDOIN » (du Y au N) */
/* Mesure faite sur une copie invisible, hors de la page : la page ne bouge jamais pendant le calcul
   (avant, le sous-titre passait un instant à 100 px, ce qui faisait sauter le défilement sur téléphone). */
let fitW = 0;
const fit = () => {
  const n = $(".name"), s = $(".sub");
  if (!n || !s) return;
  const ink = el => { const r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect().width; };
  const w = ink(n);
  if (!w || Math.abs(w - fitW) < 0.5) return;  /* rien à refaire si la largeur du nom n'a pas changé */
  fitW = w;
  const c = s.cloneNode(true);
  c.style.cssText = "position:absolute;left:-10000px;top:0;visibility:hidden;white-space:nowrap;font-size:100px;margin:0";
  s.parentNode.appendChild(c);
  const ls = parseFloat(getComputedStyle(c).letterSpacing) || 0;  /* espace ajouté après la dernière lettre */
  const k = (ink(c) - ls) / 100;
  c.remove();
  const fs = w / k;
  s.style.fontSize = fs.toFixed(3) + "px";
  s.style.marginRight = (-ls * fs / 100).toFixed(2) + "px";
};
const refit = () => { fitW = 0; fit(); };
window.refitHero = refit;
if ($(".name")) {
  fit();
  document.fonts?.load?.('400 1em "Bebas Neue"').then(refit).catch(() => {});
  document.fonts?.load?.('600 1em Inter').then(refit).catch(() => {});
  document.fonts?.ready.then(refit);
  addEventListener("load", refit); addEventListener("resize", fit);
  new ResizeObserver(fit).observe($(".name"));
}

/* Visionneuse (photos et vidéos) */
const lb = document.createElement("div");
lb.className = "lb"; lb.setAttribute("role", "dialog"); lb.setAttribute("aria-modal", "true");
lb.innerHTML = `<button class="x" aria-label="Fermer">✕</button><button class="p" aria-label="Précédente">‹</button><button class="n" aria-label="Suivante">›</button><div class="in"></div><div class="c"></div>`;
document.body.append(lb);
let list = [], idx = 0, lastFocus = null;
const show = () => {
  const it = list[idx], inn = $(".in", lb);
  if (it.embed) {
    inn.innerHTML = `<iframe src="${esc(it.embed)}" allow="autoplay; encrypted-media; fullscreen; picture-in-picture" allowfullscreen title="${esc(it.title)}"></iframe>`;
    $(".c", lb).innerHTML = `${esc(it.title)} · <a href="${esc(it.url)}" target="_blank" rel="noopener">OUVRIR ${it.vimeo ? "SUR VIMEO" : "SUR YOUTUBE"}</a>`;
  } else if (it.type === "video") {
    inn.innerHTML = `<video src="${esc(it.src)}" autoplay muted loop playsinline disablepictureinpicture></video>`;
    $(".c", lb).textContent = `${idx + 1} / ${list.length}`;
  } else {
    inn.innerHTML = `<img src="${esc(it.src)}" alt="${esc(it.alt || "")}">`;
    $(".c", lb).textContent = `${idx + 1} / ${list.length}`;
  }
  $(".p", lb).hidden = $(".n", lb).hidden = list.length < 2;
};
const open = (l, i) => { list = l; idx = i; lastFocus = document.activeElement; show(); lb.classList.add("on"); document.body.style.overflow = "hidden"; $(".x", lb).focus(); };
const close = () => { lb.classList.remove("on"); $(".in", lb).innerHTML = ""; document.body.style.overflow = ""; lastFocus?.focus(); };
const step = d => { idx = (idx + d + list.length) % list.length; show(); };
$(".x", lb).addEventListener("click", close);
$(".p", lb).addEventListener("click", () => step(-1));
$(".n", lb).addEventListener("click", () => step(1));
lb.addEventListener("click", e => { if (e.target === lb) close(); });
addEventListener("keydown", e => {
  if (!lb.classList.contains("on")) return;
  if (e.key === "Escape") close();
  if (e.key === "ArrowLeft") step(-1);
  if (e.key === "ArrowRight") step(1);
});
let sx = null;
lb.addEventListener("touchstart", e => { sx = e.touches[0].clientX; }, {passive: true});
lb.addEventListener("touchend", e => { if (sx === null) return; const dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50) step(dx < 0 ? 1 : -1); sx = null; });

/* Grilles de photos */
const grid = (el, items, all = items) => {
  el.innerHTML = items.map((p, i) => p.type === "video"
    ? `<button aria-label="Agrandir la vidéo"><video src="${esc(p.src)}"${p.affiche ? ` poster="${esc(p.affiche)}"` : ""} autoplay muted loop playsinline preload="metadata"></video></button>`
    : `<button aria-label="Agrandir la photo ${i + 1}"><img loading="lazy" alt="${esc(p.alt || "")}" src="${esc(p.thumb)}"${p.pos ? ` style="object-position:${esc(p.pos)}"` : ""}></button>`).join("");
  $$("img", el).forEach(img => { const on = () => img.classList.add("on"); img.complete ? on() : img.addEventListener("load", on); });
  $$("button", el).forEach((b, i) => b.addEventListener("click", () => open(all, all.indexOf(items[i]))));
};

/* Curseur avant / après */
const baHTML = p => `<div class="ba"><img src="${esc(p.apres.src)}" alt="${esc(p.apres.alt || "Après")}" loading="lazy"><img class="av" src="${esc(p.avant.src)}" alt="${esc(p.avant.alt || "Avant")}" loading="lazy">
  <span class="lab l">AVANT</span><span class="lab r">APRÈS</span><span class="bar"></span><span class="knob">⇆</span>
  <input type="range" min="0" max="100" value="50" aria-label="Comparer avant et après"></div>`;
const baWire = root => $$(".ba input", root).forEach(r => r.addEventListener("input", () => r.parentNode.style.setProperty("--pos", r.value + "%")));

const need = $$("[data-photos]").length || $$("[data-projets]").length;
if (need) fetch("data/photos.json", {cache: "no-cache"}).then(r => r.json()).then(D => {
  $$("[data-photos]").forEach(el => {
    const max = +el.dataset.max || Infinity;
    const all = D[el.dataset.photos] || [];
    grid(el, all.slice(0, max), all);
  });
  /* Pages par projets : Modèle et Tournages (titre, année, crédit, texte, vidéo, avant/après, photos) */
  $$("[data-projets]").forEach(m => {
    const cat = m.dataset.projets, list = D[cat === "tournage" ? "tournage_projets" : cat] || [];
    const ouv = cat === "tournage" && D.tournage_ouverture;
    m.innerHTML = (ouv ? `<div class="banner ouverture"><video src="${esc(ouv.src)}"${ouv.affiche ? ` poster="${esc(ouv.affiche)}"` : ""} autoplay muted loop playsinline preload="auto"></video></div>` : "") + list.map((p, k) => {
      const ba = p.items.filter(x => x.type === "avantapres"), ph = p.items.filter(x => x.type === "photo"), vi0 = p.items.filter(x => x.type === "video");
      const vi = cat === "tournage" ? vi0 : [], gr = cat === "tournage" ? ph : ph.concat(vi0);
      const sq = (p.mosaique ? " mosaic" : gr.length === 1 && cat !== "tournage" ? " one" : gr.length > 6 && cat !== "tournage" ? " sq" : "") + (p.colonnes ? " cols" : "");
      const kind = cat === "tournage" ? " wide full" : (p.mosaique || ph.length === 1 ? "" : " full");
      const credit = (p.credits || []).map(c => c.lien ? `<a class="credit" href="${esc(c.lien)}" target="_blank" rel="noopener">${esc(c.texte)}${/instagram\.com/.test(c.lien) ? IGI : ""}</a>` : `<span class="credit">${esc(c.texte)}</span>`).join('<span class="sep"> · </span>');
      return `<section class="proj"><div class="head"><h2>${esc(p.titre)}</h2><span class="meta">${esc((p.date || "").startsWith("9999") ? "" : (p.date || "").slice(0, 4))}</span></div>
      ${credit ? `<p class="by">${credit}</p>` : ""}${p.texte ? `<blockquote class="quote">${esc(p.texte)}</blockquote>` : ""}
      ${vi.map(v => `<div class="banner"><video src="${esc(v.src)}"${v.affiche ? ` poster="${esc(v.affiche)}"` : ""} autoplay muted loop playsinline preload="auto"></video></div>`).join("")}
      ${ba.length ? `<div class="bas" style="--n:${Math.min(ba.length, 3)}">${ba.map(baHTML).join("")}</div>` : ""}
      ${gr.length ? `<div class="grid${kind}${sq}${ba.length ? " apres-ba" : ""}" data-k="${k}"${p.mosaique || p.colonnes ? ` style="--cols:${p.mosaique || p.colonnes}"` : ""}></div>` : ""}</section>`;
    }).join("");
    list.forEach((p, k) => {
      const g = $(`[data-k="${k}"]`, m); if (!g) return;
      const ph = p.items.filter(x => x.type === "photo");
      grid(g, cat === "tournage" ? ph : p.items.filter(x => x.type === "photo" || x.type === "video"));
      if (ph.length > 8 && !p.mosaique && cat !== "tournage") {
        $$("button", g).forEach((b, i) => { if (i >= 8) b.hidden = true; });
        const more = document.createElement("button");
        more.className = "more"; more.style.cssText = "background:none;border:0;padding:0;cursor:pointer;font-family:inherit";
        more.textContent = `VOIR LES ${ph.length} PHOTOS`;
        more.addEventListener("click", () => { $$("button", g).forEach(b => { b.hidden = false; }); more.remove(); });
        g.after(more);
      }
    });
    baWire(m);
  });
}).catch(() => $$("[data-photos]").forEach(el => { el.outerHTML = `<p class="note">Les photos n’ont pas pu se charger.</p>`; }));

/* Vidéos (YouTube ou Vimeo, avec un point de départ facultatif « debut » en secondes) */
const vRoot = $("#videos");
const vinfo = v => {
  const id = encodeURIComponent(v.id), t = +v.debut || 0;
  return v.plateforme === "vimeo"
    ? {vimeo: true, thumb: v.vignette || "", embed: `https://player.vimeo.com/video/${id}?autoplay=1${t ? `#t=${t}s` : ""}`, url: `https://vimeo.com/${id}${t ? `#t=${t}s` : ""}`}
    : {thumb: `https://i.ytimg.com/vi/${id}/hqdefault.jpg`, embed: `https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0${t ? `&start=${t}` : ""}`, url: `https://www.youtube.com/watch?v=${id}${t ? `&t=${t}s` : ""}`};
};
if (vRoot) fetch("data/videos.json", {cache: "no-cache"}).then(r => r.json()).then(V => {
  const card = (v, big) => { const i = vinfo(v); return `<button class="vid${big ? " big" : ""}" data-id="${esc(v.id)}"><div class="th">${i.thumb ? `<img loading="lazy" alt="" src="${esc(i.thumb)}" onerror="this.remove()">` : ""}<span class="play"></span></div>
    <h3>${esc(v.titre)}</h3><p>${esc(v.annee || "")}</p></button>`; };
  const demos = V.filter(v => v.categorie === "Bandes démo"), rest = V.filter(v => v.categorie !== "Bandes démo");
  const cats = [...new Set(rest.map(v => v.categorie))];
  vRoot.innerHTML = `${demos.length ? `<div class="head"><h2>Bandes démo</h2></div><div class="vids">${demos.map(v => card(v, true)).join("")}</div>` : ""}
    <div class="head" style="margin-top:72px"><h2>Filmographie</h2></div>
    <div class="chips">${cats.map((c, i) => `<button aria-pressed="${i === 0}">${esc(c.toUpperCase())}</button>`).join("")}</div>
    <div class="vids" id="vlist">${rest.map(v => card(v)).join("")}</div>`;
  const play = b => { const v = V.find(x => x.id === b.dataset.id), i = vinfo(v); open([{...i, title: v.titre}], 0); };
  $$(".vid", vRoot).forEach(b => b.addEventListener("click", () => play(b)));
  const pick = i => {
    $$(".chips button", vRoot).forEach((x, k) => x.setAttribute("aria-pressed", k === i));
    $$("#vlist .vid", vRoot).forEach((el, j) => { el.hidden = rest[j].categorie !== cats[i]; });
  };
  $$(".chips button", vRoot).forEach((b, i) => b.addEventListener("click", () => pick(i)));
  pick(0);
});
}

/* ---------- Actu : flux Instagram (data/instagram.json, mis à jour chaque jour par GitHub) ---------- */
const igRoot = document.querySelector(".ig");
if (igRoot) fetch("data/instagram.json", {cache: "no-cache"}).then(r => r.ok ? r.json() : null).then(D => {
  if (!D || !D.posts || !D.posts.length) return;
  const nb = n => n >= 1e6 ? (Math.round(n / 1e5) / 10).toString().replace(".", ",") + " M"
    : n >= 1e5 ? Math.round(n / 1e3) + " k"
    : n >= 1e4 ? (Math.round(n / 100) / 10).toString().replace(".", ",") + " k"
    : n.toLocaleString("fr-FR").replace(/\u202f|\u00a0/g, " ");
  const play = '<svg viewBox="0 0 24 24"><path d="M7 4.5v15l12.5-7.5z"/></svg>';
  const heart = '<svg viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.6-9.3C.9 8.3 3 4.5 6.7 4.5c2.1 0 3.6 1.1 5.3 3 1.7-1.9 3.2-3 5.3-3 3.7 0 5.8 3.8 4.3 7.2C19.5 16.4 12 21 12 21z"/></svg>';
  igRoot.innerHTML = D.posts.slice(0, 6).map((p, i) => `<a href="${p.lien}" target="_blank" rel="noopener" style="background-image:url(${p.img})" aria-label="Publication Instagram ${i + 1}"><span class="st">${p.vues != null ? `<span>${play}${nb(p.vues)}</span>` : ""}${p.likes != null ? `<span class="lk">${heart}${nb(p.likes)}</span>` : ""}</span></a>`).join("");
  igRoot.hidden = false;
}).catch(() => {});
