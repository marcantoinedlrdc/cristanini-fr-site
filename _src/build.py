#!/usr/bin/env python3
"""Génère les pages statiques de cristanini.fr.

Usage : python3 _src/build.py   (depuis la racine du dépôt)
Les pages sont écrites à la racine (index.html, chassis-clean/index.html, ...).
Liens de prise de rendez-vous : BOOK ci-dessous. Les boutons passent par les
pages relais /rdv/<produit>/ pour que chaque clic soit compté dans
Cloudflare Web Analytics avant la redirection vers Cal.com.
Pillow (facultatif) sert à écrire width/height des images.
"""
import json
import re
from pathlib import Path
from urllib.parse import quote

try:
    from PIL import Image
except ImportError:  # le site se génère aussi sans Pillow, sans dimensions d'images
    Image = None

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://cristanini.fr"
MAIL = "ma@cristanini.fr"
TODAY = "2026-12-14"
CONTACT = "Marc-Antoine de la Rüe du Can"
LINKEDIN = "https://www.linkedin.com/in/marc-antoine-de-la-r%C3%BCe-du-can-5775492b/"
YOUTUBE = "https://www.youtube.com/@cristaninispa"
CF_TOKEN = "01908de9718f4527952c4f5cf766cc30"

BOOK = {
    "chassis-clean": "https://cal.com/cristanini/chassis-clean",
    "mini-sanimatic": "https://cal.com/cristanini/mini-sanimatic",
    "fire-stop": "https://cal.com/cristanini/fire-stop",
}
QUESTIONS = {
    "chassis-clean": ("Projet Chassis Clean", "Bonjour,\n\nJe souhaite un échange de 15 minutes sur Chassis Clean.\n\nSite et ville :\nVéhicules concernés (camions, bus, rames...) et nombre par semaine :\nLavage sous châssis aujourd'hui (manuel, prestataire...) :\nCréneaux qui me conviennent :\n\nMerci,\n"),
    "mini-sanimatic": ("Projet Mini Sanimatic", "Bonjour,\n\nJe souhaite un échange de 15 minutes sur le Mini Sanimatic.\n\nCollectivité ou entreprise :\nNombre de bacs à laver et volumes (L) :\nLavage des bacs aujourd'hui (en régie, prestataire, aucun) :\nCréneaux qui me conviennent :\n\nMerci,\n"),
    "fire-stop": ("Projet Fire Stop", "Bonjour,\n\nJe souhaite un échange de 15 minutes sur les équipements Fire Stop.\n\nSite (marina, industrie, logistique...) et ville :\nRisque à couvrir et équipe de première intervention :\nCréneaux qui me conviennent :\n\nMerci,\n"),
}


def mailto(key):
    s, b = QUESTIONS[key]
    return f"mailto:{MAIL}?subject={quote(s)}&body={quote(b)}"


def book_link(key):
    return f"/rdv/{key}/" if BOOK[key] else mailto(key)


def book_label(key):
    return "Choisir un créneau de 15 min" if BOOK[key] else "Proposer un créneau par e-mail"


# ---------------------------------------------------------------- images
def dims(path):
    if Image is None:
        return None
    try:
        with Image.open(ROOT / path.lstrip("/")) as im:
            return im.size
    except OSError:
        return None


def wh(path):
    d = dims(path)
    return f' width="{d[0]}" height="{d[1]}"' if d else ""


def img(name, alt, eager=False, extra=""):
    small, big = f"/assets/img/{name}-960.webp", f"/assets/img/{name}.webp"
    db = dims(big)
    srcset = f"{small} 960w, {big} {db[0]}w" if db and db[0] > 960 else None
    s = f' srcset="{srcset}" sizes="(max-width:860px) 100vw, 55vw"' if srcset else ""
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    return f'<img src="{small}"{s}{wh(small)} alt="{alt}"{load}{extra}>'


def raw_img(path, alt, eager=False, extra=""):
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    return f'<img src="{path}"{wh(path)} alt="{alt}"{load}{extra}>'


# ---------------------------------------------------------------- gabarit
NAV = [("/chassis-clean/", "Chassis Clean"), ("/mini-sanimatic/", "Mini Sanimatic"), ("/fire-stop/", "Fire Stop")]

ORG = {
    "@type": "Organization",
    "@id": f"{SITE}/#org",
    "name": "Cristanini S.p.A.",
    "url": f"{SITE}/",
    "logo": f"{SITE}/assets/og/logo.png",
    "address": {"@type": "PostalAddress", "streetAddress": "Via Porton 5", "postalCode": "37010",
                "addressLocality": "Rivoli Veronese", "addressRegion": "VR", "addressCountry": "IT"},
    "sameAs": ["https://www.cristanini.com/", YOUTUBE],
    "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "areaServed": "FR",
                     "email": MAIL, "availableLanguage": "fr"},
}


def ldjson(objs):
    data = {"@context": "https://schema.org", "@graph": [ORG] + objs}
    s = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{s}</script>'


def typo(html):
    """Apostrophes typographiques dans le texte (pas dans les balises)."""
    return re.sub(r">([^<]*)<", lambda m: ">" + m.group(1).replace("'", "’") + "<", html)


def page(path, title, desc, body, active=None, og="home", ld=(), robots=None):
    nav = "".join(
        f'<a href="{h}"{" aria-current=page" if h == active else ""}>{t}</a>' for h, t in NAV
    )
    rob = f'\n<meta name="robots" content="{robots}">' if robots else ""
    html = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">{rob}
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Cristanini, contact France">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/assets/og/{og}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#d9161e">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=2">
{ldjson(list(ld))}
</head>
<body>
<a class="skip" href="#main">Aller au contenu</a>
<header class="top"><div class="wrap">
<a class="logo" href="/" aria-label="Cristanini, contact France, accueil"><b>CRISTANINI</b><span>contact France</span></a>
<button class="menu" aria-expanded="false" aria-controls="nav">Menu</button>
<nav class="nav" id="nav" aria-label="Principale">{nav}<a class="btn" href="/rendez-vous/">Prendre rendez-vous</a></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot band"><div class="wrap">
<div><a class="logo" href="/"><b>CRISTANINI</b></a><p style="margin-top:16px">Fabricant italien de machines de lavage, de désinfection et de lutte contre l'incendie. Via Porton 5, 37010 Rivoli Veronese, Italie.</p></div>
<div><b>Machines</b><a href="/chassis-clean/">Chassis Clean</a><a href="/mini-sanimatic/">Mini Sanimatic</a><a href="/fire-stop/">Fire Stop</a></div>
<div><b>Contact France</b><span>{CONTACT}</span><a href="mailto:{MAIL}">{MAIL}</a><a href="{LINKEDIN}" rel="noopener">LinkedIn</a><a href="/rendez-vous/">Prendre rendez-vous</a></div>
<div><b>Informations</b><a href="/mentions-legales/">Mentions légales</a><a href="/confidentialite/">Confidentialité</a><a href="https://www.cristanini.com/" rel="noopener">Site international</a><a href="{YOUTUBE}" rel="noopener">Vidéos YouTube</a></div>
<div class="end"><span>© 2026 Cristanini S.p.A.</span><span>Ce site ne dépose aucun cookie.</span></div>
</div></footer>
<script src="/assets/site.js?v=1" defer></script>
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "{CF_TOKEN}"}}'></script>
</body>
</html>
"""
    return typo(html)


def video(yt, poster, label, note=""):
    return f"""<div class="vid">{poster}<button type="button" data-yt="{yt}" aria-label="{label}"><span>Lire la vidéo</span></button></div>
