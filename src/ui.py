"""Editorial presentation for the retrieval explorer."""
import base64
from html import escape
import streamlit as st

STYLE = """
<style>
:root {
  --paper:PAPER; --ink:INK; --muted:MUTED; --line:LINE; --accent:ACCENT; --surface:SURFACE;
  --st-background-color:var(--paper); --st-text-color:var(--ink);
  --st-secondary-background-color:var(--surface); --st-primary-color:var(--accent);
}
[data-testid="stApp"],[data-testid="stMain"],[data-testid="stHeader"] {
  background:var(--paper);color:var(--ink);
}
[data-testid="stMain"],[role="dialog"] {font-family:Inter,"Helvetica Neue",Arial,sans-serif}
.block-container {max-width:1480px;padding:3.6rem clamp(1rem,4vw,4.6rem) 3rem}
.lab-top {display:flex;align-items:center;gap:.65rem;min-height:38px;font-size:1.06rem;
  font-family:Inter,"Helvetica Neue",Arial,sans-serif;
  font-weight:800;letter-spacing:-.045em;color:var(--ink)}
.lab-top i {display:block;width:19px;height:19px;background:var(--accent);
  clip-path:polygon(0 0,44% 0,44% 56%,100% 56%,100% 100%,0 100%)}
.lab-top b {color:var(--accent);margin:0 .18em}
.st-key-mast {border-bottom:1px solid var(--ink);padding-bottom:.35rem}
.st-key-mast [role=radiogroup] {gap:1.25rem;justify-content:center}
.st-key-mast [role=radiogroup] label {border-bottom:2px solid transparent;padding:.48rem 0 .35rem!important}
.st-key-mast [data-testid="stRadioOption"]>div>div:first-child:not([data-testid]),
.st-key-mast [role=radiogroup] label>div:first-child:not(:has(p)) {position:absolute;opacity:0}
.st-key-mast [role=radiogroup] label:has(input:checked) {border-color:var(--accent)}
.st-key-mast [role=radiogroup] label:has(input:checked) p {color:var(--accent);font-weight:700}
.st-key-mast label:focus-within,button:focus-visible,a:focus-visible {outline:2px solid var(--accent)!important;outline-offset:3px}
.st-key-theme-switch {display:flex;justify-content:flex-end;align-items:center}
.st-key-theme-switch [data-testid="stCheckbox"] label {display:flex;align-items:center;cursor:pointer}
.st-key-theme-switch [data-testid="stCheckbox"] label>div:first-of-type {
  position:relative;width:68px;height:34px;border:1px solid var(--line);
  border-radius:999px;background:var(--surface);transition:background .18s ease,border-color .18s ease}
.st-key-theme-switch [data-testid="stCheckbox"] label>div:first-of-type::before,
.st-key-theme-switch [data-testid="stCheckbox"] label>div:first-of-type::after {
  position:absolute;top:6px;z-index:1;font:20px/20px Arial,sans-serif;pointer-events:none}
.st-key-theme-switch [data-testid="stCheckbox"] label>div:first-of-type::before {
  content:"☀";left:8px;color:#d18a19}
.st-key-theme-switch [data-testid="stCheckbox"] label>div:first-of-type::after {
  content:"☾";right:9px;color:#7890c8}
.st-key-theme-switch [data-testid="stCheckbox"] label>div:first-of-type>div {
  position:absolute;top:3px;left:3px;width:26px;height:26px;border-radius:50%;
  background:var(--paper);border:1px solid var(--line);box-shadow:none;
  transform:none;transition:transform .18s ease}
.st-key-theme-switch [data-testid="stCheckbox"] label:has(input:checked)>div:first-of-type {
  background:var(--surface);border-color:var(--accent)}
.st-key-theme-switch [data-testid="stCheckbox"] label:has(input:checked)>div:first-of-type>div {
  transform:translateX(34px)}
.st-key-theme-switch [data-testid="stCheckbox"] label:focus-within>div:first-of-type {
  outline:2px solid var(--accent);outline-offset:3px}
.lab-heading {display:flex;align-items:baseline;justify-content:space-between;gap:1rem;flex-wrap:wrap;
  border-bottom:1px solid var(--line);padding:.8rem 0 .85rem}
.lab-heading h1 {font-family:Inter,"Helvetica Neue",Arial,sans-serif!important;font-weight:650!important;letter-spacing:-.06em;
  font-size:clamp(1.85rem,2.8vw,2.5rem)!important;line-height:1.06;padding:0;color:var(--ink)}
.lab-context,.lab-small,.lab-id,.lab-score,.lab-rank {font-family:ui-monospace,Consolas,monospace;
  font-size:.76rem;font-variant-numeric:tabular-nums}
.lab-context,.lab-small {color:var(--muted)}
.lab-context {text-transform:uppercase;letter-spacing:.06em}
.lab-section {display:flex;align-items:baseline;justify-content:space-between;margin:.65rem 0 .45rem;gap:.6rem}
.lab-section h2 {font-family:inherit!important;letter-spacing:-.035em;font-size:1.22rem!important;
  font-weight:650!important;padding:0;color:var(--ink)}
.st-key-queryrail {border-right:1px solid var(--line);padding-right:clamp(12px,1.8vw,32px)}
.lab-photo {position:relative;margin:0;background:#101112;overflow:hidden;border-radius:2px}
.lab-photo img {display:block;width:100%;aspect-ratio:1.58;object-fit:contain}
.lab-photo .missing {aspect-ratio:1.58;display:grid;place-items:center;color:#fff;font-size:.85rem}
.lab-rank {position:absolute;left:.5rem;top:.5rem;color:white;background:#161616;padding:.16rem .36rem}
.lab-jump {display:none}
.lab-meta {display:flex;align-items:center;justify-content:space-between;gap:.2rem;margin-top:.4rem;
  padding-top:.35rem;border-top:2px solid var(--accent);color:var(--ink)}
.lab-id {font-weight:700}.lab-score {color:var(--muted)}
.lab-label {color:var(--ink);font-size:.93rem;margin:.14rem 0 0;font-weight:550}
.lab-tile {margin:0}.lab-tile img {transition:filter .16s ease}
.lab-tile:hover img {filter:brightness(1.06)}
.lab-metrics {display:grid;grid-template-columns:repeat(3,1fr);gap:.35rem;border-block:1px solid var(--line);padding:.65rem 0}
.lab-metrics span,.lab-metrics strong {display:block}
.lab-metrics strong {font-size:clamp(.95rem,1.5vw,1.45rem);font-weight:550;letter-spacing:-.04em;color:var(--ink)}
[data-testid="stHeading"] :is(h2,h3){color:var(--ink);letter-spacing:-.035em}
[data-testid="stApp"] [data-testid="stCaptionContainer"] p,
[role="dialog"] [data-testid="stCaptionContainer"] p {color:var(--muted)}
[data-testid="stMain"] [data-testid="stMarkdownContainer"],
[data-testid="stMain"] [data-testid="stWidgetLabel"] p,
[role="dialog"] .lab-label,[role="dialog"] button {color:var(--ink)}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] a {color:var(--accent)}
.st-key-matches {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.4rem 1rem}
.st-key-matches>* {min-width:0}
.st-key-queryrail [role="group"],[data-testid="stSelectbox"] [role="group"] {
  background:var(--surface);color:var(--ink);border-color:var(--line);border-radius:3px}
[data-testid="stSelectbox"] :is(input,button),[data-testid="stButton"] button p,
[data-testid="stDownloadButton"] button p {color:inherit}
[role="listbox"],[role="option"] {background:var(--surface);color:var(--ink)}
[role="option"][data-focused], [role="option"][aria-selected="true"] {outline:1px solid var(--accent);outline-offset:-2px}
[data-baseweb="select"] > div,[data-testid="stDownloadButton"] button,
[data-testid="stButton"] button,[data-testid="stLinkButton"] a,[role="dialog"] {
  background:var(--surface);color:var(--ink);border-color:var(--line);border-radius:3px}
[data-baseweb="select"] svg {fill:var(--muted)}
[data-baseweb="popover"] [role="listbox"],[data-baseweb="popover"] li {background:var(--surface);color:var(--ink)}
[data-baseweb="popover"] li:hover,[data-baseweb="popover"] li[aria-selected=true] {outline:1px solid var(--accent)}
[class*="st-key-tile_"] {gap:.15rem}
[class*="st-key-tile_"] button {min-height:30px;background:transparent;border:0;padding:0;color:var(--accent);font-size:.8rem}
[class*="st-key-tile_"] button:hover {color:var(--accent);text-decoration:underline}
[class*="st-key-tile_"] button p {font-size:.79rem}
.st-key-matches [data-testid="stButton"] button p {color:var(--accent);letter-spacing:.01em}
@media(max-width:800px){
 .st-key-queryrail{border-right:0;padding-right:0}
 .st-key-mast [role=radiogroup]{justify-content:flex-start;gap:.9rem}
 .st-key-mast [data-testid="stHorizontalBlock"]{gap:.35rem}
 .lab-heading {padding:.45rem 0}.block-container{padding-top:3.7rem}
}
@media(max-width:680px){
 .lab-jump{display:inline-block;margin:.25rem 0 .5rem;color:var(--accent);font-size:.85rem}
 #ranked-gallery{scroll-margin-top:4rem}
 .st-key-matches{grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem .65rem}
 .lab-meta{align-items:flex-start;flex-direction:column}
 .lab-label{font-size:.78rem}.lab-rank{top:.2rem;left:.2rem}
 .lab-score,.lab-id{font-size:.68rem}
}
@media(prefers-reduced-motion:reduce){.lab-tile img{transition:none}}
</style>
"""


