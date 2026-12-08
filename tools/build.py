"""Gera as páginas estáticas do site a partir de tools/data.py.
Uso: python3 tools/build.py  (a partir da raiz do repositório)"""
import os, html, json
from urllib.parse import quote
import sys
sys.path.insert(0, os.path.dirname(__file__))
from data import SITE, FILTROS, PROJETOS, SERVICOS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
FNOME = dict(FILTROS)
V = "19"  # versão de cache dos assets

STAR = '<svg class="star" viewBox="0 0 200 200" aria-hidden="true"><path d="{}"/></svg>'
def star_path(n=14, r1=100, r2=56):
    import math
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n - math.pi / 2
        pts.append(f"{100 + r * math.cos(a):.1f},{100 + r * math.sin(a):.1f}")
    return "M" + " L".join(pts) + "Z"
STAR = STAR.format(star_path())

def wa_link(msg="Olá, Isabella! Vi seu portfólio e gostaria de conversar."):
    return f"https://wa.me/{SITE['wa']}?text={quote(msg)}"

def head(title, desc, base, path, tema="vinho", img="assets/img/og.jpg"):
    full = SITE["url"] + path
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="claude:search" content="Portfólio de marketing com projetos de estratégia, social media, design, copy e tráfego pago. O visitante filtra os projetos, abre páginas de case com peças ampliáveis e monta uma mensagem de contato. Visual de cartaz em vinho, verde e rosa com tipografia condensada.">
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{full}">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{full}">
<meta property="og:image" content="{SITE['url']}{img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#3B1516">
<link rel="icon" href="{base}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:ital,wdth,wght@0,62..125,100..900;1,62..125,100..900&family=Fraunces:opsz,wght@9..144,500..700&display=swap">
<link rel="stylesheet" href="{base}assets/css/site.css?v={V}">
<script defer src="{base}assets/js/site.js?v={V}"></script>
</head>
<body data-tema="{tema}">
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
"""

def header(base, atual):
    def item(href, label, key):
        cur = ' aria-current="page"' if key == atual else ""
        return f'<li><a href="{base}{href}"{cur}>{label}</a></li>'
    return f"""<header class="topo">
  <a class="marca" href="{base}index.html" aria-label="Isabella Marcondes, página inicial">
    <span class="marca-fig" aria-hidden="true"><img class="on" src="{base}assets/img/fig-lingua.webp" alt="" width="514" height="600"><img src="{base}assets/img/fig-rock.webp" alt="" width="557" height="600"></span>
    <span class="marca-txt"><strong>Isabella Marcondes</strong><span>Marketing, branding e criação</span></span>
  </a>
  <button class="menu-btn" aria-expanded="false" aria-controls="menu"><span class="sr">Abrir menu</span><i></i><i></i></button>
  <nav id="menu" class="menu" aria-label="Principal">
    <ul>
      {item("#projetos" if atual == "home" else "index.html#projetos", "Projetos", "projetos")}
      {item("sobre.html", "Sobre", "sobre")}
      {item("contato.html", "Contato", "contato")}
    </ul>
    <a class="btn btn-rosa" href="{base}contato.html">Contratar</a>
  </nav>
</header>
"""

def cta(base):
    return f"""<section class="cta" aria-labelledby="cta-t">
  <div class="cta-in">
    <img class="cta-img" src="{base}assets/img/binoculo.webp" alt="" width="1254" height="1254" loading="lazy">
    <div>
      <h2 id="cta-t" class="display">Vamos trabalhar juntos?</h2>
      <p>Conte o que sua marca precisa. Eu respondo com uma proposta clara de como posso ajudar.</p>
      <div class="acoes">
        <a class="btn btn-escuro" href="{base}contato.html">Montar minha mensagem</a>
        <a class="btn btn-linha" href="{wa_link()}" target="_blank" rel="noopener">Chamar no WhatsApp</a>
      </div>
    </div>
  </div>
</section>
"""

def footer(base):
    return f"""<footer class="rodape">
  <div class="rodape-in">
    <p class="rodape-nome display">Isabella Marcondes</p>
    <ul class="rodape-contato">
      <li><a href="mailto:{SITE['email']}">{SITE['email']}</a></li>
      <li><a href="{wa_link()}" target="_blank" rel="noopener">{SITE['tel']}</a></li>
      <li><a href="https://instagram.com/{SITE['insta']}" target="_blank" rel="noopener">@{SITE['insta']}</a></li>
    </ul>
    <ul class="rodape-nav">
      <li><a href="{base}index.html#projetos">Projetos</a></li>
      <li><a href="{base}sobre.html">Sobre</a></li>
      <li><a href="{base}contato.html">Contato</a></li>
      <li><a href="{base}assets/portfolio-isabella-marcondes.pdf" download>Baixar portfólio em PDF</a></li>
    </ul>
  </div>
