#!/usr/bin/env python3
"""Genera el sitio estático y las previsualizaciones sociales desde apuntadas.json."""
from pathlib import Path
from html import escape
from collections import Counter
from urllib.parse import quote, urlparse
import json, re

ROOT = Path(__file__).resolve().parent
BASE = "https://chileapunta.github.io"
CORREO = "chileapunta@gmail.com"
DATA = json.loads((ROOT/"apuntadas.json").read_text(encoding="utf-8"))
RECORDS = DATA["apuntadas"]
GLOSSARY = [
 ("Apuntado de cobertura","Palma extendida para abarcar superficies que desbordan la capacidad del dedo índice."),
 ("Apuntado de precisión","Índice concentrado en un punto. Precisión digital en su sentido más literal."),
 ("Apuntado con mano en jarra","Una mano indica el proyecto; la otra mantiene la estabilidad postural."),
 ("Apuntado delegado","Una autoridad ejecuta el gesto; otra observa el procedimiento."),
 ("Apuntado coral","Convergencia de dos o más extremidades superiores sobre un mismo soporte."),
 ("Apuntado instrumental","Extensión del alcance mediante lápices, reglas, punteros u otro equipamiento."),
 ("Apuntado preventivo","Acto de señalar una obra antes de que exista materialmente."),
 ("Apuntado retrospectivo","Señalamiento de una obra cuya materialización ya puede documentarse."),
 ("Apuntología","Disciplina ficticia dedicada a observar, clasificar y documentar apuntadas."),
]
def e(s): return escape(str(s or ""), quote=True)
def slug(a):
    val = str(a["id"]).lower()
    if not re.fullmatch(r"cl-[0-9]{4,}",val): raise ValueError("ID no válido: "+val)
    return val
def path(a): return f"fichas/{slug(a)}.html"
def url(a): return f"{BASE}/{path(a)}"
def safe_url(s):
    u=urlparse(str(s or ""))
    return str(s) if u.scheme in ("http","https") and u.netloc else ""
def photo_allowed(a):
    rights=a.get("derechos",{})
    return (rights.get("estado")=="verificada" or
            (rights.get("estado")=="pendiente" and (rights.get("imagen_preexistente_en_revision") is True or rights.get("copia_en_revision_excepcional") is True)))
def photo(a,prefix="",large=False):
    name=a.get("imagen","")
    if not name or not photo_allowed(a):
        link = safe_url(a.get("fuente"))
        return f'<div class="photo-unavailable"><p>Fotografía no reproducida en este archivo.</p>{f"""<a href="{e(link)}" target="_blank" rel="noopener noreferrer">Consultar la fuente original</a>""" if link else ""}</div>'
    if not re.fullmatch(r"[A-Za-z0-9._-]+",name): raise ValueError("Nombre de foto no válido")
    return f'<img class="{"detail-photo" if large else "entry-photo"}" src="{e(prefix+name)}" alt="{e(a.get("descripcion") or a.get("titulo"))}" width="800" height="533" loading="{"eager" if large else "lazy"}" decoding="async">'
def rights_label(a):
    state=a.get("derechos",{}).get("estado","pendiente")
    return {"verificada":("verificada","Licencia verificada"),"restringida":("restringida","Reproducción restringida")}.get(state,("pendiente","Licencia por verificar"))
def license_details(a):
    d=a.get("derechos",{}); state,label=rights_label(a)
    link=safe_url(d.get("url_licencia"))
    license_name=e(d.get("licencia") or "No verificada")
    return f'''<div class="rights-box"><div class="rights-line"><span class="rights-tag {state}">{label}</span><span>{license_name}</span></div>
<p><strong>Crédito:</strong> {e(a.get("creditos") or "No identificado")}</p>
{"<p>"+e(d.get("nota"))+"</p>" if d.get("nota") else ""}
{f'<p>Revisión: {e(d["fecha_revision"])}</p>' if d.get("fecha_revision") else ""}
{f'<a href="{e(link)}" target="_blank" rel="noopener noreferrer">Ver condiciones de licencia</a>' if link else ""}</div>'''
def photo_link(a,large=False):
    img=photo(a,large=large)
    return f'<a class="photo-link" href="{path(a)}" aria-label="Abrir ficha {e(a["id"])}">{img}</a>' if photo_allowed(a) and a.get("imagen") else img
def source(a):
    s=safe_url(a.get("fuente"))
    return f'<a class="source" href="{e(s)}" target="_blank" rel="noopener noreferrer">Consultar fuente original ↗</a>' if s else ""
