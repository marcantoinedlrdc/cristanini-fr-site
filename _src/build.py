#!/usr/bin/env python3
"""Génère les pages statiques de cristanini.fr.

Usage : python3 _src/build.py   (depuis la racine du dépôt)
Les pages sont écrites à la racine (index.html, chassis-clean/index.html, ...).
Pour activer Cal.com, renseigner BOOK ci-dessous puis relancer le script.
"""
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://cristanini.fr"
MAIL = "ma@cristanini.it"
TODAY = "2026-12-14"

# Liens de réservation. None = e-mail prérempli en attendant le lien Cal.com.
BOOK = {
    "chassis-clean": None,
    "mini-sanimatic": "https://bookings.cloud.microsoft/bookwithme/user/53c2d5e2a3b8459ba1f95237d13d5c7a@cristanini.it/meetingtype/_73LxsNhHEmehi9JW1G8Uw2?bookingcode=8ec41fbe-c4bd-424b-a6a0-72f0ac557271&anonymous&ismsaljsauthenabled",
    "fire-stop": None,
}
QUESTIONS = {
    "chassis-clean": ("Projet Chassis Clean", "Bonjour,\n\nJe souhaite un échange de 10 minutes sur Chassis Clean.\n\nSite et ville :\nVéhicules concernés (camions, bus, rames...) et nombre par semaine :\nLavage sous châssis aujourd'hui (manuel, prestataire...) :\nCréneaux qui me conviennent :\n\nMerci,\n"),
    "mini-sanimatic": ("Projet Mini Sanimatic", "Bonjour,\n\nJe souhaite un échange de 10 minutes sur le Mini Sanimatic.\n\nCollectivité ou entreprise :\nNombre de bacs à laver et volumes (L) :\nLavage des bacs aujourd'hui (en régie, prestataire, aucun) :\nCréneaux qui me conviennent :\n\nMerci,\n"),
    "fire-stop": ("Projet Fire Stop", "Bonjour,\n\nJe souhaite un échange de 10 minutes sur les équipements Fire Stop.\n\nSite (marina, industrie, logistique...) et ville :\nRisque à couvrir et équipe de première intervention :\nCréneaux qui me conviennent :\n\nMerci,\n"),
}


def mailto(key):
    s, b = QUESTIONS[key]
    return f"mailto:{MAIL}?subject={quote(s)}&body={quote(b)}"


def book_link(key):
    return BOOK[key] or mailto(key)


def book_label(key):
    return "Choisir un créneau" if BOOK[key] else "Proposer un créneau par e-mail"


NAV = [("/chassis-clean/", "Chassis Clean"), ("/mini-sanimatic/", "Mini Sanimatic"), ("/fire-stop/", "Fire Stop")]


def page(path, title, desc, body, active=None):
    nav = "".join(
        f'<a href="{h}"{" aria-current=page" if h == active else ""}>{t}</a>' for h, t in NAV
    )
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/assets/img/chassis-clean-routier-hero-v3-960.webp">
<meta name="theme-color" content="#ed1c24">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=1">
</head>
<body>
<a class="skip" href="#main">Aller au contenu</a>
<header class="top"><div class="wrap">
<a class="logo" href="/" aria-label="Cristanini France, accueil"><b>CRISTANINI</b><span>France</span></a>
<button class="menu" aria-expanded="false" aria-controls="nav">Menu</button>
<nav class="nav" id="nav" aria-label="Principale">{nav}<a class="btn" href="/rendez-vous/">Prendre rendez-vous</a></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot band"><div class="wrap">
<div><a class="logo" href="/"><b>CRISTANINI</b></a><p style="margin-top:16px">Fabricant italien de systèmes de lavage, de désinfection et de lutte contre l'incendie. Via Porton 5, 37010 Rivoli Veronese, Italie.</p></div>
<div><b>Machines</b><a href="/chassis-clean/">Chassis Clean</a><a href="/mini-sanimatic/">Mini Sanimatic</a><a href="/fire-stop/">Fire Stop</a></div>
<div><b>Contact France</b><a href="/rendez-vous/">Prendre rendez-vous</a><a href="mailto:{MAIL}">{MAIL}</a></div>
<div><b>Informations</b><a href="/mentions-legales/">Mentions légales</a><a href="/confidentialite/">Confidentialité</a><a href="https://www.cristanini.com/" rel="noopener">Site international</a></div>
<div class="end"><span>© 2026 Cristanini S.p.A.</span><span>Ce site ne dépose aucun cookie.</span></div>
</div></footer>
<script src="/assets/site.js?v=1" defer></script>
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "01908de9718f4527952c4f5cf766cc30"}}'></script>
</body>
</html>
"""


def video(yt, poster, label, note=""):
    return f"""<div class="vid">{poster}<button type="button" data-yt="{yt}" aria-label="{label}"><span>Lire la vidéo</span></button></div>
