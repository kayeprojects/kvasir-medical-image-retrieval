"""Visual system for the Kvasir research explorer."""
import streamlit as st

STYLE = """
<style>
:root {
  --paper:#f5f6f8; --ink:#172126; --muted:#5d6a74;
  --line:#dce2e7; --blue:#2458d3; --tint:#edf2ff;
}
html, body, [data-testid="stApp"] {
  font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;
  color:var(--ink); background:var(--paper);
}
[data-testid="stAppViewContainer"] {background:var(--paper)}
.block-container {max-width:1440px; padding:2rem 2.8rem 3rem}
[data-testid="stHeading"] h1,[data-testid="stHeading"] h2,
[data-testid="stHeading"] h3 {font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;
  letter-spacing:-.045em; font-weight:600}
[data-testid="stHeading"] h2 {font-size:1.7rem}
[data-testid="stHeading"] h3 {font-size:1.1rem; letter-spacing:-.02em}
[data-testid="stCaptionContainer"] {color:var(--muted)}
[data-testid="stVerticalBlockBorderWrapper"] {box-shadow:none}
[data-testid="stMetricValue"] {
  font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;
  font-size:2.5rem; font-weight:500; letter-spacing:-.06em;
  font-variant-numeric:tabular-nums;
}
[data-testid="stMetricLabel"] {color:var(--muted);font-size:.85rem}
[data-baseweb="select"] > div {border-radius:7px; background:#f9fafb}
[data-testid="stButton"] button,[data-testid="stDownloadButton"] button,
[data-testid="stLinkButton"] a {border-radius:7px;font-weight:500}
button:focus-visible,a:focus-visible,input:focus-visible {
  outline:3px solid var(--blue)!important; outline-offset:3px;
}
.st-key-controls,.st-key-query,.st-key-scores,.st-key-local-viewer,
.st-key-results-table,.st-key-class-table,.st-key-chart,
.st-key-study,.st-key-measures,.st-key-dimensions,.st-key-limits {
  background:white; border:1px solid var(--line); border-radius:14px;
  padding:1.35rem;
}
.st-key-query {border-top:3px solid var(--ink)}
.st-key-scores {background:var(--tint);border-color:#dbe5ff}
[class*="st-key-match-"] {
  padding:1rem; background:#fff; border:1px solid var(--line);
  border-radius:11px; height:100%;
}
[data-testid="stImage"] img {border-radius:7px}
.st-key-navigation {border-bottom:1px solid var(--line);padding-bottom:1rem;margin-bottom:.5rem}
.st-key-navigation [role="radiogroup"] {gap:.5rem}
.st-key-navigation [role="radiogroup"] label {
  background:#fff;border:1px solid var(--line);border-radius:7px;
  padding:.5rem 1rem!important;
}
.st-key-navigation [role="radiogroup"] label:has(input:checked) {
  border-color:var(--blue);background:var(--tint);color:var(--blue);
}
.research-header {display:grid;grid-template-columns:1fr auto;gap:2rem;
  align-items:end;padding:1.1rem 0 2rem}
.research-name {font-size:.95rem;font-weight:600;margin:0 0 1.5rem}
.research-name span {font-weight:400;color:var(--muted);margin-left:.65rem}
.research-header h1 {font-size:clamp(2.8rem,5.5vw,5.3rem);line-height:1;
  font-weight:500;letter-spacing:-.065em;margin:0;max-width:900px}
.research-header p {font-size:1rem;line-height:1.65;max-width:640px;
  color:var(--muted);margin:1.2rem 0 0}
.corpus {display:grid;grid-template-columns:1fr 1fr;gap:1.5rem;
  border-left:1px solid var(--line);padding:0 0 .3rem 2rem;min-width:205px}
.corpus strong {display:block;font-size:2.5rem;letter-spacing:-.06em;
  font-weight:500;font-variant-numeric:tabular-nums}
.corpus span {font-size:.8rem;color:var(--muted)}
.rank-score {display:flex;justify-content:space-between;align-items:baseline;
  gap:.5rem;margin:.2rem 0 .6rem;font-variant-numeric:tabular-nums}
.rank-score strong {font-size:1.6rem;font-weight:500;letter-spacing:-.04em}
.rank-score span {font-size:.85rem;color:var(--muted)}
.match-status {font-size:.75rem;display:inline-block;border-radius:4px;padding:.2rem .45rem}
.match-status.yes {color:#17584c;background:#e9f4ef}
.match-status.no {color:#774b1c;background:#faf0e2}
.method-label {color:var(--blue);font-size:.8rem;font-weight:600;margin:0 0 .5rem}
@media(max-width:900px){
  .block-container{padding:1.5rem 1rem}
  .research-header{grid-template-columns:1fr}
  .corpus{border-left:0;border-top:1px solid var(--line);padding:1rem 0 0;max-width:320px}
  [data-testid="stMetricValue"]{font-size:2rem}
}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
"""


def header():
    st.markdown(STYLE, unsafe_allow_html=True)
    st.markdown("""
    <header class="research-header">
      <div>
        <div class="research-name">Kvasir <span>Research explorer / v1</span></div>
        <h1>Endoscopic<br>image retrieval.</h1>
        <p>Compare colour descriptors and frozen deep features.
        Inspect the ranking, measure relevance, and explore five retrieval scenarios.</p>
      </div>
      <div class="corpus">
        <div><strong>4,000</strong><span>Endoscopic images</span></div>
        <div><strong>8</strong><span>Image classes</span></div>
        <div><strong>800</strong><span>Query images</span></div>
        <div><strong>3,200</strong><span>Gallery images</span></div>
      </div>
    </header>
    """, unsafe_allow_html=True)