</footer>
<div class="toast" role="status" aria-live="polite"></div>
</body>
</html>
"""

def tags_html(p):
    return "".join(f'<li>{FNOME[t]}</li>' for t in p["tags"])

# ---------------- HOME ----------------
def home():
    base = ""
    rows = []
    cards = []
    for i, p in enumerate(PROJETOS):
        data = " ".join(p["tags"])
        rows.append(f"""<li class="proj" data-tags="{data}" data-capa="assets/img/capa-{p['k']}-sm.webp">
  <a href="projetos/{p['slug']}.html">
    <img class="proj-img" src="assets/img/capa-{p['k']}-sm.webp" alt="" width="800" height="600" loading="{'eager' if i < 2 else 'lazy'}" style="view-transition-name: capa-{p['k']}">
    <span class="proj-txt">
      <span class="proj-t display">{E(p['titulo'])}</span>
      <span class="proj-g">{E(p['gancho'])}</span>
    </span>
    <span class="proj-meta">
      <span class="proj-cli">{E(p['cliente'])}</span>
      <ul class="tags">{tags_html(p)}</ul>
    </span>
  </a>
</li>""")
    chips = f'<button class="chip" aria-pressed="true" data-f="todos">Todos <span>{len(PROJETOS)}</span></button>' + "".join(
        f'<button class="chip" aria-pressed="false" data-f="{k}">{n} <span>{sum(k in p["tags"] for p in PROJETOS)}</span></button>' for k, n in FILTROS)
    serv = "".join(f"""<li><a href="?f={k}#projetos" data-f="{k}">
  <h3>{E(t)}</h3><p>{E(d)}</p><span class="ver">Ver projetos de {E(FNOME[k].lower())}</span></a></li>""" for k, t, d in SERVICOS)
    out = head("Isabella Marcondes · Portfólio de marketing",
               "Portfólio de Isabella Marcondes, técnica em Marketing: social media, design, estratégia, copy e tráfego pago.",
               base, "")
    out += header(base, "home")
    out += f"""<main id="conteudo">
<section class="hero" aria-labelledby="hero-t">
  <div class="hero-in">
    <h1 id="hero-t" class="hero-nome display"><span>Isabella</span><span>Marcondes</span></h1>
    <div class="hero-txt">
      <p class="hero-lead">Ideias com intenção. Sou técnica em Marketing e transformo objetivos de marca em comunicação visual estratégica: posts, campanhas, copy e planejamento.</p>
      <div class="acoes">
        <a class="btn btn-rosa" href="#projetos">Ver projetos</a>
        <a class="btn btn-linha-claro" href="contato.html">Falar comigo</a>
      </div>
    </div>
    <div class="hero-foto">
      <div class="formas" aria-hidden="true">
        {STAR.replace('class="star"', 'class="star s-verde"')}
        <svg class="orbita" viewBox="0 0 300 120"><ellipse cx="150" cy="60" rx="146" ry="44"/><ellipse cx="150" cy="60" rx="140" ry="38"/></svg>
      </div>
      <img class="retrato" src="assets/img/isabella.webp" alt="Isabella Marcondes de vestido, com a mão na cintura" width="1282" height="1764" fetchpriority="high">
      <div class="figs" aria-hidden="true">
        <span class="fig f1">{STAR.replace('class="star"', 'class="star s-rosa"')}<img src="assets/img/fig-lingua.webp" alt="" width="514" height="600" draggable="false"></span>
        <span class="fig f2"><img src="assets/img/fig-aranha.webp" alt="" width="558" height="700" draggable="false"></span>
        <span class="fig f3"><img src="assets/img/fig-rock.webp" alt="" width="557" height="600" draggable="false"></span>
      </div>
      <p class="figs-dica">Arraste as figurinhas</p>
    </div>
  </div>
</section>