<p class="vnote">La vidéo se charge depuis YouTube uniquement si vous cliquez.{(' ' + note) if note else ''}</p>"""


def cta(key, title, text):
    return f"""<section class="band on-red cta"><div class="wrap">
<div><h2>{title}</h2><p>{text}</p></div>
<div class="acts"><a class="btn w" href="{book_link(key)}">{book_label(key)}</a><a class="btn ow" href="/rendez-vous/">Autres options</a></div>
</div></section>"""


def img(name, alt, eager=False, cls=""):
    return (f'<img src="/assets/img/{name}-960.webp" srcset="/assets/img/{name}-960.webp 960w, /assets/img/{name}.webp 1600w" '
            f'sizes="(max-width:860px) 100vw, 55vw" alt="{alt}"{" loading=lazy" if not eager else " fetchpriority=high"}{cls}>')


SAN_IMG = '<img src="/assets/img/mini-sanimatic-studio.webp" alt="Mini Sanimatic : camion compact, lève-conteneurs à l’arrière soulevant deux bacs roulants" width="800" height="600"{}>'

# ---------------------------------------------------------------- accueil
HOME = f"""
<section class="hero">
<div class="txt">
<div class="kick">Cristanini, fabricant italien depuis Rivoli Veronese</div>
<h1>Laver, désinfecter, éteindre. Sans mobiliser vos équipes.</h1>
<p class="lead">Trois machines conçues pour les tâches que personne ne veut faire à la main : le dessous des poids lourds, les bacs à déchets et la première intervention sur un départ de feu.</p>
<div class="acts"><a class="btn w" href="/rendez-vous/">Prendre rendez-vous, 10 minutes</a><a class="btn ow" href="#machines">Voir les machines</a></div>
</div>
<figure class="pic" style="margin:0">{img('chassis-clean-routier-hero-v3','Rampe Chassis Clean lavant le dessous d’un poids lourd', True)}<figcaption>Chassis Clean, illustration</figcaption></figure>
</section>

<section class="band" id="machines"><div class="wrap">
<div class="head"><h2>Trois machines, un même interlocuteur en France.</h2><p>Chaque machine est fabriquée par Cristanini en Italie. Je vous accompagne de l'étude de votre site jusqu'à la mise en service.</p></div>
<div class="prods">
<a class="prod" href="/chassis-clean/"><div class="im">{img('chassis-clean-routier-hero-v3','Lavage automatique sous châssis')}</div><div class="bd"><div class="tag">Ateliers poids lourds, bus, ferroviaire</div><h3>Chassis Clean</h3><p>Le véhicule roule lentement au-dessus de la rampe. Le dessous est lavé en 3 à 4 minutes pour un véhicule de 12 m, sans opérateur dessous.</p><span class="go">Découvrir Chassis Clean →</span></div></a>
<a class="prod" href="/mini-sanimatic/"><div class="im" style="background:#fff">{SAN_IMG.format(' loading=lazy style="object-fit:contain"')}</div><div class="bd"><div class="tag">Collectivités et prestataires de collecte</div><h3>Mini Sanimatic</h3><p>Un camion compact qui lave et désinfecte les bacs roulants sur place, tournée après tournée, grâce à une cuve légère en polyéthylène.</p><span class="go">Découvrir le Mini Sanimatic →</span></div></a>
<a class="prod" href="/fire-stop/"><div class="im"><img src="/assets/img/firestop-action-960.webp" alt="Intervention au brouillard d'eau avec une unité Fire Stop" loading="lazy"></div><div class="bd"><div class="tag">Marinas, industrie, logistique</div><h3>Fire Stop</h3><p>Des unités mobiles au brouillard d'eau haute pression pour attaquer un départ de feu en quelques secondes, avec peu d'eau.</p><span class="go">Découvrir Fire Stop →</span></div></a>
</div></div></section>

<section class="band dark"><div class="wrap">
<div class="head"><h2>Comment se passe un projet</h2><p>Pas de démarche commerciale interminable : on vérifie vite si la machine a du sens chez vous.</p></div>
<ol class="steps" style="--n:3">
<li><h3>10 minutes en visio</h3><p>Vous me décrivez votre site, vos véhicules ou vos bacs. Je vous dis franchement si une machine Cristanini est adaptée.</p></li>
<li><h3>Étude de votre site</h3><p>Plans, photos, contraintes d'eau et d'énergie : l'usine valide la configuration adaptée.</p></li>
<li><h3>Offre et démonstration</h3><p>Une offre chiffrée par l'usine, et si besoin une démonstration ou une visite à Rivoli Veronese.</p></li>
</ol></div></section>

