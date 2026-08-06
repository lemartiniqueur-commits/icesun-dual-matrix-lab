# IceSun Dual Matrix Lab

**IceSun Rocket × RITE** — agent lab pour transformer la matrice en runtime vivant.

Cas pilote : **Éminence Solaire (Martinique)** × piste **Nature Credits** (Verra Nature Framework).

## Mix A×B×C

| Couche | Contenu |
|--------|--------|
| **A — Ship** | Core Python + agents + dashboard HTML déployable |
| **B — Terrain** | 16,2 kWc + 30 kWh, autonomie MQ, crédits biodiversité |
| **C — Matrice** | 8 axes IceSun + 4 axes RITE + Ka + plug-ins (Gearshift, Égaliseur, Sliders) |

## Quick start

```bash
pip install -r requirements.txt
python run_case.py                 # CLI sur le cas Éminence
streamlit run app.py               # dashboard interactif
```

Ouvre aussi `web/index.html` (statique, zéro backend) pour le dashboard navigateur.

## Architecture

```
dual_matrix/
  core.py              # scores RITE (géométrique) + IceSun (harmonique) + Ka
  plugins.py           # Gearshift, Equalizer, Sliders, KaMirror
  coordinator.py       # switch Auto / RITE / IceSun / Hybrid
agents/
  market.py            # signal marché énergie / premium / crédits
  resources.py         # soleil MQ, stockage, fioul évité
  nature_credits.py    # scout Nature Framework (Qha proxy)
cases/
  eminence_mq.json     # inputs terrain
web/
  index.html           # UI statique (Vercel-ready)
run_case.py
app.py                 # Streamlit
```

## Matrice

**RITE** (vitesse business) : Resources · Intensity · Transformation · Efficiency  
**IceSun** (profondeur) : Conversion · Ressources · Marché · Intensité · Coûts · Ba · Vitalité · Relation  
**Ka** (1–100) : boost vitalité / émergence

## Repo

https://github.com/lemartiniqueur-commits/icesun-dual-matrix-lab

*Lab vivant — pas un slide deck.*