def share(a,small=False):
    wa="https://wa.me/?text="+quote(f"{a['titulo']} · ChileApunta\n{url(a)}",safe="")
    return f'''<div class="share-row"><a class="btn secundario" href="{e(wa)}" target="_blank" rel="noopener noreferrer">Compartir por WhatsApp</a>
<button type="button" class="btn secundario copy hidden" data-share-url="{e(url(a))}">Copiar enlace</button><span class="share-status" aria-live="polite"></span></div>'''
def head(title,description,canonical,prefix="",social=""):
    og=f'<meta property="og:image" content="{BASE}/{social}">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="{e(title)} · Sátira gestual"><meta name="twitter:card" content="summary_large_image">' if social else '<meta name="twitter:card" content="summary">'
    return f'''<!DOCTYPE html>
<html lang="es-CL"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{e(description)}"><meta name="theme-color" content="#142c43">
<title>{e(title)}</title>
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="website"><meta property="og:locale" content="es_CL"><meta property="og:site_name" content="ChileApunta"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{e(canonical)}">
{og}
<meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(description)}">
<link rel="stylesheet" href="{prefix}estilos.css?v=23">
<script src="{prefix}app.js?v=21" defer></script>
</head>'''
def header(prefix=""):
    home=prefix+"index.html" if prefix else "#"
    anchor=lambda a: (prefix+"index.html" if prefix else "")+"#"+a
    return f'''<body><a class="skip" href="#contenido">Saltar al contenido</a><header><div class="bandera"></div>
<div class="wrap masthead"><div><a href="{home}" class="marca">ChileApunta<span>.</span></a><div class="submarca">Archivo Nacional de Apuntología</div><div class="satire-disclaimer">Proyecto satírico independiente · No oficial</div></div>
<nav class="nav" aria-label="Navegación principal"><a href="{anchor("archivo")}">Archivo</a><a href="{anchor("observatorio")}">Observatorio</a><a href="{anchor("glosario")}">Manual</a><a class="nav-aporte" href="{anchor("colabora")}">Envía tu apuntada</a></nav></div></header>'''
def footer():
    return f'''<footer class="footer"><div class="wrap footer-grid"><div><h3>ChileApunta.</h3>
<p>Proyecto ciudadano independiente, satírico y no partidista. No es un organismo del Estado. El Departamento Nacional de Apuntología es ficticio. El humor no constituye una evaluación del desempeño de las autoridades.</p></div><div><a href="{BASE}/#rectificaciones">Política de créditos y rectificaciones</a><p><a href="mailto:{CORREO}">Contacto</a> · © 2026 ChileApunta</p></div></div></footer></body></html>'''
def meta(a):
    return f'<div class="entry-meta"><span>{e(a["id"])}</span><span>{e("Gobierno "+a.get("gobierno",""))}</span></div>'
def person(a):
    prefix="Autoridad asociada: " if a.get("autor_confirmado") is not True else ""
    return f'<p class="entry-person">{e(prefix+a["autoridad"])}</p><p class="entry-role">{e(a.get("cargo"))}</p>'
def record_data(a):
    attrs={"id":a["id"],"data-gobierno":a.get("gobierno"),"data-region":a.get("region"),"data-anio":a.get("anio"),"data-tecnica":a.get("tecnica"),"data-autoridad":a.get("autoridad"),"data-confirmada":"si" if a.get("autor_confirmado") is True else "no","data-registro":int(slug(a).split("-")[-1]),"data-busqueda":" ".join(str(a.get(k,"")) for k in ["id","autoridad","acompanante","cargo","proyecto","gobierno","region","anio","tecnica","titulo","descripcion","analisis","comentario","modalidad","postura","equipamiento","soporte"])}
    return " ".join(f'{k}="{e(v)}"' for k,v in attrs.items())