<section id="projetos" class="trabalhos" aria-labelledby="proj-t">
  <div class="trab-topo">
    <h2 id="proj-t" class="display">Projetos</h2>
    <p>{len(PROJETOS)} cases de estratégia, design e mídia, incluindo trabalho real para marca. Filtre pelo que sua marca precisa.</p>
  </div>
  <div class="trab-ctrl">
    <div class="chips" role="group" aria-label="Filtrar projetos por competência">{chips}</div>
    <div class="vista" role="group" aria-label="Modo de exibição">
      <button aria-pressed="false" data-v="lista">Lista</button>
      <button aria-pressed="true" data-v="grade">Grade</button>
    </div>
  </div>
  <ul class="projs" data-v="grade">
    {''.join(rows)}
  </ul>
  <div class="vazio" hidden><img src="assets/img/fig-lingua.webp" alt="" width="514" height="600" loading="lazy"><p>Nenhum projeto com esse filtro ainda. <button class="link-btn" data-f="todos">Ver todos</button></p></div>
  <img class="preview" src="" alt="" aria-hidden="true">
</section>

<section class="servicos" aria-labelledby="serv-t">
  <div class="serv-in">
    <div class="serv-topo">
      <h2 id="serv-t" class="display">Como posso ajudar sua marca</h2>
      <img src="assets/img/megafone.webp" alt="" width="850" height="1274" loading="lazy">
    </div>
    <ul class="serv-lista">{serv}</ul>
  </div>
</section>
</main>
"""
    out += cta(base) + footer(base)
    return out

# ---------------- CASE ----------------
def case(i):
    p = PROJETOS[i]
    base = "../"
    n = len(PROJETOS)
    ant, prox = PROJETOS[(i - 1) % n], PROJETOS[(i + 1) % n]
    imgs = []
    for j, (f, alt) in enumerate(p["imgs"]):
        if f.startswith("video:"):
            v = f[6:]
            imgs.append(f"""<figure class="peca peca-video">
  <video src="../assets/video/{v}.mp4" poster="../assets/img/{v}-capa.webp" controls muted loop playsinline preload="none" aria-label="{E(alt)}"></video>
</figure>""")
            continue
        imgs.append(f"""<figure class="peca">
  <button class="zoom" data-full="../assets/img/{f}.webp" aria-label="Ampliar: {E(alt)}">
    <img src="../assets/img/{f}.webp" alt="{E(alt)}" loading="{'eager' if j == 0 else 'lazy'}">
  </button>
</figure>""")
    link = ""
    if p["link"]:
        link = f'<a class="btn btn-escuro" href="{p["link"][0]}" target="_blank" rel="noopener">{p["link"][1]}<span class="sr"> (abre no Canva)</span></a>'
    fatos = [("Cliente", p["cliente"]), ("Contexto", p["contexto"]), ("Meu papel", p["papel"])]
    if p["ano"][:2] == "20":
        fatos.insert(1, ("Ano", p["ano"]))
    dl = "".join(f"<div><dt>{a}</dt><dd>{E(b)}</dd></div>" for a, b in fatos)
    out = head(f"{p['titulo']} · Isabella Marcondes", p["gancho"], base, f"projetos/{p['slug']}.html", p["tema"], f"assets/img/capa-{p['k']}.webp")
    out += header(base, "projetos")
    out += f"""<main id="conteudo" class="case">
<section class="case-hero">
  <div class="case-hero-in">
    <nav class="migalha" aria-label="Você está em"><a href="../index.html#projetos">Projetos</a> <span aria-hidden="true">/</span> <span>{i + 1} de {n}</span></nav>
    <h1 class="display case-t">{E(p['titulo'])}</h1>
    <p class="case-g">{E(p['gancho'])}</p>
    <ul class="tags">{tags_html(p)}</ul>
    <img class="case-capa" src="../assets/img/capa-{p['k']}.webp" alt="" width="1600" height="1200" style="view-transition-name: capa-{p['k']}">
  </div>
</section>

<section class="case-corpo">
  <dl class="fatos">{dl}</dl>
  <div class="case-texto">
    <div><h2>O desafio</h2><p>{E(p['desafio'])}</p></div>
    <div><h2>O que eu fiz</h2><p>{E(p['fiz'])}</p></div>
    <div class="duas">
      <div><h2>Entregas</h2><ul class="lista">{''.join(f'<li>{E(e)}</li>' for e in p['entregas'])}</ul></div>
      <div><h2>Conceito</h2><ul class="conceito">{''.join(f'<li>{E(c)}</li>' for c in p['conceito'])}</ul></div>
    </div>
    {link}
  </div>
</section>

<section class="pecas" aria-label="Peças do projeto">
  <div class="pecas-in n{min(len(imgs), 3)}">{''.join(imgs)}</div>
  <p class="dica">Clique em uma peça para ampliar.</p>
</section>