<p class="vnote">La vidéo se charge depuis YouTube uniquement si vous cliquez.{(' ' + note) if note else ''}</p>"""


def video_ld(yt, name, desc):
    return {"@type": "VideoObject", "name": name, "description": desc,
            "thumbnailUrl": f"https://i.ytimg.com/vi/{yt}/hqdefault.jpg",
            "embedUrl": f"https://www.youtube-nocookie.com/embed/{yt}",
            "contentUrl": f"https://www.youtube.com/watch?v={yt}",
            "publisher": {"@id": f"{SITE}/#org"}}


def cta(key, title, text):
    return f"""<section class="band on-red cta"><div class="wrap">
<div><h2>{title}</h2><p>{text}</p></div>
<div class="acts"><a class="btn w" href="{book_link(key)}">{book_label(key)}</a><a class="btn ow" href="{mailto(key)}">Écrire plutôt un e-mail</a></div>
</div></section>"""


def faq(items):
    html = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items)
    ld = {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
        for q, a in items]}
    return html, ld


def product(key, name, desc, image, props):
    return {"@type": "Product", "@id": f"{SITE}/{key}/#produit", "name": name, "description": desc,
            "url": f"{SITE}/{key}/", "image": f"{SITE}{image}",
            "brand": {"@type": "Brand", "name": "Cristanini"}, "manufacturer": {"@id": f"{SITE}/#org"},
            "additionalProperty": [{"@type": "PropertyValue", "name": n, "value": v} for n, v in props]}


def contact_block(title="Votre contact en France"):
    return f"""<section class="band steel"><div class="wrap contact">
<div class="avatar" aria-hidden="true">MA</div>
<div><h2>{title}</h2>
<p class="lead2"><b>{CONTACT}</b>, agent commercial de Cristanini pour la France, basé à Angers. C'est moi que vous avez en visio : je connais les machines, je fais le lien avec l'usine et je suis votre projet jusqu'à la mise en service.</p>
<p class="links"><a href="mailto:{MAIL}">{MAIL}</a><a href="{LINKEDIN}" rel="noopener">Profil LinkedIn</a></p></div>
</div></section>"""


SAN_IMG = '<img src="/assets/img/mini-sanimatic-studio.webp" alt="Mini Sanimatic : camion compact, lève-conteneurs à l’arrière soulevant deux bacs roulants"' + wh("/assets/img/mini-sanimatic-studio.webp") + '{}>'

# ---------------------------------------------------------------- accueil
HOME = f"""
<section class="hero">
<div class="txt">
<div class="kick">Cristanini, fabricant italien depuis 1972</div>
<h1>Des machines italiennes pour laver vos camions, vos bacs, et protéger vos sites du feu.</h1>
<p class="lead">Trois machines qui remplacent un travail manuel pénible ou dangereux : le lavage sous châssis des poids lourds, le lavage des bacs à déchets et la première intervention sur un départ de feu.</p>
<div class="acts"><a class="btn w" href="/rendez-vous/">Prendre rendez-vous, 15 minutes</a><a class="btn ow" href="#machines">Voir les machines</a></div>
<div class="profils"><span>Vous gérez :</span><a href="/chassis-clean/">un atelier poids lourds ou un dépôt de bus</a><a href="/mini-sanimatic/">une collectivité ou un service de collecte</a><a href="/fire-stop/">une marina ou un site industriel</a></div>
</div>
<figure class="pic tri" style="margin:0">
{img('chassis-clean-sam300-passage', 'Chassis Clean : un camion passe au-dessus de la rampe de lavage, image Cristanini', True)}
{img('mini-sanimatic-lance', 'Mini Sanimatic sur porteur compact, opérateur à la lance haute pression', True)}
{img('fire-stop-bmfs-essence', 'Essai usine : un pompier met en route le BMFS face à un feu d’essence', True)}
</figure>
</section>

<section class="band" id="machines"><div class="wrap">
<div class="head"><h2>Trois machines, un même interlocuteur en France.</h2><p>Chaque machine est conçue et fabriquée par Cristanini en Italie. Je vous accompagne de l'étude de votre site jusqu'à la mise en service.</p></div>
<div class="prods">
<a class="prod" href="/chassis-clean/"><div class="im">{img('chassis-clean-sam300-rampe', 'Rampe Chassis Clean : 5 buses haute pression posées au sol')}</div><div class="bd"><div class="tag">Ateliers poids lourds, bus, ferroviaire</div><h3>Chassis Clean</h3><p>Une rampe de 5 buses haute pression posée au sol : le véhicule roule au pas au-dessus et tout le dessous est lavé, sans personne sous le camion. Version ferroviaire en fosse.</p><span class="go">Lavage sous châssis →</span></div></a>
<a class="prod" href="/mini-sanimatic/"><div class="im">{img('mini-sanimatic-bac-1100', 'Mini Sanimatic soulevant un bac de 1 100 litres pour le laver')}</div><div class="bd"><div class="tag">Collectivités et prestataires de collecte</div><h3>Mini Sanimatic</h3><p>Un laveur de bacs sur porteur compact : le bac est soulevé, lavé et désinfecté sur place, environ 1 min 10 du sol au sol pour un bac de 1 100 L.</p><span class="go">Laveur de bacs compact →</span></div></a>
<a class="prod" href="/fire-stop/"><div class="im">{img('fire-stop-bmfs-palette', 'Unité BMFS sur batterie devant un feu de palettes, essai usine')}</div><div class="bd"><div class="tag">Marinas, industrie, logistique</div><h3>Fire Stop</h3><p>Des unités mobiles au brouillard d'eau haute pression. En essai usine, un feu de 5 L d'essence est éteint en 10 à 11 secondes avec environ 1 L d'eau.</p><span class="go">Brouillard d'eau mobile →</span></div></a>
</div></div></section>