def card(a):
    state,label=rights_label(a)
    return f'''<article class="entry" {record_data(a)}>
{photo_link(a)}
<div class="photo-credit"><span>{e(a.get("creditos") or "Crédito por confirmar")}</span><span class="rights-tag {state}">{label}</span></div>
<div class="entry-body">{meta(a)}<h3 class="entry-title"><a href="{path(a)}">{e(a["titulo"])}</a></h3>
{person(a)}<p class="entry-role">{e(a.get("region"))} · {e(a.get("fecha"))}</p>
<div class="remate-home"><span class="eyebrow">Análisis satírico</span><p>{e(a.get("comentario"))}</p></div>
<p class="entry-context"><strong>Técnica:</strong> {e(a.get("tecnica"))}<br><strong>Proyecto:</strong> {e(a.get("proyecto"))}</p>
<div class="card-actions"><a class="btn" href="{path(a)}">Ver ficha completa</a><a class="mini-share" href="https://wa.me/?text={quote(a["titulo"]+" · "+url(a),safe="")}" target="_blank" rel="noopener noreferrer" aria-label="Compartir {e(a["id"])} por WhatsApp">Compartir</a></div>
</div></article>'''
def opts(field):
    vals=sorted({str(a[field]) for a in RECORDS if a.get(field)}, key=(lambda x:-int(x)) if field=="anio" else str.casefold)
    return '<option value="">Todos</option>'+''.join(f'<option value="{e(v)}">{e(v)}</option>' for v in vals)
def stat(n,label):
    return f'<div class="stat"><div class="stat-value">{n}</div><div class="stat-label">{label}</div></div>'
def filterlink(field,value,label,confirmed=False):
    return f'<a class="stat-link" href="#archivo" data-filter-field="{field}" data-filter-value="{e(value)}" {"data-confirmed-only=true" if confirmed else ""}>{e(label)}</a>'
def bars(field, records):
    counts=Counter(a.get(field) for a in records if a.get(field))
    if not counts: return '<p class="nota">Aún no hay registros.</p>'
    n=len(records)
    return ''.join(f'''<div class="bar-row"><div class="bar-label">{filterlink(field,label,label)}<strong>{ct}</strong></div><div class="bar-track" aria-hidden="true"><div class="bar-fill" style="width:{ct/n*100:.2f}%"></div></div></div>''' for label,ct in sorted(counts.items(),key=lambda q:(-q[1],q[0].casefold())))
def ranking():
    good=[a for a in RECORDS if a.get("autor_confirmado") is True]
    n=len(good); cs=Counter(a["autoridad"] for a in good); prior=None; pos=0; rows=[]
    for i,(name,ct) in enumerate(sorted(cs.items(),key=lambda q:(-q[1],q[0].casefold())),1):
        if ct!=prior: pos=i
        prior=ct
        rows.append(f'<li><span>{pos}. {filterlink("autoridad",name,name,True)}</span><strong>{ct} {"apuntada" if ct==1 else "apuntadas"}</strong></li>')
    return f'<p class="sample">n = {n} de {len(RECORDS)} registros · Autoría del gesto identificada</p><ol class="ranking">{"".join(rows)}</ol><p class="nota">{len(RECORDS)-n} {"registro excluido" if len(RECORDS)-n==1 else "registros excluidos"} por autoría del gesto no identificada. Los empates comparten puesto.</p>'