<section class="band"><div class="wrap split">
<div><h2>Un fabricant, pas un revendeur.</h2>
<p class="lead2">Cristanini conçoit et fabrique ses machines à Rivoli Veronese, près de Vérone. Ses unités de lavage haute pression et de décontamination équipent des services publics, des industriels et des forces armées dans de nombreux pays.</p>
<ul class="chk"><li>Conception et fabrication en Italie</li><li>Système qualité conforme ISO 9001:2015 et AQAP-2110</li><li>Un contact commercial dédié pour la France</li></ul>
<a class="btn o" href="/rendez-vous/">Parler de votre projet</a></div>
<figure>{img('chassis-clean-ferroviaire-fosse','Chassis Clean installé dans une fosse ferroviaire')}<figcaption class="cap">Chassis Clean en fosse ferroviaire, illustration</figcaption></figure>
</div></section>
"""

# ---------------------------------------------------------------- chassis clean
CC = f"""
<section class="hero">
<div class="txt">
<div class="kick">Chassis Clean · lavage automatique sous châssis</div>
<h1>Le dessous du camion propre avant l'atelier. En 3 à 4 minutes.</h1>
<p class="lead">Le véhicule roule lentement au-dessus d'une rampe fixe. L'eau chaude haute pression nettoie tout le sous-châssis pendant le passage. Plus personne ne travaille sous le camion à la lance.</p>
<div class="acts"><a class="btn w" href="{book_link('chassis-clean')}">{book_label('chassis-clean')}</a><a class="btn ow" href="#video">Voir la vidéo</a></div>
<div class="facts"><div><b>3–4 min</b><span>pour un véhicule de 12 m</span></div><div><b>12 · 18 · 24 m</b><span>configurations</span></div><div><b>90 °C</b><span>eau jusqu'à</span></div></div>
</div>
<figure class="pic" style="margin:0">{img('chassis-clean-routier-hero-v3','Rampe Chassis Clean lavant le dessous d’un poids lourd', True)}<figcaption>Illustration</figcaption></figure>
</section>

<section class="band steel"><div class="wrap">
<div class="head"><h2>Aujourd'hui, un opérateur passe sous le véhicule.</h2><p>Le lavage du sous-châssis est indispensable avant une inspection ou une intervention, mais il n'apporte rien à la maintenance elle-même.</p></div>
<div class="cmp">
<div><figure>{img('nettoyage-manuel-poids-lourd','Opérateur lavant à la lance sous un poids lourd')}</figure><div class="bd"><span class="lab">Aujourd'hui</span><h3>Lavage manuel à la lance</h3><ul><li>Un opérateur mobilisé sous le véhicule</li><li>Boue, graisse et projections sur la personne</li><li>Un résultat qui dépend de qui tient la lance</li></ul></div></div>
<div class="yes"><figure>{img('chassis-clean-routier-hero-v3','Lavage automatique Chassis Clean')}</figure><div class="bd"><span class="lab">Avec Chassis Clean</span><h3>Passage lent au-dessus de la rampe</h3><ul><li>Le chauffeur avance, la rampe lave</li><li>Même résultat à chaque passage</li><li>L'équipe atelier reste sur la mécanique</li></ul></div></div>
</div></div></section>

<section class="band" id="video"><div class="wrap split">
<div><h2>Le véhicule passe. Le sous-châssis est prêt.</h2>
<ol class="steps v" style="--n:1;margin-top:40px;gap:34px">
<li><h3>Le véhicule s'aligne</h3><p>Il se place dans l'axe de la zone de lavage.</p></li>
<li><h3>Il avance lentement</h3><p>Au-dessus du système fixe, posé au sol ou intégré dans une fosse.</p></li>
<li><h3>Le dessous est lavé</h3><p>Eau chaude haute pression sur tout le sous-châssis, sans intervention manuelle.</p></li>
</ol></div>
<div>{video('l4FZhoFc4yQ', '<img src="/assets/img/chassis-clean-ferroviaire-fosse-960.webp" alt="" loading="lazy">', 'Vidéo de démonstration Chassis Clean')}</div>
</div></section>

<section class="band dark"><div class="wrap">
<div class="head"><h2>Les données essentielles</h2></div>
<div class="figs"><div><b>3–4 min</b><span>de lavage pour un véhicule de 12 m</span></div><div><b>12/18/24 m</b><span>longueurs de configuration</span></div><div><b>90 °C</b><span>température d'eau, jusqu'à</span></div><div><b>180–200 bar</b><span>pression de travail selon le modèle</span></div></div>
<p class="src">Sources : documentation technique Cristanini FD 472 et liste UP 770. Performances selon la configuration et les conditions d'exploitation.</p>
</div></section>