<section class="band dark"><div class="wrap">
<div class="head"><h2>Comment se passe un projet</h2><p>Pas de démarche commerciale interminable : on vérifie vite si la machine a du sens chez vous.</p></div>
<ol class="steps" style="--n:3">
<li><h3>15 minutes en visio</h3><p>Vous me décrivez votre site, vos véhicules ou vos bacs. Je vous dis franchement si une machine Cristanini est adaptée.</p></li>
<li><h3>Étude de votre site</h3><p>Plans, photos, contraintes d'eau et d'énergie : l'usine valide la configuration adaptée.</p></li>
<li><h3>Offre et démonstration</h3><p>Une offre chiffrée par l'usine, et si besoin une démonstration ou une visite à Rivoli Veronese.</p></li>
</ol></div></section>

<section class="band"><div class="wrap split">
<div><h2>Le fabricant en direct, un contact en France.</h2>
<p class="lead2">Cristanini conçoit et fabrique ses machines à Rivoli Veronese, près de Vérone, depuis 1972. Ses Mini Sanimatic circulent par exemple en Argentine, Colombie, Croatie, Grèce, Slovénie, Afrique du Sud, Suède, au Venezuela et en France.</p>
<ul class="chk"><li>Conception et fabrication en Italie</li><li>Système qualité certifié ISO 9001:2015</li><li>Offre établie directement par l'usine, sans intermédiaire de revente</li></ul>
<a class="btn o" href="/rendez-vous/">Parler de votre projet</a></div>
<figure>{img('mini-sanimatic-bac-1100', 'Démonstration du Mini Sanimatic devant l’usine Cristanini de Rivoli Veronese')}<figcaption class="cap">Devant l'usine de Rivoli Veronese, image Cristanini</figcaption></figure>
</div></section>
{contact_block()}
"""

# ---------------------------------------------------------------- chassis clean
CC_FAQ, CC_FAQ_LD = faq([
    ("Faut-il creuser une fosse ?", "Pas pour la version routière : la rampe de buses se pose au sol, sur la piste de lavage, et le véhicule roule au-dessus. La version ferroviaire, elle, s'installe dans la fosse de l'atelier, sous la voie."),
    ("Comment se passe un lavage ?", "Le conducteur avance au pas au-dessus de la rampe pendant qu'elle projette l'eau haute pression vers le haut. Tout le dessous passe devant les jets, de l'avant à l'arrière. Pour un châssis très encrassé, on refait simplement un passage."),
    ("Les jets sont-ils réglables ?", "Oui. La rampe porte 5 buses dont on règle l'inclinaison à la main, pour viser longerons, essieux, réservoirs et passages de roue selon vos véhicules."),
    ("Avec quoi est-elle alimentée ?", "La rampe se raccorde à un groupe haute pression Cristanini, par exemple le Skid Unit 180/21. On choisit le groupe avec l'usine selon vos véhicules, votre cadence et ce que vous avez déjà sur place."),
    ("D'où vient ce système ?", "Du SAM 300, la rampe que Cristanini fournit pour décontaminer le dessous des véhicules militaires (NRBC). La version civile reprend le même principe pour le lavage des poids lourds et des bus."),
    ("Et les eaux de lavage ?", "Elles doivent passer par un débourbeur-séparateur d'hydrocarbures, comme sur toute aire de lavage. On vérifie ensemble votre installation existante."),
    ("Combien ça coûte ?", "Le prix dépend de la version et de l'installation. Après 15 minutes d'échange, je vous indique un ordre de grandeur, puis l'usine établit une offre précise."),
])

CC = f"""
<section class="hero">
<div class="txt">
<div class="kick">Chassis Clean · lavage sous châssis</div>
<h1>Lavage sous châssis pour poids lourds, bus et rames.</h1>
<p class="lead"><b>Plus personne sous le camion à la lance.</b> Une rampe de 5 buses haute pression est posée au sol. Le véhicule roule au pas au-dessus et tout le dessous passe devant les jets. Pour le ferroviaire, le système est installé dans la fosse et la rame passe par-dessus.</p>
<div class="acts"><a class="btn w" href="{book_link('chassis-clean')}">{book_label('chassis-clean')}</a><a class="btn ow" href="#video">Voir la vidéo</a></div>
<div class="facts"><div><b>5 buses</b><span>inclinables à la main</span></div><div><b>Au sol</b><span>sans fosse pour la route</span></div><div><b>Au pas</b><span>le véhicule passe au-dessus</span></div></div>
</div>
<figure class="pic" style="margin:0">{img('chassis-clean-sam300-rampe', 'Rampe Chassis Clean : 5 buses haute pression posées au sol, jets dirigés vers le haut', True)}<figcaption>Image Cristanini (vidéo SAM 300)</figcaption></figure>
</section>

<section class="band steel"><div class="wrap">
<div class="head"><h2>Aujourd'hui, quelqu'un passe sous le véhicule.</h2><p>Le dessous doit être propre avant une inspection ou une réparation. C'est du temps d'atelier qui ne répare rien, dans la boue et la graisse.</p></div>
<div class="cmp">
<div><figure>{img('nettoyage-manuel-poids-lourd', 'Mécaniciens au travail sous un poids lourd encrassé')}</figure><div class="bd"><span class="lab">Aujourd'hui</span><h3>Lavage manuel à la lance</h3><ul><li>Un opérateur mobilisé sous le véhicule</li><li>Boue, graisse et projections sur la personne</li><li>Un résultat qui dépend de qui tient la lance</li></ul></div></div>
<div class="yes"><figure>{img('chassis-clean-sam300-passage', 'Un camion roule au-dessus de la rampe Chassis Clean, les jets lavent le dessous')}</figure><div class="bd"><span class="lab">Avec Chassis Clean</span><h3>Le véhicule passe au-dessus de la rampe</h3><ul><li>Le conducteur roule au pas, la rampe lave</li><li>Personne sous le véhicule</li><li>Même réglage des jets, même résultat à chaque passage</li></ul></div></div>
</div></div></section>

<section class="band" id="video"><div class="wrap split">
<div><h2>Le véhicule avance. Les jets font le reste.</h2>
<ol class="steps v" style="--n:1;margin-top:40px;gap:34px">
<li><h3>La rampe est posée sur la piste</h3><p>Ses 5 buses sont orientées une fois pour toutes selon vos véhicules.</p></li>
<li><h3>Le véhicule roule au pas au-dessus</h3><p>L'eau haute pression balaie le dessous de l'avant à l'arrière : longerons, essieux, réservoirs, passages de roue.</p></li>
<li><h3>Le dessous est prêt pour l'atelier</h3><p>Un deuxième passage si le châssis est très chargé, et personne n'est allé dessous.</p></li>
</ol></div>
<div>{video('l4FZhoFc4yQ', img('chassis-clean-sam300-passage', 'Camion passant au-dessus de la rampe de lavage'), 'Vidéo Cristanini : un camion passe au-dessus de la rampe', 'Vidéo Cristanini de la version de décontamination militaire (SAM 300M), même principe que la version civile.')}</div>
</div></section>