def policy():
    return f'''<section id="rectificaciones" class="section"><div class="wrap policy-layout"><div><p class="eyebrow">Criterio editorial</p><h2>Créditos y rectificaciones</h2><p class="section-intro">Reímos del gesto institucional, no evaluamos personas, gobiernos ni el avance de las obras. Diferenciamos antecedentes de análisis satírico y revisamos las atribuciones.</p></div>
<div class="panel"><h3>Uso de fotografías</h3><p>Priorizamos las fotos de licencia compatible o permiso acreditado. Una fuente oficial no equivale a una licencia. Las imágenes con licencia pendiente se muestran excepcionalmente, debidamente identificadas y en revisión. La decisión editorial de incluirlas no equivale a contar con autorización del titular.</p><p>Si eres titular de derechos o detectas un error, envíanos el código del registro, la fuente y el motivo. Revisaremos la solicitud con prioridad y, cuando corresponda, corregiremos o retiraremos la imagen o la ficha mientras se aclara.</p><a class="btn secundario" href="mailto:{CORREO}?subject=Rectificaci%C3%B3n%20o%20retiro%20-%20ChileApunta">Solicitar rectificación o retiro</a></div></div></section>'''
def home():
    n=len(RECORDS); feature=next((a for a in RECORDS if a["id"]==DATA.get("destacada")),RECORDS[0] if RECORDS else None)
    featured='' if not feature else f'''<article class="feature">{photo_link(feature,large=True)}<div class="photo-credit"><span>{e(feature.get("creditos") or "Crédito por confirmar")}</span><span class="rights-tag {rights_label(feature)[0]}">{rights_label(feature)[1]}</span></div><div class="feature-text"><p class="eyebrow">Apuntada destacada · Selección editorial</p><h2>{e(feature["titulo"])}</h2><p>{e(feature["comentario"])}</p><a href="{path(feature)}">Consultar ficha completa →</a></div></article>'''
    controls=''.join(f'<div class="field"><label for="f-{k}">{v}</label><select id="f-{k}" data-field="{k}">{opts(k)}</select></div>' for k,v in [("gobierno","Gobierno"),("region","Región"),("anio","Año"),("tecnica","Técnica"),("autoridad","Autoridad")])
    return head("ChileApunta | Archivo Nacional de Apuntología","Proyecto ciudadano satírico sobre el gesto de apuntar planos, mapas y maquetas.",BASE+"/",social="social/chileapunta.png")+header()+f'''
<main id="contenido"><section class="hero"><div class="wrap hero-layout"><div><p class="eyebrow">Departamento Nacional de Apuntología · Ficción</p><h1>Chile avanza.<br><em>Al menos en el plano.</em></h1>
<p>Estudiamos el noble arte de nuestras autoridades de señalar mapas, planos y maquetas.</p><p class="lema">Todos los gobiernos. Todas las regiones. Todos los planos.</p><a class="btn" href="#archivo">Explorar las apuntadas</a></div>{featured}</div></section>
<section class="section" aria-labelledby="cifras-titulo"><div class="wrap"><h2 id="cifras-titulo">El apuntado nacional en cifras</h2><div class="stats">
{stat(n,"Apuntadas del archivo")}{stat(len(set(a["gobierno"] for a in RECORDS)),"Gobiernos representados")}{stat(len(set(a["region"] for a in RECORDS)),"Regiones registradas")}{stat(len(set(a["tecnica"] for a in RECORDS)),"Técnicas documentadas")}
</div><p class="nota">n = {n} fotografías catalogadas. Muestra editorial no representativa, no mide la frecuencia real de apuntado.</p></div></section>
<section id="archivo" class="section" aria-labelledby="archivo-titulo"><div class="wrap"><h2 id="archivo-titulo">Archivo nacional de apuntadas</h2><p class="section-intro">Fotografías con dato documental, técnica y remate satírico. Abre cada ficha para consultar el análisis completo.</p>
<div id="controles" class="controls hidden"><div class="field field-search"><label for="buscar">Buscar en el archivo</label><input type="search" id="buscar" placeholder="Autoridad, proyecto o técnica…" autocomplete="off"></div><div class="control-end"><button class="btn secundario" id="limpiar" type="button">Limpiar filtros</button></div>{controls}<div class="field"><label for="orden">Orden</label><select id="orden"><option value="registro">Últimos ingresos</option><option value="antiguo">Primeros ingresos</option><option value="anio">Año más reciente</option></select></div><label class="check-field"><input type="checkbox" id="f-confirmada"> Solo ejecutores del gesto identificados</label></div>
<div class="results-meta"><span id="resultado" role="status" aria-live="polite">{n} de {n} registros</span></div>
<div class="gallery" id="resultados">{''.join(card(a) for a in sorted(RECORDS,key=lambda a:int(slug(a).split("-")[-1]),reverse=True))}<div id="sin-resultados" class="empty hidden">No hay apuntadas para esta selección. Prueba con otros filtros.</div></div>
<noscript><p class="nota">El archivo completo está disponible. Activa JavaScript solo si quieres usar búsqueda y filtros.</p></noscript></div></section>
<section id="observatorio" class="section"><div class="wrap"><h2>Observatorio Nacional del Apuntado</h2><p class="section-intro">Muestra de <strong>{n} registros</strong> seleccionados por el archivo; la cobertura por gobierno, año y región es desigual. No se extrapolan conclusiones sobre productividad, desempeño ni frecuencia de apuntado.</p><div class="observatorio">
<div class="panel"><h3>Ranking de apuntadores identificados</h3>{ranking()}</div>
{''.join(f'<div class="panel"><h3>Apuntadas por {name}</h3><p class="sample">n = {n} registros · Selecciona una categoría para ver sus fichas</p>{bars(key,RECORDS)}</div>' for key,name in [("gobierno","gobierno"),("tecnica","técnica"),("region","región")])}
</div></div></section>
<section id="glosario" class="section"><div class="wrap"><p class="eyebrow">Manual de Apuntología Aplicada</p><h2>Glosario apuntológico</h2><p class="section-intro">Clasificación ficticia del gesto cartográfico institucional.</p><dl class="glosario">{''.join(f'<div><dt>{e(t)}</dt><dd>{e(d)}</dd></div>' for t,d in GLOSSARY)}</dl></div></section>
<section id="colabora" class="section"><div class="wrap colabora"><div class="aporte-intro"><h2>Envía tu apuntada</h2><p>¿Encontraste una autoridad apuntando un plano, mapa o maqueta? Ayúdanos a ampliar el archivo nacional.</p><p class="nota">Comparte un enlace público. Si conoces el crédito de la fotografía, puedes incluirlo en el comentario. Revisamos cada aporte antes de publicar.</p></div><div class="aporte-box"><p class="aporte-fallback">¿Problemas para visualizar el formulario? <a href="https://docs.google.com/forms/d/e/1FAIpQLSfsP9CpenvzNfxhitZrSYzbYCEP73l3ji4mblm_2DukSfGaTw/viewform" target="_blank" rel="noopener noreferrer">Abrir formulario directamente.</a></p><iframe class="aporte-frame" src="https://docs.google.com/forms/d/e/1FAIpQLSfsP9CpenvzNfxhitZrSYzbYCEP73l3ji4mblm_2DukSfGaTw/viewform?embedded=true" title="Formulario de aportes de ChileApunta" loading="lazy"></iframe></div></div></section>
{policy()}</main>'''+footer()
def diagram(a):
    if a.get("gesto_no_confirmado") is True:
        return '<p class="nota">Gesto de señalamiento no confirmado; no se representa un vector de apuntado.</p>'
    t=a.get("tecnica","")
    variant=("palma" if "Palma" in t else "vertical" if ("vertical" in t or "descendente" in t) else "jarra" if "cintura" in t else "horizontal" if "horizontal" in t else "generico")
    return f'''<div class="diagram-wrap"><div class="diagram {variant}" aria-hidden="true"><div class="map-plane"></div><div class="gesture-area"></div><div class="gesture-line"></div><div class="gesture-tip"></div></div><div><strong>{e(a.get("tecnica"))}</strong><p class="nota">Esquema conceptual satírico. No es una medición de la fotografía.</p></div></div>'''
