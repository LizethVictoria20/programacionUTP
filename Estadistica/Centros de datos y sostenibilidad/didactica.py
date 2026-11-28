"""Sistema de diseño y componentes didácticos de la aplicación."""
import html
import re
import streamlit as st

PALETA = ['#0E7C86', '#1F4E79', '#D98A1F', '#6D4AAE', '#C0392B', '#2F855A']

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root{--navy:#0B2545;--blue:#1F4E79;--teal:#0E7C86;--ink:#1F2A37;--muted:#5B6B7B;--line:#E3E8EE;--bg:#F6F8FB}
html,body,[class*="css"],.stApp{font-family:'Inter','Segoe UI',system-ui,sans-serif;color:var(--ink)}
.stApp{background:var(--bg)}
#MainMenu,footer{visibility:hidden}
.block-container{padding-top:1.6rem;padding-bottom:3rem;max-width:1180px}
h1,h2,h3,h4{font-family:'Inter',sans-serif;color:var(--navy);letter-spacing:-.01em}
h2{font-size:1.65rem;font-weight:700;margin-top:.6rem}
h3{font-size:1.2rem;font-weight:650}

/* Encabezado */
.hero{background:linear-gradient(120deg,#0B2545 0%,#13406B 55%,#0E7C86 100%);border-radius:16px;padding:28px 34px;margin-bottom:18px;color:#fff;box-shadow:0 6px 20px rgba(11,37,69,.18)}
.hero .tag{display:inline-block;font-size:.72rem;font-weight:600;letter-spacing:.12em;text-transform:uppercase;background:rgba(255,255,255,.14);padding:4px 12px;border-radius:999px;margin-bottom:12px}
.hero h1{color:#fff;font-size:2.05rem;font-weight:800;margin:0 0 6px;padding:0;line-height:1.15}
.hero p{margin:0;font-size:1.02rem;color:#CFE3EE;font-weight:400}

/* Barra lateral */
[data-testid="stSidebar"]{background:#fff;border-right:1px solid var(--line)}
[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3{font-size:.8rem;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);font-weight:700}

/* Métricas */
[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 18px;box-shadow:0 1px 2px rgba(16,24,40,.05)}
[data-testid="stMetricLabel"] p{color:var(--muted);font-size:.8rem;font-weight:600;text-transform:uppercase;letter-spacing:.04em}
[data-testid="stMetricValue"]{color:var(--navy);font-weight:700}

/* Elementos nativos */
[data-testid="stExpander"]{background:#fff;border:1px solid var(--line);border-radius:12px;box-shadow:0 1px 2px rgba(16,24,40,.04)}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:10px;overflow:hidden}
.stTabs [data-baseweb="tab-list"]{gap:6px;border-bottom:1px solid var(--line)}
.stTabs [data-baseweb="tab"]{font-weight:600;padding:8px 14px}
.stButton>button,.stDownloadButton>button{border-radius:10px;font-weight:600;padding:.5rem 1.1rem;transition:all .15s}
.stButton>button:hover,.stDownloadButton>button:hover{box-shadow:0 3px 10px rgba(14,124,134,.25)}
[data-testid="stAlert"]{border-radius:12px}

/* Tarjetas didácticas */
.card{background:#fff;border:1px solid var(--line);border-left:4px solid var(--c);border-radius:12px;padding:16px 22px 16px;margin:10px 0 16px;box-shadow:0 1px 3px rgba(16,24,40,.06)}
.card.idea{background:linear-gradient(180deg,#fff 0%,#F2FAFA 100%)}
.card-h{display:flex;align-items:center;gap:10px;margin-bottom:6px}
.card-h .ico{display:inline-flex;align-items:center;justify-content:center;width:28px;height:28px;border-radius:8px;color:var(--c);background:color-mix(in srgb,var(--c) 12%,white)}
.card-h .ico svg{width:16px;height:16px}
.card-h .lbl{font-size:.72rem;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:var(--c)}
.card .t{font-size:1.1rem;font-weight:650;color:var(--navy);margin:2px 0 4px;line-height:1.35}
.card .a{color:#3B4A5A;font-size:.95rem;line-height:1.6}
.card .a p{margin:5px 0}
.card .a ol,.card .a ul{margin:6px 0 0;padding-left:22px}
.card .a li{margin:3px 0}
.card.lectura{background:#F3FAF6}.card.cuidado{background:#FFFAF0}.card.error{background:#FEF5F4}

/* Ruta de fases */
.ruta{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 14px}
.ruta span{display:inline-flex;align-items:center;gap:7px;background:#fff;border:1px solid var(--line);border-radius:999px;padding:4px 12px 4px 5px;font-size:.78rem;color:var(--muted);font-weight:500}
.ruta span i{font-style:normal;display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;border-radius:50%;background:#EEF2F6;color:var(--muted);font-size:.7rem;font-weight:700}
.ruta span.done{color:var(--blue)}.ruta span.done i{background:#DCEBF3;color:var(--blue)}
.ruta span.on{background:var(--teal);border-color:var(--teal);color:#fff;font-weight:700}.ruta span.on i{background:#fff;color:var(--teal)}
</style>
"""

_I = {
    'help': '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>',
    'file': '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>',
    'list': '<path d="m3 17 2 2 4-4"/><path d="m3 7 2 2 4-4"/><path d="M13 6h8"/><path d="M13 12h8"/><path d="M13 18h8"/>',
    'sigma': '<path d="M18 7V4H6l6 8-6 8h12v-3"/>',
    'calc': '<rect width="16" height="20" x="4" y="2" rx="2"/><line x1="8" x2="16" y1="6" y2="6"/><path d="M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01M16 18h.01"/>',
    'check': '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    'alert': '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    'x': '<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>',
    'bulb': '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
    'book': '<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
}
# clase, color, icono, etiqueta
_K = {
    'idea': ('#0E7C86', 'help', 'La pregunta de esta fase'),
    'desc': ('#1F4E79', 'file', '¿De qué se trata esta fase?'),
    'hacer': ('#2563A8', 'list', '¿Qué vamos a hacer?'),
    'formula': ('#6D4AAE', 'sigma', 'La fórmula, letra por letra'),
    'ejemplo': ('#B7791F', 'calc', 'Ejemplo con tus datos'),
    'concluir': ('#2F855A', 'check', 'Qué concluir'),
    'error': ('#C0392B', 'x', 'Error común'),
    'tip': ('#0E7C86', 'bulb', 'Consejos'),
    'lectura': ('#2F855A', 'book', 'Cómo leerlo'),
    'cuidado': ('#B7791F', 'alert', 'Precaución'),
}


def _h(t):
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(str(t), quote=False))


def _lista(items, tag='ul'):
    return f'<{tag}>' + ''.join(f'<li>{_h(i)}</li>' for i in items) + f'</{tag}>'


def _card(kind, titulo, cuerpo):
    color, icono, etiqueta = _K[kind]
    svg = f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{_I[icono]}</svg>'
    t = f'<div class="t">{_h(titulo)}</div>' if titulo else ''
    st.markdown(f'<div class="card {kind}" style="--c:{color}"><div class="card-h"><span class="ico">{svg}</span><span class="lbl">{etiqueta}</span></div>{t}<div class="a">{cuerpo}</div></div>', unsafe_allow_html=True)


def estilo():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(titulo, subtitulo, etiqueta):
    st.markdown(f'<div class="hero"><span class="tag">{html.escape(etiqueta)}</span><h1>{html.escape(titulo)}</h1><p>{html.escape(subtitulo)}</p></div>', unsafe_allow_html=True)


def idea(pregunta, frase):
    _card('idea', pregunta, _h(frase))


def descripcion(que_es, que_busca, en_proyecto):
    _card('desc', None, f'<p><b>Qué es:</b> {_h(que_es)}</p><p><b>Qué busca encontrar:</b> {_h(que_busca)}</p><p><b>En nuestro proyecto:</b> {_h(en_proyecto)}</p>')


def hacer(items, titulo='Tres pasos y listo'):
    _card('hacer', titulo, _lista(items, 'ol'))


def formula(latex, partes, titulo='Cada letra tiene un significado'):
    st.latex(latex)
    _card('formula', titulo, _lista([f'**{k}** = {v}' for k, v in partes.items()]))


def ejemplo(titulo, lineas):
    _card('ejemplo', titulo, _lista(lineas, 'ol'))


def concluir(texto):
    _card('concluir', None, _h(texto))


def error_comun(texto):
    _card('error', None, _h(texto))


def consejos(titulo, items):
    _card('tip', titulo, _lista(items))


def lectura(texto):
    _card('lectura', None, _h(texto))


def cuidado(texto):
    _card('cuidado', None, _h(texto))


def fuerza(r):
    a = abs(r)
    return 'muy fuerte' if a >= .9 else 'fuerte' if a >= .8 else 'moderada' if a >= .5 else 'débil'


def ruta(pos):
    nombres = ['Datos', 'Muestreo', 'Descriptiva', 'Inferencia', 'Regresión', 'Diagnóstico', 'Escenarios', 'Probabilidades', 'Conclusiones']
    chips = ''.join(f'<span class="{"on" if i == pos else "done" if i < pos else ""}"><i>{i+1}</i>{n}</span>' for i, n in enumerate(nombres))
    st.markdown(f'<div class="ruta">{chips}</div>', unsafe_allow_html=True)


def glosario():
    with st.expander('Glosario rápido', icon=':material/menu_book:'):
        for k, v in {
            'CF': 'Factor que compara la escasez de agua de un lugar con el promedio de EE. UU. (1 = promedio, 100 = escasez máxima).',
            'Población (N)': 'Todos los centros de datos válidos de la base.',
            'Muestra (n)': 'Un subconjunto elegido al azar para analizar.',
            'Error estándar': 'Cuánto cambia la media de una muestra a otra.',
            'Intervalo de confianza': 'Rango razonable donde está la media real.',
            'r de Pearson': 'De −1 a 1: qué tan alineados están dos indicadores.',
            'R²': 'Porcentaje de la variación de Y que explica la recta.',
            'p-value': 'Si es menor a 0,05, la relación no parece casualidad.',
            'Residuo': 'Real − predicho: lo que la recta no logra explicar.',
            'S_YX': 'Tamaño típico de los residuos.'}.items():
            st.markdown(f'**{k}:** {v}')


def checklist(items):
    marcados = [st.checkbox(t, key=f'chk_{i}') for i, t in enumerate(items)]
    st.progress(sum(marcados) / len(items), text=f'{sum(marcados)} de {len(items)} requisitos listos')