<section class="band"><div class="wrap">
<div class="head"><h2>Pour qui ?</h2><p>Les sites qui entretiennent des véhicules exposés à la boue, aux graisses, au sel de déneigement ou aux déchets.</p></div>
<div class="who">
<div><h3>Ateliers et concessions poids lourds</h3><p>Des véhicules propres avant diagnostic, contrôle ou réparation, sans mobiliser un mécanicien au lavage.</p></div>
<div><h3>Dépôts de bus et flottes</h3><p>Un lavage du dessous standard pour tout le parc, utile l'hiver quand le sel attaque les châssis.</p></div>
<div><h3>Collecte des déchets et BTP</h3><p>Bennes à ordures, camions de chantier : les châssis les plus chargés, lavés avant l'atelier.</p></div>
</div></div></section>

<section class="band steel" id="ferroviaire"><div class="wrap split rev">
<div><h2>Version ferroviaire : la rame passe par-dessus.</h2>
<p class="lead2">Pour le matériel roulant, les jets sont installés dans la fosse de l'atelier, sous la voie. La rame avance lentement au-dessus et son dessous de caisse est lavé sans opérateur dans la fosse à la lance.</p>
<ul class="chk"><li>Système intégré dans la fosse d'inspection</li><li>La rame roule, les jets restent en place</li><li>Configuration étudiée avec l'usine selon l'atelier et le matériel roulant</li></ul>
<a class="btn o" href="{book_link('chassis-clean')}">Parler de votre atelier</a></div>
<figure>{img('chassis-clean-ferroviaire-fosse', 'Lavage du dessous d’une rame depuis la fosse d’inspection')}<figcaption class="cap">Illustration</figcaption></figure>
</div></section>

<section class="band"><div class="wrap faq">
<div class="head"><h2>Questions fréquentes</h2></div>
{CC_FAQ}
</div></section>
{cta('chassis-clean', 'Votre piste ou votre atelier peut-il accueillir Chassis Clean ?', 'En 15 minutes, on regarde vos véhicules, votre espace et votre lavage actuel. Vous saurez tout de suite si le projet tient la route.')}
"""

CC_LD = [
    product("chassis-clean", "Chassis Clean", "Lavage sous châssis pour poids lourds, bus et matériel ferroviaire : le véhicule roule au pas au-dessus d'une rampe de buses haute pression posée au sol (route) ou installée en fosse (ferroviaire).",
            "/assets/img/chassis-clean-sam300-rampe.webp",
            [("Buses", "5, inclinaison réglable à la main"), ("Installation route", "rampe posée au sol, sans fosse"),
             ("Installation ferroviaire", "en fosse, la rame passe par-dessus"), ("Alimentation", "groupe haute pression Cristanini (par exemple Skid Unit 180/21)"),
             ("Origine", "rampe SAM 300 de décontamination des véhicules")]),
    CC_FAQ_LD,
    video_ld("l4FZhoFc4yQ", "Rampe de lavage sous châssis Cristanini (SAM 300M)", "Un camion roule au pas au-dessus de la rampe à 5 buses haute pression de Cristanini, qui lave tout le dessous du véhicule."),
]

# ---------------------------------------------------------------- mini sanimatic
SAN_FAQ, SAN_FAQ_LD = faq([
    ("Le camion est-il fourni ?", "Le Mini Sanimatic est un équipement monté sur châssis. Nous précisons ensemble si l'offre inclut le véhicule ou s'il est installé sur un châssis que vous fournissez."),
    ("Quel permis faut-il pour le conduire ?", "Cela dépend du châssis retenu et de son poids total en charge. On le vérifie modèle par modèle lors de l'étude, avec la configuration de cuve choisie."),
    ("Quels bacs peut-on laver ?", "Les bacs roulants à deux roues (par exemple 2 × 240 L à la fois) et les conteneurs à quatre roues jusqu'à 1 100 L, plastiques ou métalliques. La compatibilité exacte avec vos formats et vos systèmes de préhension se vérifie lors du premier échange."),
    ("Que deviennent les eaux de lavage ?", "Elles sont récupérées dans le compartiment eau sale de la cuve, puis vidées dans un point de rejet autorisé. Rien ne reste sur la chaussée."),
    ("Peut-on le voir fonctionner ?", "Oui : vidéo ci-dessus, puis démonstration ou visite d'usine à Rivoli Veronese selon votre projet."),
])

SAN = f"""
<section class="hero">
<div class="txt">
<div class="kick">Mini Sanimatic · laveur de bacs à déchets</div>
<h1>Laveur de bacs compact : vos bacs lavés et désinfectés sur place.</h1>
<p class="lead">Le lève-conteneurs soulève le bac et le retourne au-dessus de têtes de lavage rotatives. Il est lavé, désinfecté, puis reposé. Les eaux sales restent dans la cuve du camion.</p>
<div class="acts"><a class="btn w" href="{book_link('mini-sanimatic')}">{book_label('mini-sanimatic')}</a><a class="btn ow" href="#video">Voir la vidéo</a></div>
<div class="facts"><div><b>≈ 1 min 10</b><span>du sol au sol pour un bac de 1 100 L</span></div><div><b>3 modèles</b><span>50–80, 130 et 250</span></div><div><b>2 versions</b><span>eau surchauffée ou eau froide</span></div></div>
</div>
<figure class="pic" style="margin:0;background:#fff;display:grid;place-items:center">{SAN_IMG.format(' fetchpriority="high" style="width:100%;height:auto;max-height:100%;object-fit:contain"')}</figure>
</section>

<section class="band"><div class="wrap split">
<div><h2>Une cuve en polyéthylène qui allège le camion.</h2>
<p class="lead2">Un laveur de bacs classique embarque une cuve inox d'environ 5 500 L, qui pèse à elle seule 1 370 kg. Le Mini Sanimatic travaille avec une cuve en polyéthylène haute densité de 1 100 à 1 300 L, d'environ 150 kg, séparée entre eau propre et eau sale.</p>
<ul class="chk"><li>Une cuve deux fois plus légère par litre transporté</li><li>Moins d'eau embarquée, donc un porteur plus petit et plus maniable en centre-ville</li><li>Un polyéthylène plus résistant aux acides que l'inox AISI 304</li></ul>
<p class="src">Source : document technique Cristanini UP 621. Les chiffres comparent la cuve seule, à vide.</p></div>
<div class="figs pair">
<div><b>0,25 kg</b><span>par litre : cuve inox d'un laveur classique (1 370 kg pour 5 500 L)</span></div>
<div><b>0,12 kg</b><span>par litre : cuve PEHD du Mini Sanimatic (150 kg pour 1 300 L)</span></div>
</div>
</div></section>