<section class="band"><div class="wrap">
<div class="head"><h2>Pour qui ?</h2><p>Tous les sites qui entretiennent régulièrement des véhicules exposés à la boue, aux graisses, au sel ou aux déchets.</p></div>
<div class="who">
<div><h3>Stations de lavage poids lourds</h3><p>Un service sous châssis rapide à proposer sur votre piste.</p></div>
<div><h3>Ateliers et concessions PL</h3><p>Des véhicules propres avant diagnostic, inspection ou réparation.</p></div>
<div><h3>Flottes avec maintenance interne</h3><p>Transport, distribution, BTP : un lavage standard pour tous les véhicules.</p></div>
<div><h3>Bennes à ordures</h3><p>Des châssis très exposés aux déchets et contaminants, lavés avant l'atelier.</p></div>
<div><h3>Bus et autocars</h3><p>Des dépôts où les véhicules tournent beaucoup et doivent repartir vite.</p></div>
<div><h3>Carrières, mines, agriculture</h3><p>Boue et dépôts abrasifs, et des exigences de biosécurité.</p></div>
</div></div></section>

<section class="band steel" id="ferroviaire"><div class="wrap split rev">
<div><h2>Aussi pour le matériel ferroviaire.</h2>
<p class="lead2">En configuration fixe, le système reste dans la fosse et la rame avance lentement au-dessus. Le dessous de caisse est propre avant l'inspection, sans opérateur dans la fosse à la lance.</p>
<ul class="chk"><li>Système intégré dans la fosse existante</li><li>Groupe technique déporté hors de la zone de lavage</li><li>Configuration étudiée selon l'atelier et le matériel roulant</li></ul>
<a class="btn o" href="{book_link('chassis-clean')}">Parler de votre atelier</a></div>
<figure>{img('chassis-clean-ferroviaire-fosse','Chassis Clean dans une fosse ferroviaire')}<figcaption class="cap">Illustration</figcaption></figure>
</div></section>

<section class="band"><div class="wrap faq">
<div class="head"><h2>Questions fréquentes</h2></div>
<details><summary>Faut-il une fosse ?</summary><p>Non. Le système peut être posé au sol sur la piste de lavage ou intégré dans une fosse existante. Le choix dépend de votre atelier et de vos véhicules.</p></details>
<details><summary>Quelle place faut-il prévoir ?</summary><p>La longueur de la zone de lavage dépend de la configuration choisie (12, 18 ou 24 m). Le groupe technique peut être installé à distance, dans un local voisin.</p></details>
<details><summary>Peut-on ajouter un détergent ou une protection hors gel ?</summary><p>Oui, un kit détergent et un kit antigel automatique existent en option.</p></details>
<details><summary>Combien ça coûte ?</summary><p>Le prix dépend de la configuration. Après 10 minutes d'échange, je vous indique un ordre de grandeur, puis l'usine établit une offre précise.</p></details>
</div></section>
{cta('chassis-clean', 'Votre piste ou votre atelier peut-il accueillir Chassis Clean ?', 'En 10 minutes, on regarde vos véhicules, votre espace et votre lavage actuel. Vous saurez tout de suite si le projet tient la route.')}
"""

# ---------------------------------------------------------------- mini sanimatic
SAN = f"""
<section class="hero">
<div class="txt">
<div class="kick">Mini Sanimatic · lavage et désinfection des bacs</div>
<h1>Des bacs propres, lavés sur place par un camion compact.</h1>
<p class="lead">Le bac est soulevé et retourné au-dessus de têtes de lavage rotatives. Il est lavé et désinfecté en quelques instants, puis reposé. Les eaux sales restent dans la cuve du camion.</p>
<div class="acts"><a class="btn w" href="{book_link('mini-sanimatic')}">{book_label('mini-sanimatic')}</a><a class="btn ow" href="#video">Voir la vidéo</a></div>
<div class="facts"><div><b>≈ 150 kg</b><span>cuve PEHD, contre ≈ 1 370 kg en inox</span></div><div><b>3 modèles</b><span>50–80, 130 et 250</span></div><div><b>2 versions</b><span>eau surchauffée ou eau froide</span></div></div>
</div>
<figure class="pic" style="margin:0;background:#fff;display:grid;place-items:center">{SAN_IMG.format(' fetchpriority=high style="width:100%;height:auto;max-height:100%;object-fit:contain"')}</figure>
</section>