def detail(a):
    title=a["titulo"]+" | ChileApunta"; description=a.get("comentario") or a["titulo"]
    parts=[("Técnica",a.get("tecnica")),("Modalidad",a.get("modalidad")),("Soporte",a.get("soporte")),("Postura",a.get("postura")),("Equipamiento",a.get("equipamiento"))]
    date_source=safe_url(a.get("fuente_fecha"))
    report=f'mailto:{CORREO}?subject=Rectificaci%C3%B3n%20{quote(a["id"])}'
    return head(title,description,url(a),"../",f"social/{slug(a)}.png")+header("../")+f'''
<main id="contenido" class="detail-main"><div class="wrap"><a class="back-link" href="../index.html#archivo">← Volver al archivo</a><article class="detail">
<div class="detail-heading">{meta(a)}<h1>{e(a["titulo"])}</h1>{person(a)}
{"<p class='entry-role'>Acompañante: "+e(a["acompanante"])+"</p>" if a.get("acompanante") else ""}
<p class="entry-role">{e(a.get("region"))} · {e(a.get("fecha"))}</p><div class="remate-home"><span class="eyebrow">Análisis satírico</span><p>{e(a["comentario"])}</p></div>{share(a)}</div>
<div class="detail-media">{photo(a,"../",large=True)}<div class="photo-credit"><span>{e(a.get("creditos") or "Crédito por confirmar")}</span><span class="rights-tag {rights_label(a)[0]}">{rights_label(a)[1]}</span></div></div>
<div class="detail-sections"><section class="panel"><h2>Contexto documental</h2><p><strong>Proyecto:</strong> {e(a.get("proyecto"))}</p><p>{e(a.get("descripcion"))}</p>
{"<p class='status'>"+e(a["nota_verificacion"])+"</p>" if a.get("nota_verificacion") else ""}{source(a)}
{f'<a class="source" href="{e(date_source)}" target="_blank" rel="noopener noreferrer">Referencia complementaria de fecha ↗</a>' if date_source else ""}</section>
<section class="panel"><h2>Ficha apuntológica</h2><p class="nota">Clasificación satírica, no científica.</p>{diagram(a)}<dl class="ficha">{''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k,v in parts if v)}</dl></section>
<section class="panel"><h2>Análisis del Departamento</h2><p class="eyebrow">Sátira</p><p>{e(a.get("analisis"))}</p><div class="satira"><p><strong>{e(a.get("comentario"))}</strong></p></div></section>
<section class="panel"><h2>Créditos y licencia</h2>{license_details(a)}{source(a)}<a class="source" href="{report}">Solicitar una rectificación o retiro de este registro</a></section></div></article></div></main>'''+footer()