<section class="band dark" id="video"><div class="wrap split">
<div><h2>Le bac monte, se lave, redescend.</h2>
<ol class="steps v" style="--n:1;margin-top:40px;gap:34px;color:#fff">
<li><h3>Le lève-conteneurs saisit le bac</h3><p>Bacs roulants à deux roues, par deux, ou conteneurs à quatre roues jusqu'à 1 100 L.</p></li>
<li><h3>Les têtes rotatives lavent l'intérieur</h3><p>Eau haute pression, chaude ou froide selon la version, puis désinfection.</p></li>
<li><h3>Le bac revient propre</h3><p>Environ 1 min 10 du sol au sol pour un bac de 1 100 L dans la démonstration usine. Les eaux de lavage restent dans la cuve.</p></li>
</ol></div>
<div>{video('AR1GfWRVmGs', img('mini-sanimatic-bac-1100', ''), 'Vidéo du Mini Sanimatic en fonctionnement')}</div>
</div></section>

<section class="band"><div class="wrap">
<div class="head"><h2>Trois modèles selon vos tournées</h2><p>Nombre de conteneurs lavés par cycle selon le fabricant (liste Cristanini UP 770).</p></div>
<div class="figs"><div><b>50 à 60</b><span>conteneurs par cycle · Mini Sanimatic 50–80</span></div><div><b>80 à 90</b><span>conteneurs par cycle · Mini Sanimatic 130</span></div><div><b>160 à 170</b><span>conteneurs par cycle · Mini Sanimatic 250</span></div></div>
<p class="src">Chaque modèle existe en version eau surchauffée et en version eau froide. La compatibilité avec vos bacs et vos véhicules se vérifie lors de l'étude.</p>
</div></section>

<section class="band steel"><div class="wrap split">
<div><h2>Pour qui ?</h2>
<div class="who one" style="margin-top:28px">
<div><h3>Communes et intercommunalités</h3><p>Proposer le lavage des bacs aux habitants ou laver le parc en régie.</p></div>
<div><h3>Syndicats de collecte et de traitement</h3><p>Un service d'hygiène sur tout le territoire, sans investir dans un gros porteur.</p></div>
<div><h3>Prestataires de lavage de bacs</h3><p>Un camion plus léger pour des tournées plus longues et moins de carburant.</p></div>
<div><h3>Bailleurs, campings, sites touristiques</h3><p>Des points de regroupement propres, sans odeurs, en pleine saison.</p></div>
</div></div>
<figure>{raw_img('/assets/img/mini-sanimatic-conteneur-metal.webp', 'Mini Sanimatic prenant un conteneur métallique à quatre roues', extra=' style="max-height:760px;width:auto;margin-inline:auto"')}<figcaption class="cap">Conteneur métallique à quatre roues, photo Cristanini</figcaption></figure>
</div></section>

<section class="band"><div class="wrap faq">
<div class="head"><h2>Questions fréquentes</h2></div>
{SAN_FAQ}
</div></section>
{cta('mini-sanimatic', 'Vous lavez vos bacs, ou vous aimeriez le faire ?', 'En 15 minutes en visio, on regarde votre parc de bacs, vos tournées et votre organisation actuelle.')}
"""

SAN_LD = [
    product("mini-sanimatic", "Mini Sanimatic", "Laveur de bacs à déchets sur porteur compact : lavage et désinfection des bacs roulants et conteneurs sur place, cuve brevetée en polyéthylène.",
            "/assets/img/mini-sanimatic-studio.webp",
            [("Modèles", "50–80, 130 et 250"), ("Versions", "eau surchauffée ou eau froide"),
             ("Cuve", "polyéthylène haute densité, 1 100 à 1 300 L, environ 150 kg"),
             ("Temps de lavage d'un bac de 1 100 L", "environ 1 min 10 du sol au sol (démonstration usine)")]),
    SAN_FAQ_LD,
    video_ld("AR1GfWRVmGs", "Mini Sanimatic en fonctionnement", "Le laveur de bacs Mini Sanimatic soulève, lave et désinfecte des bacs à déchets."),
]

# ---------------------------------------------------------------- fire stop
FS_FAQ, FS_FAQ_LD = faq([
    ("Fire Stop remplace-t-il les extincteurs ou les RIA ?", "Non. C'est un moyen de première intervention qui s'ajoute à vos extincteurs et à vos robinets d'incendie armés. Il ne dispense pas d'appeler les secours."),
    ("Faut-il une formation ?", "La mise en œuvre est simple, mais une prise en main avec votre équipe est prévue à la livraison. On en définit le contenu selon vos procédures."),
    ("Quel entretien ?", "Un contrôle périodique de l'unité, de la charge de la batterie (BMFS) ou du moteur (200/30) et des flexibles. Le détail est donné dans la documentation de l'usine."),
    ("Et la réglementation d'une marina ?", "On vérifie ensemble ce que prévoient votre règlement de police portuaire, votre plan de sécurité et votre assureur, pour placer les unités au bon endroit."),
])

FS = f"""
<section class="hero">
<div class="txt">
<div class="kick">Fire Stop · brouillard d'eau haute pression</div>
<h1>Brouillard d'eau mobile : attaquer le feu dès le départ, avec peu d'eau.</h1>
<p class="lead">Des unités mobiles de première intervention qui pulvérisent l'eau en microgouttelettes. En essai usine, le BMFS éteint un feu de 5 L d'essence en 10 à 11 secondes avec environ 1 L d'eau, sans poudre à nettoyer ensuite.</p>
<div class="acts"><a class="btn w" href="{book_link('fire-stop')}">{book_label('fire-stop')}</a><a class="btn ow" href="#marinas">Marinas</a><a class="btn ow" href="#industrie">Industrie</a></div>
<div class="facts"><div><b>10–11 s</b><span>feu de 5 L d'essence éteint (essai BMFS)</span></div><div><b>≈ 1 L</b><span>d'eau pour ce feu</span></div><div><b>40&nbsp;m</b><span>de flexible sur le Fire Stop 200/30</span></div></div>
</div>
<figure class="pic" style="margin:0">{img('fire-stop-bmfs-essence', 'Essai usine Cristanini : un pompier met en route le BMFS face à un feu d’essence', True, ' style="object-position:20% 50%"')}<figcaption>Essai usine Cristanini, 2023</figcaption></figure>
</section>