<nav class="pager" aria-label="Outros projetos">
  <a class="pg ant" href="{ant['slug']}.html"><span>Anterior</span><strong class="display">{E(ant['titulo'])}</strong></a>
  <a class="pg prox" href="{prox['slug']}.html"><span>Próximo</span><strong class="display">{E(prox['titulo'])}</strong>
    <img src="../assets/img/capa-{prox['k']}-sm.webp" alt="" width="800" height="600" loading="lazy"></a>
</nav>
</main>
<dialog class="lightbox" aria-label="Peça ampliada">
  <form method="dialog"><button class="fechar" aria-label="Fechar">Fechar</button></form>
  <img src="" alt="">
</dialog>
"""
    out += cta(base) + footer(base)
    return out

# ---------------- SOBRE ----------------
def sobre():
    base = ""
    formacao = [
        ("2021 a 2023", "ETEC", "Ensino médio integrado ao técnico em Marketing", "Concluído"),
        ("Abr 2025", "IMAGO", "Curso de tráfego pago, 2 horas", "Concluído"),
        ("Out 2026", "EBAC", "Curso de Marketing Digital, 17 horas", "Concluído"),
        ("Agora", "EBAC", "Especialização em Social Media Manager", "Em andamento"),
    ]
    tl = "".join(f"""<li class="{'atual' if s != 'Concluído' else ''}"><time>{d}</time><h3>{E(e)}</h3><p>{E(c)}</p><span>{s}</span></li>""" for d, e, c, s in formacao)
    out = head("Sobre · Isabella Marcondes", "Quem é Isabella Marcondes: formação, experiência e forma de trabalhar.", base, "sobre.html", "papel")
    out += header(base, "sobre")
    out += f"""<main id="conteudo" class="sobre">
<section class="sobre-hero">
  <div class="sobre-in">
    <h1 class="display">Criatividade com intenção</h1>
    <div class="sobre-bio">
      <p class="grande">Sou Isabella Marcondes, técnica em Marketing e profissional em início de carreira. Transformo ideias em comunicação visual estratégica, com mensagens que se destacam, conectam e fazem sentido para o público.</p>
      <p>Meu trabalho equilibra estética, criatividade e intenção: soluções diretas, atuais e pensadas para cada contexto. Gosto de entender o negócio antes de abrir o Canva.</p>
      <ul class="pilares"><li>Estratégia</li><li>Design</li><li>Comunicação</li></ul>
    </div>
    <img class="sobre-img" src="assets/img/lampada.webp" alt="" width="606" height="1340">
  </div>
</section>

<section class="bloco" aria-labelledby="exp-t">
  <h2 id="exp-t" class="display">Experiência</h2>
  <ul class="exp">
    <li class="exp-floresta">
      <time>Trabalho real</time>
      <h3>Social media</h3>
      <p class="exp-c">Dora Glasses, ótica</p>
      <p>Fotos de produto, reels e campanhas sazonais publicadas no Instagram da marca.</p>
      <a href="projetos/dora-glasses.html">Ver o projeto</a>
    </li>
    <li class="exp-verde">
      <time>Fev a jun 2023</time>
      <h3>Freelancer, social media e design</h3>
      <p class="exp-c">Dra. Cris Bertoldo, biomedicina</p>
      <p>Proposta de rebranding e criação de posts para Instagram, com foco em posicionamento e consistência visual.</p>
      <a href="projetos/imagem-com-proposito.html">Ver o projeto</a>
    </li>
    <li class="exp-vinho">
      <time>Mai a jun 2024</time>
      <h3>Vendedora</h3>
      <p class="exp-c">Omy Joalheria</p>
      <p>Atendimento, apresentação de produtos e comunicação no varejo: contato direto com o cliente, que hoje orienta como penso cada mensagem.</p>
    </li>
  </ul>
</section>

<section class="bloco bloco-escuro" aria-labelledby="form-t">
  <h2 id="form-t" class="display">Formação</h2>
  <ol class="timeline">{tl}</ol>
</section>
</main>
"""
    out += cta(base) + footer(base)
    return out

# ---------------- CONTATO ----------------
def contato():
    base = ""
    servs = ["Social media", "Design de posts e stories", "Estratégia e posicionamento", "Copy e landing page", "Tráfego pago", "Vaga de emprego"]
    relay = SITE.get("relay", "")
    relay_attr = f' data-relay="{relay}"' if relay else ""
    campo_contato = """    <fieldset class="campo tel">
      <legend>Seu WhatsApp, para eu te responder</legend>
      <div class="tel-linha">
        <label><span class="sr">DDD</span><input name="ddd" inputmode="numeric" autocomplete="tel-area-code" maxlength="2" placeholder="DDD" aria-label="DDD" required></label>
        <label><span class="sr">Número</span><input name="numero" inputmode="numeric" autocomplete="tel-local" maxlength="10" placeholder="99999-9999" aria-label="Número" required></label>
      </div>
    </fieldset>
    <label class="campo"><span>Seu e-mail <em>(opcional)</em></span><input name="email" type="email" autocomplete="email"></label>
    <label class="hp" aria-hidden="true"><span>Não preencha</span><input name="site" tabindex="-1" autocomplete="off"></label>
