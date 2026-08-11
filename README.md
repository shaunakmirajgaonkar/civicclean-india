# CivicClean India

## India Public Toilet Safety & Cleanliness Mapper

**Government-ready local civic sanitation platform**

CivicClean is a local-first civic sanitation intelligence dashboard for public
toilet registration, operational scoring, visual inspection evidence, citizen
reports, field verification and audit-oriented facility management.

### Core capabilities

- Government/ULB-oriented dashboard
- Public toilet registry
- Facility score constrained to **20–100**
- Verification Center
- Pending / Verified / Rejected / Expired states
- Inspector identity and audit remarks
- Verification expiry management
- Local OpenCV image inspection
- Brightness, contrast, sharpness, entropy, dark/overexposed regions,
  stain-like regions and edge-density signals
- SQLite local storage
- Plotly analytics
- Sample inspection images
- No external API dependency for the local workflow

### Score governance

The facility score combines operational factors including cleanliness, safety,
usability, water, lighting, accessibility, soap/supplies and maintenance.

The image evidence score is separate from the facility score. An image is
inspection evidence; it is not by itself a certified hygiene or safety
inspection.

### Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
python3 -m py_compile app.py
python3 -m streamlit run app.py
```

Open `http://localhost:8501`.

### Suggested GitHub repository

**Repository name:** `civicclean-india`

**Description:** `Local-first India public toilet safety, cleanliness, verification and civic sanitation intelligence platform built with Python, Streamlit, OpenCV, Plotly and SQLite.`

### Deployment note

This is a local prototype/pilot. A true multi-user government deployment should
add authenticated access, server-side role authorization, PostgreSQL/PostGIS,
HTTPS, secure evidence storage, centralized audit logging, backups, monitoring,
official facility identifiers and formal inspection SOPs.

CivicClean is not an official Government of India or municipal corporation
system unless separately adopted and operated by the relevant authority.

## Author

**Shaunak Mirajgaonkar**