<section class="band" id="marinas"><div class="wrap split">
<div><div class="tag" style="color:var(--red-t);font-weight:700;margin-bottom:10px">Marinas et ports de plaisance</div>
<h2>BMFS : la première réponse au bout du ponton.</h2>
<p class="lead2">Dans une marina, les bateaux sont serrés. Le Battery Mini Fire Stop se range sur le ponton, démarre sur batterie, et une seule personne le met en œuvre avant que le feu ne gagne les bateaux voisins.</p>
<div class="figs sm" style="margin:28px 0"><div><b>90 bar</b><span>pression</span></div><div><b>10 m</b><span>de flexible</span></div><div><b>32 kg</b><span>réservoir plein</span></div></div>
<p class="src">Autonomie annoncée : environ 2 minutes sur le réservoir embarqué de 7 L, jusqu'à 10 minutes sur batterie avec une arrivée d'eau. Sources : brochure BMFS et vidéo d'essai Cristanini (2023).</p>
<div class="acts" style="margin-top:22px"><a class="btn" href="{book_link('fire-stop')}">Parler de votre marina</a><a class="btn o" href="/assets/brochure-bmfs-fr.pdf">Brochure BMFS (PDF)</a></div></div>
<div>{video('9rYpdu_Ue-k', img('fire-stop-bmfs-palette', ''), 'Vidéo d’essai du BMFS, Battery Mini Fire Stop', 'Essais usine : feu de palettes, puis feux de 5 L d’essence.')}</div>
</div></section>

<section class="band steel" id="industrie"><div class="wrap split rev">
<div><div class="tag" style="color:var(--red-t);font-weight:700;margin-bottom:10px">Industrie, logistique, déchets, énergie</div>
<h2>Fire Stop 200/30 : plus d'allonge pour les équipes de site.</h2>
<p class="lead2">Une unité sur châssis roulant, à moteur essence, avec 40 m de flexible haute pression. L'équipe garde l'unité en retrait et atteint le foyer, dans un entrepôt, un atelier, un quai ou une zone de stockage.</p>
<div class="figs sm" style="margin:28px 0"><div><b>180 bar</b><span>pression de travail</span></div><div><b>12 L/min</b><span>débit maximal</span></div><div><b>40 m</b><span>de flexible HP</span></div></div>
<p class="src">980 × 710 × 1 090 mm, 200 kg sans accessoires. Source : brochure Fire Stop 200/30.</p>
<div class="acts" style="margin-top:22px"><a class="btn" href="{book_link('fire-stop')}">Parler de votre site</a><a class="btn o" href="/assets/brochure-firestop-200-30-fr.pdf">Brochure 200/30 (PDF)</a></div></div>
<figure>{img('fire-stop-200-30-unite', 'Unité Fire Stop 200/30 sur son châssis, déplacée par un pompier')}<figcaption class="cap">Fire Stop 200/30, image Cristanini</figcaption></figure>
</div></section>

<section class="band dark"><div class="wrap">
<div class="head"><h2>Pourquoi le brouillard d'eau ?</h2><p>La même quantité d'eau, divisée en microgouttelettes, offre une surface de contact bien plus grande avec la chaleur.</p></div>
<ol class="steps" style="--n:3;color:#fff">
<li><h3>Il refroidit</h3><p>Les gouttelettes absorbent la chaleur du foyer et se transforment en vapeur.</p></li>
<li><h3>Il étouffe localement</h3><p>La vapeur occupe plus de volume et déplace l'oxygène autour de la flamme.</p></li>
<li><h3>Il épargne le reste</h3><p>Peu d'eau déversée, aucun résidu de poudre sur les équipements.</p></li>
</ol>
<div style="margin-top:48px">{video('zIGZnCNqme8', img('fire-stop-200-30-test-essence', ''), 'Vidéo comparative : Fire Stop 200/30 contre extincteur à poudre', 'Essai Cristanini : Fire Stop 200/30 comparé à des extincteurs à poudre.')}</div>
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

<section class="band steel"><div class="wrap faq">
<div class="head"><h2>Questions fréquentes</h2></div>
{FS_FAQ}
</div></section>
{cta('fire-stop', 'Préparons votre première intervention.', 'En 15 minutes, on regarde les zones à couvrir, vos accès et votre équipe. Vous saurez quelle unité convient et combien en prévoir.')}
"""

FS_LD = [
    product("fire-stop", "Fire Stop BMFS (Battery Mini Fire Stop)", "Unité mobile de première intervention au brouillard d'eau haute pression, sur batterie, pour les marinas et ports.",
            "/assets/img/fire-stop-bmfs-essence.webp",
            [("Pression", "90 bar"), ("Flexible", "10 m"), ("Poids réservoir plein", "32 kg"),
             ("Autonomie", "environ 2 min sur réservoir de 7 L, jusqu'à 10 min avec arrivée d'eau"),
             ("Essai usine", "feu de 5 L d'essence éteint en 10 à 11 s avec environ 1 L d'eau")]),
    {**product("fire-stop", "Fire Stop 200/30", "Unité mobile de première intervention au brouillard d'eau haute pression sur châssis roulant, moteur essence, pour l'industrie et la logistique.",
               "/assets/img/fire-stop-200-30-unite.webp",
               [("Pression de travail", "180 bar"), ("Débit maximal", "12 L/min"), ("Flexible", "40 m"),
                ("Dimensions", "980 × 710 × 1 090 mm"), ("Poids", "200 kg sans accessoires")]),
     "@id": f"{SITE}/fire-stop/#produit-200-30"},
    FS_FAQ_LD,
    video_ld("9rYpdu_Ue-k", "BMFS, Battery Mini Fire Stop : essais d'extinction", "Essais usine Cristanini du BMFS sur un feu de palettes et des feux de 5 L d'essence."),
    video_ld("zIGZnCNqme8", "Fire Stop 200/30 contre extincteur à poudre", "Essai comparatif Cristanini entre le Fire Stop 200/30 et des extincteurs à poudre sur feux d'essence."),
]

# ---------------------------------------------------------------- rendez-vous
def book_card(key, name, items):
    return f"""<div><h2>{name}</h2><ul>{''.join(f'<li>{i}</li>' for i in items)}</ul>