<section class="band"><div class="wrap split">
<div><h2>Une cuve brevetée qui change la taille du camion.</h2>
<p class="lead2">Un laveur de bacs classique embarque une cuve inox d'environ 5 500 L et 1 370 kg. Le Mini Sanimatic utilise une cuve en polyéthylène haute densité de 1 100 à 1 300 L, d'environ 150 kg, séparée entre eau propre et eau sale.</p>
<ul class="chk"><li>1,2 tonne de moins à transporter</li><li>Un châssis plus petit, plus maniable en centre-ville</li><li>Moins de carburant consommé sur la tournée</li><li>Un polyéthylène plus résistant aux acides que l'inox AISI 304</li></ul>
<p class="src">Source : document technique Cristanini UP 621.</p></div>
<div class="figs" style="border:0">
<div style="border-top:4px solid var(--ink)"><b style="color:var(--ink)">1 370 kg</b><span>cuve inox d'un laveur classique (5 500 L)</span><div style="height:14px;background:var(--ink);margin-top:14px;width:100%"></div></div>
<div style="border-top:4px solid var(--red)"><b>150 kg</b><span>cuve PEHD du Mini Sanimatic (1 300 L)</span><div style="height:14px;background:var(--red);margin-top:14px;width:11%"></div></div>
</div>
</div></section>

<section class="band dark" id="video"><div class="wrap split">
<div><h2>Le bac monte, se lave, redescend.</h2>
<ol class="steps v" style="--n:1;margin-top:40px;gap:34px;color:#fff">
<li><h3>Le lève-conteneurs saisit le bac</h3><p>Bacs roulants à deux roues ou conteneurs à quatre roues, au bord du trottoir ou sur le point de regroupement.</p></li>
<li><h3>Les têtes rotatives lavent l'intérieur</h3><p>Eau haute pression, chaude ou froide selon la version, avec désinfectant si besoin.</p></li>
<li><h3>Le bac revient propre</h3><p>Les eaux de lavage sont récupérées dans la cuve, rien ne reste sur la chaussée.</p></li>
</ol></div>
<div>{video('AR1GfWRVmGs', '<img src="/assets/img/mini-sanimatic-lavage.webp" alt="" loading="lazy">', 'Vidéo du Mini Sanimatic en fonctionnement')}</div>
</div></section>

<section class="band"><div class="wrap">
<div class="head"><h2>Trois modèles selon vos tournées</h2><p>Nombre de conteneurs lavés par cycle, selon la documentation Cristanini UP 770.</p></div>
<div class="figs"><div><b>50–60</b><span>Mini Sanimatic 50–80</span></div><div><b>80–90</b><span>Mini Sanimatic 130</span></div><div><b>160–170</b><span>Mini Sanimatic 250</span></div></div>
<p class="src">Chaque modèle existe en version eau surchauffée et en version eau froide. La compatibilité avec vos bacs et vos véhicules se vérifie lors de l'étude.</p>
</div></section>

<section class="band steel"><div class="wrap split">
<div><h2>Pour qui ?</h2>
<div class="who" style="grid-template-columns:1fr;margin-top:28px">
<div><h3>Communes et intercommunalités</h3><p>Proposer le lavage des bacs aux habitants ou laver le parc en régie.</p></div>
<div><h3>Syndicats de collecte et de traitement</h3><p>Un service d'hygiène sur tout le territoire, sans investir dans un gros porteur.</p></div>
<div><h3>Prestataires de lavage de bacs</h3><p>Un camion plus léger pour des tournées plus longues et moins de carburant.</p></div>
<div><h3>Bailleurs, campings, sites touristiques</h3><p>Des points de regroupement propres, sans odeurs, en pleine saison.</p></div>
</div></div>
<figure><img src="/assets/img/mini-sanimatic-conteneur-metal.webp" alt="Mini Sanimatic prenant un conteneur métallique à quatre roues" width="659" height="1024" loading="lazy" style="max-height:760px;width:auto;margin-inline:auto"><figcaption class="cap">Conteneur métallique à quatre roues, photo Cristanini</figcaption></figure>
</div></section>