def header():
    with st.container(key="mast"):
        logo, links, appearance = st.columns([1.25, 2, .7], vertical_alignment="center")
        logo.markdown('<div class="lab-top"><i aria-hidden="true"></i><span>KVASIR <b>/</b> IMAGE LAB</span></div>',
                      unsafe_allow_html=True)
        page = links.radio("Navigation", ["Retrieval", "Evaluation", "Methodology"],
                           horizontal=True, label_visibility="collapsed")
        with appearance.container(key="theme-switch"):
            dark = st.toggle("Dark mode", key="dark", label_visibility="collapsed")
    colors = (("#18191B", "#F5F3EE", "#BBB9B4", "#515357", "#91A4FF", "#25272A")
              if dark else ("#F5F3EE", "#121212", "#54544F", "#C8C7BF", "#254BFF", "#FDFCF8"))
    style = STYLE
    for token, value in zip(("PAPER", "INK", "MUTED", "LINE", "ACCENT", "SURFACE"), colors):
        style = style.replace(token, value)
    st.markdown(style, unsafe_allow_html=True)
    title = {"Retrieval": "Visual retrieval", "Evaluation": "Retrieval evaluation",
             "Methodology": "Study methodology"}[page]
    st.markdown(f'<div class="lab-heading"><h1>{title}</h1>'
                '<span class="lab-context">Kvasir v1 &nbsp;/&nbsp; 4,000 images</span></div>',
                unsafe_allow_html=True)
    return page


def section(title, detail):
    st.markdown(f'<div class="lab-section"><h2>{escape(title)}</h2>'
                f'<span class="lab-small">{escape(detail)}</span></div>', unsafe_allow_html=True)


def tile(image, index, label, rank=None, cosine=None):
    name = escape(label)
    alt = f'{name}, Kvasir image {index:04d}'
    if image:
        data = base64.b64encode(image).decode("ascii")
        photo = f'<img alt="{alt}" src="data:image/jpeg;base64,{data}">'
    else:
        photo = '<span class="missing">Preview unavailable</span>'
    badge = f'<span class="lab-rank">#{rank:02d}</span>' if rank is not None else ""
    score = f'{cosine:.4f} cosine' if cosine is not None else 'Query'
    st.markdown(f'<div class="lab-tile"><figure class="lab-photo">{photo}{badge}</figure>'
                f'<div class="lab-meta"><span class="lab-id">ID {index:04d}</span>'
                f'<span class="lab-score">{score}</span></div><p class="lab-label">{name}</p></div>',
                unsafe_allow_html=True)