""" if relay else ""
    if relay:
        acoes = """    <div class="acoes">
      <button class="btn btn-verde" type="submit" value="direto">Enviar mensagem</button>
    </div>
    <p class="alt">Prefere usar o seu app? Envie pelo <button class="link" type="submit" value="wa">seu WhatsApp</button> ou <button class="link" type="submit" value="email">seu e-mail</button>.</p>"""
    else:
        acoes = """    <div class="acoes">
      <button class="btn btn-verde" type="submit" value="wa">Enviar pelo WhatsApp</button>
      <button class="btn btn-linha" type="submit" value="email">Enviar por e-mail</button>
    </div>"""
    chips = "".join(f'<label class="op"><input type="checkbox" name="servico" value="{s}"><span>{s}</span></label>' for s in servs)
    out = head("Contato · Isabella Marcondes", "Fale com Isabella Marcondes por WhatsApp, e-mail ou Instagram.", base, "contato.html", "papel")
    out += header(base, "contato")
    out += f"""<main id="conteudo" class="contato">
<section class="cont-in">
  <div class="cont-intro">
    <img class="cont-fig" src="assets/img/fig-aranha.webp" alt="" width="558" height="700">
    <h1 class="display">Vamos trabalhar juntos?</h1>
    <p>Ideias que conectam marcas a pessoas. {"Escreva ao lado e a mensagem chega direto no meu WhatsApp, ou fale comigo pelos canais abaixo." if relay else "Monte sua mensagem ao lado e envie pelo canal que preferir, ou fale direto comigo."}</p>
    <ul class="canais">
      <li><span>E-mail</span><a href="mailto:{SITE['email']}">{SITE['email']}</a><button class="copiar" data-copiar="{SITE['email']}">Copiar</button></li>
      <li><span>WhatsApp</span><a href="{wa_link()}" target="_blank" rel="noopener">{SITE['tel']}</a><button class="copiar" data-copiar="{SITE['tel']}">Copiar</button></li>
      <li><span>Instagram</span><a href="https://instagram.com/{SITE['insta']}" target="_blank" rel="noopener">@{SITE['insta']}</a></li>
    </ul>
  </div>
  <form class="montador" data-wa="{SITE['wa']}" data-email="{SITE['email']}"{relay_attr} novalidate>
    <fieldset>
      <legend>Do que você precisa?</legend>
      <div class="ops">{chips}</div>
    </fieldset>
    <label class="campo"><span>Seu nome</span><input name="nome" autocomplete="name" required></label>
    <label class="campo"><span>Empresa ou marca <em>(opcional)</em></span><input name="empresa" autocomplete="organization"></label>
{campo_contato}    <label class="campo"><span>Conte um pouco sobre o projeto</span><textarea name="msg" rows="4" placeholder="Ex.: quero organizar o Instagram da minha loja e lançar uma campanha em março."></textarea></label>
    <p class="erro" role="alert" hidden></p>
{acoes}
  </form>
</section>
</main>
"""
    out += footer(base)
    return out

def nf():
    base = "/isabella-marcondes/"
    out = head("Página não encontrada · Isabella Marcondes", "Página não encontrada.", base, "404.html")
    out += header(base, "")
    out += f"""<main id="conteudo" class="nf"><img class="nf-fig" src="{base}assets/img/fig-rock.webp" alt="" width="557" height="600"><h1 class="display">Essa página não existe</h1>
<p>O link pode ter mudado. Os projetos continuam todos aqui.</p>
<a class="btn btn-rosa" href="{base}index.html#projetos">Ver projetos</a></main>"""
    out += footer(base)
    return out

def w(path, s):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(s)

w("index.html", home())
w("sobre.html", sobre())
w("contato.html", contato())
w("404.html", nf())
for i, p in enumerate(PROJETOS):
    w(f"projetos/{p['slug']}.html", case(i))
urls = [""] + ["sobre.html", "contato.html"] + [f"projetos/{p['slug']}.html" for p in PROJETOS]
w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
  "".join(f"  <url><loc>{SITE['url']}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
w("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE['url']}sitemap.xml\n")
print("ok", len(urls), "páginas")