<a class="btn" href="{book_link(key)}">{book_label(key)}</a><small>Visio de 15 minutes avec Marc-Antoine, créneau au choix. <a href="{mailto(key)}">Ou par e-mail</a>.</small></div>"""


RDV = f"""
<section class="band on-red"><div class="wrap">
<h1>15 minutes pour savoir si la machine a du sens chez vous.</h1>
<p class="lead2" style="max-width:40em">Un échange en visio, sans engagement. Vous décrivez votre site, je vous dis franchement si une machine Cristanini est adaptée, et ce que serait l'étape suivante.</p>
</div></section>
<section class="band"><div class="wrap">
<div class="book">
{book_card('chassis-clean', 'Chassis Clean', ['Votre site et vos véhicules', 'Votre lavage sous châssis aujourd’hui', 'La place disponible'])}
{book_card('mini-sanimatic', 'Mini Sanimatic', ['Votre parc de bacs', 'Vos tournées', 'Votre organisation actuelle'])}
{book_card('fire-stop', 'Fire Stop', ['Les zones à couvrir', 'Vos accès', 'Votre équipe de première intervention'])}
</div>
<div class="after"><h2>Après la réservation</h2>
<ol><li>Vous recevez une confirmation avec le lien de visio et un rappel avant le rendez-vous.</li><li>À l'heure dite, nous parlons 15 minutes de votre site et de votre besoin.</li><li>Vous repartez avec une réponse claire : la machine est adaptée ou non, et ce que serait l'étape suivante (étude, offre de l'usine, démonstration).</li></ol></div>
<p class="src" style="margin-top:28px">Vous préférez écrire ? <a href="mailto:{MAIL}">{MAIL}</a>. Les informations que vous transmettez servent uniquement à préparer l'échange (voir <a href="/confidentialite/">confidentialité</a>).</p>
</div></section>
{contact_block('Vous parlerez avec moi')}
"""

# ---------------------------------------------------------------- légal
LEGAL = f"""
<section class="band"><div class="wrap prose">
<h1>Mentions légales</h1>
<h2>Éditeur du site</h2>
<p>Cristanini S.p.A., société par actions de droit italien<br>Via Porton 5, 37010 Rivoli Veronese (VR), Italie<br>Numéro de TVA : IT01281250231<br>Téléphone : +39 045 6269400<br>E-mail : <a href="mailto:cristanini@cristanini.it">cristanini@cristanini.it</a><br>Site : <a href="https://www.cristanini.it/" rel="noopener">cristanini.it</a></p>
<h2>Directeur de la publication</h2>
<p>{CONTACT}, agent commercial de Cristanini pour la France, <a href="mailto:{MAIL}">{MAIL}</a></p>
<h2>Hébergement</h2>
<p>GitHub, Inc. (GitHub Pages), 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</p>
<h2>Propriété intellectuelle</h2>
<p>Les textes, visuels et vidéos de ce site sont la propriété de Cristanini S.p.A. ou utilisés avec son autorisation. Les images extraites des vidéos Cristanini sont signalées comme telles ; les mises en situation illustratives sont signalées « Illustration ».</p>
<h2>Informations techniques</h2>
<p>Les données techniques citées proviennent de la documentation Cristanini et sont données à titre indicatif. Elles peuvent évoluer sans préavis. Seule l'offre établie par l'usine engage Cristanini.</p>
</div></section>
"""

PRIV = f"""
<section class="band"><div class="wrap prose">
<h1>Confidentialité</h1>
<p>Mise à jour : 14 décembre 2026.</p>
<h2>Responsable du traitement</h2>
<p>Cristanini S.p.A., Via Porton 5, 37010 Rivoli Veronese (VR), Italie. Contact pour toute question sur vos données : <a href="mailto:{MAIL}">{MAIL}</a>.</p>
<h2>Ce site</h2>
<p>Ce site ne dépose aucun cookie et n'utilise aucun outil de suivi publicitaire. Il ne comporte pas de formulaire. La mesure d'audience utilise Cloudflare Web Analytics, sans cookie ni identifiant personnel : elle compte les pages vues de façon agrégée, y compris les clics vers la prise de rendez-vous. L'hébergeur (GitHub Pages) enregistre des journaux techniques, dont l'adresse IP, pour assurer la sécurité du service.</p>
<p>Les vidéos sont hébergées par YouTube. Elles ne se chargent que si vous cliquez sur le bouton de lecture, en mode de confidentialité renforcée (youtube-nocookie.com).</p>
<h2>Prise de rendez-vous et e-mails</h2>
<p>Si vous réservez un créneau ou nous écrivez, nous utilisons votre nom, votre adresse e-mail professionnelle, votre organisation, les réponses aux questions de réservation et le contenu de vos messages pour préparer et assurer l'échange, puis pour le suivi commercial de votre demande. La réservation passe par Cal.com, qui traite ces données pour notre compte. Les e-mails sont reçus sur une messagerie Zoho Mail hébergée dans l'Union européenne et transférés vers la messagerie professionnelle Microsoft 365 de notre contact France.</p>
<h2>Base légale</h2>
<p>Ces traitements reposent sur notre intérêt légitime à répondre aux demandes des professionnels et à leur présenter des machines en rapport avec leur activité (article 6.1.f du RGPD), ou sur les mesures précontractuelles que vous demandez.</p>
<h2>Prospection auprès des professionnels</h2>
<p>Nous pouvons contacter par e-mail des professionnels au sujet de machines en rapport avec leur activité. Les coordonnées utilisées proviennent de sources publiques (sites des organisations, annuaires professionnels, publications officielles). Chaque message indique comment ne plus être contacté : il suffit de répondre « stop » ou d'écrire à <a href="mailto:{MAIL}">{MAIL}</a>. Votre opposition est prise en compte sans délai.</p>
<h2>Prestataires et transferts hors de l'Union européenne</h2>
<p>Certains prestataires sont établis aux États-Unis : GitHub (hébergement), Cal.com (prise de rendez-vous), Cloudflare (mesure d'audience), Google (vidéos YouTube, seulement si vous lancez une vidéo) et Microsoft (messagerie). Ces transferts sont encadrés par le cadre de protection des données UE–États-Unis ou par les clauses contractuelles types de la Commission européenne, selon le prestataire.</p>
<h2>Durée de conservation</h2>
<p>Les données de prospection sont conservées au plus 3 ans après le dernier contact émanant de vous. Une opposition est conservée le temps nécessaire pour la respecter.</p>
<h2>Vos droits</h2>
<p>Vous pouvez demander l'accès, la rectification, l'effacement ou la limitation de vos données, et vous opposer à leur traitement, en écrivant à <a href="mailto:{MAIL}">{MAIL}</a>. Vous pouvez aussi saisir la CNIL (cnil.fr) ou l'autorité italienne (garanteprivacy.it).</p>
</div></section>
"""

NOTFOUND = """
<section class="band on-red"><div class="wrap">
<h1>Cette page n'existe pas.</h1>
<p class="lead2" style="max-width:40em">Le lien est peut-être ancien. Voici les machines présentées sur ce site :</p>
<div class="acts" style="margin-top:28px"><a class="btn w" href="/chassis-clean/">Chassis Clean</a><a class="btn w" href="/mini-sanimatic/">Mini Sanimatic</a><a class="btn w" href="/fire-stop/">Fire Stop</a><a class="btn ow" href="/">Accueil</a></div>
</div></section>
"""

REDIRECT = """<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Page déplacée</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{url}"><meta http-equiv="refresh" content="0; url={url}">
</head><body><p>Cette page a déménagé : <a href="{url}">{url}</a></p></body></html>
"""

# Page relais : comptée par Cloudflare Web Analytics, puis redirection vers Cal.com.
RELAY = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prise de rendez-vous {name} | Cristanini</title>
<meta name="robots" content="noindex,nofollow">
<meta http-equiv="refresh" content="3; url={url}">
<style>body{{font:17px/1.5 system-ui,Arial,sans-serif;display:grid;place-items:center;min-height:90vh;margin:0;color:#16181a}}a{{color:#b3121a}}</style>
</head><body><p>Ouverture de l'agenda {name}… <a href="{url}">Continuer vers la prise de rendez-vous</a></p>
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "{token}"}}'></script>
<script>setTimeout(function(){{location.replace("{url}")}},900)</script>
</body></html>
"""

HOME_LD = [{"@type": "WebSite", "@id": f"{SITE}/#site", "name": "Cristanini, contact France", "url": f"{SITE}/", "inLanguage": "fr-FR", "publisher": {"@id": f"{SITE}/#org"}}]

PAGES = {
    "index.html": ("/", "Lavage sous châssis, laveur de bacs, brouillard d'eau | Cristanini", "Machines Cristanini en France : lavage sous châssis automatique des poids lourds, laveur de bacs à déchets compact et brouillard d'eau mobile contre l'incendie.", HOME, None, "home", HOME_LD),
    "chassis-clean/index.html": ("/chassis-clean/", "Lavage sous châssis poids lourds, bus et rames | Chassis Clean", "Chassis Clean lave le dessous des poids lourds, bus et rames : le véhicule roule au pas au-dessus d'une rampe de 5 buses haute pression posée au sol.", CC, "/chassis-clean/", "chassis-clean", CC_LD),
    "mini-sanimatic/index.html": ("/mini-sanimatic/", "Laveur de bacs à déchets compact | Mini Sanimatic Cristanini", "Le Mini Sanimatic lave et désinfecte les bacs roulants sur place depuis un porteur compact : environ 1 min 10 pour un bac de 1 100 L, cuve légère en polyéthylène.", SAN, "/mini-sanimatic/", "mini-sanimatic", SAN_LD),
    "fire-stop/index.html": ("/fire-stop/", "Brouillard d'eau mobile pour marinas et industrie | Fire Stop", "BMFS sur batterie pour les marinas et Fire Stop 200/30 pour l'industrie : première intervention au brouillard d'eau haute pression, avec très peu d'eau.", FS, "/fire-stop/", "fire-stop", FS_LD),
    "rendez-vous/index.html": ("/rendez-vous/", "Prendre rendez-vous, 15 minutes en visio | Cristanini", "Réservez 15 minutes en visio avec le contact France de Cristanini pour savoir si une machine est adaptée à votre site.", RDV, None, "home", []),
    "mentions-legales/index.html": ("/mentions-legales/", "Mentions légales | Cristanini", "Mentions légales du site cristanini.fr.", LEGAL, None, "home", []),
    "confidentialite/index.html": ("/confidentialite/", "Confidentialité | Cristanini", "Politique de confidentialité de cristanini.fr.", PRIV, None, "home", []),
}
REDIRECTS = {"firestop.html": "/fire-stop/#industrie", "water-mist.html": "/fire-stop/"}
NAMES = {"chassis-clean": "Chassis Clean", "mini-sanimatic": "Mini Sanimatic", "fire-stop": "Fire Stop"}

LLMS = f"""# Cristanini, contact France

> Site français du fabricant italien Cristanini S.p.A. (Rivoli Veronese, depuis 1972). Trois machines proposées en France : Chassis Clean (lavage sous châssis des poids lourds, bus et rames par passage au-dessus d'une rampe de buses), Mini Sanimatic (laveur de bacs à déchets sur porteur compact) et Fire Stop (première intervention incendie au brouillard d'eau haute pression). Contact commercial France : {CONTACT}, {MAIL}. Prise de rendez-vous : 15 minutes en visio.

## Machines
- [Chassis Clean]({SITE}/chassis-clean/) : lavage sous châssis par passage. Version routière : rampe de 5 buses haute pression à inclinaison réglable, posée au sol, le véhicule roule au pas au-dessus (même principe que la rampe SAM 300 de décontamination militaire). Version ferroviaire : système en fosse, la rame passe par-dessus. Alimentation par un groupe haute pression Cristanini.
- [Mini Sanimatic]({SITE}/mini-sanimatic/) : laveur de bacs à déchets compact, environ 1 min 10 du sol au sol pour un bac de 1 100 L, cuve PEHD de 1 100 à 1 300 L d'environ 150 kg, modèles 50–80, 130 et 250.
- [Fire Stop]({SITE}/fire-stop/) : BMFS sur batterie (90 bar, 10 m de flexible, 32 kg, feu de 5 L d'essence éteint en 10–11 s avec environ 1 L d'eau en essai usine) et Fire Stop 200/30 (180 bar, 12 L/min, 40 m de flexible).

## Contact
- [Prendre rendez-vous]({SITE}/rendez-vous/)
- [Mentions légales]({SITE}/mentions-legales/)
- [Confidentialité]({SITE}/confidentialite/)
"""

ROBOTS = f"""User-agent: *
Allow: /
Disallow: /rdv/

# Moteurs de recherche et assistants IA : accès explicitement autorisé.
User-agent: Googlebot
User-agent: Bingbot
User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: PerplexityBot
User-agent: ClaudeBot
User-agent: Claude-SearchBot
User-agent: Google-Extended
Allow: /
Disallow: /rdv/

Sitemap: {SITE}/sitemap.xml
"""

if __name__ == "__main__":
    for f, (path, title, desc, body, active, og, ld) in PAGES.items():
        p = ROOT / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(page(path, title, desc, body, active, og, ld), encoding="utf-8")
    (ROOT / "404.html").write_text(page("/404.html", "Page introuvable | Cristanini", "Cette page n'existe pas.", NOTFOUND, robots="noindex"), encoding="utf-8")
    for key, url in BOOK.items():
        if url:
            p = ROOT / "rdv" / key / "index.html"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(RELAY.format(name=NAMES[key], url=url, token=CF_TOKEN), encoding="utf-8")
    for f, to in REDIRECTS.items():
        (ROOT / f).write_text(REDIRECT.format(url=SITE + to), encoding="utf-8")
    urls = "".join(f"<url><loc>{SITE}{v[0]}</loc><lastmod>{TODAY}</lastmod></url>" for v in PAGES.values())
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
    (ROOT / "llms.txt").write_text(LLMS, encoding="utf-8")
    (ROOT / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    print("ok", len(PAGES), "pages")