<section class="band"><div class="wrap faq">
<div class="head"><h2>Questions fréquentes</h2></div>
<details><summary>Le camion est-il fourni ?</summary><p>Le Mini Sanimatic est un équipement monté sur châssis. Nous précisons ensemble si l'offre inclut le véhicule ou s'il est installé sur un châssis que vous fournissez.</p></details>
<details><summary>Quels bacs peut-on laver ?</summary><p>Les bacs roulants à deux roues et les conteneurs à quatre roues, plastiques ou métalliques. La compatibilité exacte avec vos formats et vos systèmes de préhension se vérifie lors du premier échange.</p></details>
<details><summary>Que deviennent les eaux de lavage ?</summary><p>Elles sont récupérées dans le compartiment eau sale de la cuve, puis vidées dans un point de rejet autorisé.</p></details>
<details><summary>Peut-on le voir fonctionner ?</summary><p>Oui : vidéo ci-dessus, puis démonstration ou visite d'usine à Rivoli Veronese selon votre projet.</p></details>
</div></section>
{cta('mini-sanimatic', 'Vous lavez vos bacs, ou vous aimeriez le faire ?', 'En 10 minutes en visio, on regarde votre parc de bacs, vos tournées et votre organisation actuelle.')}
"""

# ---------------------------------------------------------------- fire stop
FS = f"""
<section class="hero">
<div class="txt">
<div class="kick">Fire Stop · brouillard d'eau haute pression</div>
<h1>Attaquer le feu dès le départ. Avec peu d'eau.</h1>
<p class="lead">Des unités mobiles de première intervention qui pulvérisent l'eau en microgouttelettes. Le foyer est refroidi rapidement, avec beaucoup moins d'eau qu'une lance classique et aucune poudre à nettoyer.</p>
<div class="acts"><a class="btn w" href="{book_link('fire-stop')}">{book_label('fire-stop')}</a><a class="btn ow" href="#marinas">Marinas</a><a class="btn ow" href="#industrie">Industrie</a></div>
<div class="facts"><div><b>Batterie</b><span>BMFS, sans moteur</span></div><div><b>40 m</b><span>de flexible, Fire Stop 200/30</span></div><div><b>12 L/min</b><span>débit maximal 200/30</span></div></div>
</div>
<figure class="pic" style="margin:0"><img src="/assets/img/firestop-action-960.webp" alt="Pompier attaquant un feu de végétation au brouillard d'eau, unité Cristanini sur véhicule tout-terrain" fetchpriority="high"></figure>
</section>

<section class="band" id="marinas"><div class="wrap split">
<div><div class="tag" style="color:var(--red);font-weight:700;margin-bottom:10px">Marinas et ports de plaisance</div>
<h2>BMFS : la première réponse au bout du ponton.</h2>
<p class="lead2">Dans une marina, les bateaux sont serrés. Le Battery Mini Fire Stop se range sur le ponton, démarre sur batterie, et une seule personne le met en œuvre avant que le feu ne gagne les bateaux voisins.</p>
<div class="figs" style="margin:28px 0"><div><b>90 bar</b><span>pression</span></div><div><b>10 m</b><span>flexible</span></div><div><b>≈ 32 kg</b><span>en eau</span></div></div>
<p class="src">Autonomie annoncée : environ 2 minutes sur le réservoir embarqué de 7 L, jusqu'à 10 minutes sur batterie avec une arrivée d'eau. Source : brochure BMFS.</p>
<div class="acts" style="margin-top:22px"><a class="btn" href="{book_link('fire-stop')}">Parler de votre marina</a><a class="btn o" href="/assets/brochure-bmfs-fr.pdf">Brochure BMFS (PDF)</a></div></div>
<figure><img src="/assets/bmfs-marina-illustration-v2.webp" alt="Intervention avec un BMFS sur un ponton de marina" loading="lazy"><figcaption class="cap">Mise en situation illustrative</figcaption></figure>
</div></section>

<section class="band steel" id="industrie"><div class="wrap split rev">
<div><div class="tag" style="color:var(--red);font-weight:700;margin-bottom:10px">Industrie, logistique, déchets, énergie</div>
<h2>Fire Stop 200/30 : plus d'allonge pour les équipes de site.</h2>
<p class="lead2">Une unité sur châssis roulant, à moteur essence, avec 40 m de flexible haute pression. L'équipe garde l'unité en retrait et atteint le foyer, dans un entrepôt, un atelier, un quai ou une zone de stockage.</p>
<div class="figs" style="margin:28px 0"><div><b>180 bar</b><span>pression de travail</span></div><div><b>12 L/min</b><span>débit maximal</span></div><div><b>40 m</b><span>flexible HP</span></div></div>
<p class="src">980 × 710 × 1 090 mm, 200 kg sans accessoires. Source : brochure Fire Stop 200/30.</p>
<div class="acts" style="margin-top:22px"><a class="btn" href="{book_link('fire-stop')}">Parler de votre site</a><a class="btn o" href="/assets/brochure-firestop-200-30-fr.pdf">Brochure 200/30 (PDF)</a></div></div>
<figure><img src="/assets/firestop-marina-brochure.webp" alt="Fire Stop 200/30 en intervention" loading="lazy"><figcaption class="cap">Visuel de la brochure</figcaption></figure>
</div></section>

<section class="band dark"><div class="wrap">
<div class="head"><h2>Pourquoi le brouillard d'eau ?</h2><p>La même quantité d'eau, divisée en microgouttelettes, offre une surface de contact bien plus grande avec la chaleur.</p></div>
<ol class="steps" style="--n:3;color:#fff">
<li><h3>Il refroidit</h3><p>Les gouttelettes absorbent la chaleur du foyer et se transforment en vapeur.</p></li>
<li><h3>Il étouffe localement</h3><p>La vapeur occupe plus de volume et déplace l'oxygène autour de la flamme.</p></li>
<li><h3>Il épargne le reste</h3><p>Peu d'eau déversée, aucun résidu de poudre sur les équipements.</p></li>
</ol>
<div style="margin-top:48px">{video('jRVxjO5nB3s', '<img src="/assets/img/firestop-action-960.webp" alt="" loading="lazy">', 'Vidéo de démonstration Fire Stop', 'Démonstration officielle Cristanini.')}</div>
</div></section>