def render_social():
    """Tarjetas de texto originales: no se replican fotos con licencia pendiente."""
    from PIL import Image, ImageDraw, ImageFont
    system_fonts=Path("/usr/share/fonts/truetype/dejavu")
    def font(sz,bold=False):
        return ImageFont.truetype(str(system_fonts/("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")),sz)
    def wrap(draw,s,f,maxwidth):
        lines=[];line=""
        for w in str(s).split():
            new=(line+" "+w).strip()
            if draw.textlength(new,font=f)<=maxwidth: line=new
            else:
                if line: lines.append(line)
                line=w
        if line: lines.append(line)
        return lines
    def put(draw,lines,x,y,f,fill,spacing):
        for line in lines:
            draw.text((x,y),line,font=f,fill=fill)
            y+=spacing
        return y
    def generate(name,title,subtitle,remate,tag):
        im=Image.new("RGB",(1200,630),"#f5f2eb");d=ImageDraw.Draw(im)
        d.rectangle((0,0,1200,115),fill="#142c43")
        d.rectangle((0,0,400,7),fill="#15568a");d.rectangle((400,0,800,7),fill="white");d.rectangle((800,0,1200,7),fill="#b73536")
        d.text((50,28),"ChileApunta.",font=font(44,True),fill="white")
        d.text((50,82),"ARCHIVO NACIONAL DE APUNTOLOGÍA",font=font(18),fill="#d7e0e8")
        d.text((50,142),tag,font=font(20,True),fill="#a43234")
        for size in range(57,33,-2):
            f=font(size,True);ls=wrap(d,title,f,1100)
            if len(ls)<=2:break
        y=put(d,ls,50,182,f,"#142c43",size+8)
        y+=9
        subsize=27
        fs=font(subsize);sl=wrap(d,subtitle,fs,1100);y=put(d,sl,50,y,fs,"#52616c",35)
        y+=16;d.rectangle((50,y,55,518),fill="#b73536")
        for sz in range(32,21,-1):
            rf=font(sz);rl=wrap(d,remate,rf,1040)
            if y+len(rl)*(sz+8)<=528:break
        put(d,rl,72,y,rf,"#192c3e",sz+8)
        d.rectangle((0,552,1200,630),fill="#142c43")
        d.text((50,574),"SÁTIRA INDEPENDIENTE · NO ES UN ORGANISMO OFICIAL",font=font(19,True),fill="white")
        d.text((50,603),"chileapunta.github.io",font=font(16),fill="#d7e0e8")
        im.save(ROOT/"social"/name,optimize=True)
    (ROOT/"social").mkdir(exist_ok=True)
    generate("chileapunta.png","Chile avanza. Al menos en el plano.","Archivo de la sátira gestual chilena","Todos los gobiernos. Todas las regiones. Todos los planos.","DEPARTAMENTO NACIONAL DE APUNTOLOGÍA · FICCIÓN")
    for a in RECORDS:
        generate(slug(a)+".png",a["titulo"],f'{a["autoridad"]} · {a["anio"]} · {a["tecnica"]}',a["comentario"],a["id"]+" · CLASIFICACIÓN SATÍRICA")

def render_sitemap():
    """Publica las URL canónicas de la portada y del archivo activo."""
    urls = [BASE+"/"] + [url(a) for a in RECORDS]
    entries = "\n".join(f"  <url><loc>{e(u)}</loc></url>" for u in urls)
    (ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+entries+'\n</urlset>\n',encoding="utf-8")
    (ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n",encoding="utf-8")

def main():
    if len({a["id"] for a in RECORDS}) != len(RECORDS): raise ValueError("ID repetido")
    (ROOT/"fichas").mkdir(exist_ok=True)
    (ROOT/"index.html").write_text(home(),encoding="utf-8")
    for a in RECORDS: (ROOT/path(a)).write_text(detail(a),encoding="utf-8")
    render_social()
    render_sitemap()
    print(f"Generados: portada, {len(RECORDS)} fichas y {len(RECORDS)+1} tarjetas sociales.")
if __name__=="__main__":main()