<section class="band"><div class="wrap">
<div class="head"><h2>Pour qui ?</h2></div>
<div class="who">
<div><h3>Marinas et ports</h3><p>Pontons, zone carburant, aire de carénage.</p></div>
<div><h3>Chantiers navals et ferries</h3><p>Ateliers, cales et accès difficiles.</p></div>
<div><h3>Logistique et entrepôts</h3><p>Équipes de première intervention sur de grandes surfaces.</p></div>
<div><h3>Déchets et recyclage</h3><p>Départs de feu fréquents dans les stocks et les fosses.</p></div>
<div><h3>Énergie et sites Seveso</h3><p>Services incendie privés et équipes de sécurité.</p></div>
<div><h3>Sécurité mobile</h3><p>Équipes d'intervention sur véhicule léger.</p></div>
</div></div></section>
{cta('fire-stop', 'Préparons votre première intervention.', 'En 10 minutes, on regarde les zones à couvrir, vos accès et votre équipe. Vous saurez quelle unité convient et combien en prévoir.')}
"""

# ---------------------------------------------------------------- rendez-vous
def book_card(key, name, items, note):
    return f"""<div><h2>{name}</h2><ul>{''.join(f'<li>{i}</li>' for i in items)}</ul>
<a class="btn" href="{book_link(key)}">{book_label(key)}</a><small>{note}</small></div>"""


RDV = f"""
<section class="band on-red"><div class="wrap">
<h1>10 minutes pour savoir si la machine a du sens chez vous.</h1>
<p class="lead2" style="max-width:40em">Un échange en visio, sans engagement. Vous décrivez votre site, je vous dis franchement si une machine Cristanini est adaptée, et ce que serait l'étape suivante.</p>
</div></section>
<section class="band"><div class="wrap">
<div class="book">
{book_card('chassis-clean', 'Chassis Clean', ['Votre site et vos véhicules', 'Votre lavage sous châssis aujourd’hui', 'La place disponible'], 'Je vous réponds sous 24 h ouvrées avec un créneau.' if not BOOK['chassis-clean'] else 'Visio de 10 minutes.')}
{book_card('mini-sanimatic', 'Mini Sanimatic', ['Votre parc de bacs', 'Vos tournées', 'Votre organisation actuelle'], 'Visio Teams de 10 minutes, créneau au choix.' if BOOK['mini-sanimatic'] else 'Je vous réponds sous 24 h ouvrées avec un créneau.')}
{book_card('fire-stop', 'Fire Stop', ['Les zones à couvrir', 'Vos accès', 'Votre équipe de première intervention'], 'Je vous réponds sous 24 h ouvrées avec un créneau.' if not BOOK['fire-stop'] else 'Visio de 10 minutes.')}
</div>
<p class="src" style="margin-top:28px">Vous préférez écrire ? <a href="mailto:{MAIL}">{MAIL}</a>. Les informations que vous transmettez servent uniquement à préparer l'échange (voir <a href="/confidentialite/">confidentialité</a>).</p>
</div></section>
"""

# ---------------------------------------------------------------- légal
LEGAL = f"""
<section class="band"><div class="wrap prose">
<h1>Mentions légales</h1>
<h2>Éditeur du site</h2>
<p>Cristanini S.p.A.<br>Via Porton 5, 37010 Rivoli Veronese (VR), Italie<br>Numéro de TVA : IT 01281250231<br>Téléphone : +39 045 6269400</p>
<p>Contact commercial pour la France : <a href="mailto:{MAIL}">{MAIL}</a></p>
<h2>Hébergement</h2>
<p>GitHub, Inc. (GitHub Pages), 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</p>
<h2>Propriété intellectuelle</h2>
<p>Les textes, visuels et vidéos de ce site sont la propriété de Cristanini S.p.A. ou utilisés avec son autorisation. Certains visuels sont des mises en situation illustratives et sont signalés comme tels.</p>
<h2>Informations techniques</h2>
<p>Les données techniques citées proviennent de la documentation Cristanini et sont données à titre indicatif. Elles peuvent évoluer sans préavis. Seule l'offre établie par l'usine engage Cristanini.</p>
</div></section>
"""

PRIV = f"""
<section class="band"><div class="wrap prose">
<h1>Confidentialité</h1>
<p>Mise à jour : 14 décembre 2026.</p>
<h2>Ce site</h2>
<p>Ce site ne dépose aucun cookie et n'utilise aucun outil de suivi publicitaire. Il ne comporte pas de formulaire. La mesure d'audience utilise Cloudflare Web Analytics, sans cookie ni identifiant personnel : elle compte les pages vues de façon agrégée. L'hébergeur (GitHub Pages) enregistre des journaux techniques, dont l'adresse IP, pour assurer la sécurité du service.</p>
<p>Les vidéos sont hébergées par YouTube. Elles ne se chargent que si vous cliquez sur le bouton de lecture, en mode de confidentialité renforcée (youtube-nocookie.com).</p>
<h2>Prise de rendez-vous et e-mails</h2>
<p>Si vous réservez un créneau ou nous écrivez, nous utilisons votre nom, votre adresse e-mail professionnelle, votre fonction, votre organisation et le contenu de vos messages pour préparer et assurer l'échange, puis pour le suivi commercial de votre demande. La réservation peut passer par un service tiers de prise de rendez-vous (Microsoft Bookings ou Cal.com), qui traite ces données pour notre compte.</p>
<h2>Prospection auprès des professionnels</h2>
<p>Nous pouvons contacter par e-mail des professionnels au sujet de machines en rapport avec leur activité. Les coordonnées utilisées proviennent de sources publiques (sites des organisations, annuaires professionnels, publications officielles). Chaque message indique comment ne plus être contacté : il suffit de répondre « stop » ou d'écrire à <a href="mailto:{MAIL}">{MAIL}</a>. Votre opposition est prise en compte sans délai.</p>
<h2>Durée de conservation</h2>
<p>Les données de prospection sont conservées au plus 3 ans après le dernier contact émanant de vous. Une opposition est conservée le temps nécessaire pour la respecter.</p>
<h2>Vos droits</h2>
<p>Vous pouvez demander l'accès, la rectification, l'effacement ou la limitation de vos données, et vous opposer à leur traitement, en écrivant à <a href="mailto:{MAIL}">{MAIL}</a>. Vous pouvez aussi saisir la CNIL (cnil.fr).</p>
</div></section>
"""

REDIRECT = """<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Page déplacée</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{url}"><meta http-equiv="refresh" content="0; url={url}">
</head><body><p>Cette page a déménagé : <a href="{url}">{url}</a></p></body></html>
"""

PAGES = {
    "index.html": ("/", "Cristanini France : Chassis Clean, Mini Sanimatic, Fire Stop", "Machines Cristanini en France : lavage automatique sous châssis, lavage de bacs à déchets et première intervention incendie au brouillard d'eau.", HOME, None),
    "chassis-clean/index.html": ("/chassis-clean/", "Chassis Clean : lavage automatique sous châssis | Cristanini", "Chassis Clean lave le dessous des poids lourds, bus et rames en 3 à 4 minutes, sans opérateur sous le véhicule.", CC, "/chassis-clean/"),
    "mini-sanimatic/index.html": ("/mini-sanimatic/", "Mini Sanimatic : lavage et désinfection des bacs | Cristanini", "Le Mini Sanimatic lave et désinfecte les bacs roulants sur place depuis un camion compact, grâce à une cuve brevetée en polyéthylène.", SAN, "/mini-sanimatic/"),
    "fire-stop/index.html": ("/fire-stop/", "Fire Stop : première intervention au brouillard d'eau | Cristanini", "BMFS sur batterie pour les marinas et Fire Stop 200/30 pour l'industrie : première intervention incendie au brouillard d'eau haute pression.", FS, "/fire-stop/"),
    "rendez-vous/index.html": ("/rendez-vous/", "Prendre rendez-vous | Cristanini France", "Réservez 10 minutes en visio pour savoir si une machine Cristanini est adaptée à votre site.", RDV, None),
    "mentions-legales/index.html": ("/mentions-legales/", "Mentions légales | Cristanini France", "Mentions légales du site cristanini.fr.", LEGAL, None),
    "confidentialite/index.html": ("/confidentialite/", "Confidentialité | Cristanini France", "Politique de confidentialité de cristanini.fr.", PRIV, None),
}
REDIRECTS = {"firestop.html": "/fire-stop/#industrie", "water-mist.html": "/fire-stop/"}

if __name__ == "__main__":
    for f, (path, title, desc, body, active) in PAGES.items():
        p = ROOT / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(page(path, title, desc, body, active), encoding="utf-8")
    for f, to in REDIRECTS.items():
        (ROOT / f).write_text(REDIRECT.format(url=SITE + to), encoding="utf-8")
    urls = "".join(f"<url><loc>{SITE}{v[0]}</loc><lastmod>{TODAY}</lastmod></url>" for v in PAGES.values())
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
    print("ok", len(PAGES), "pages")
