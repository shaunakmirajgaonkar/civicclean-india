# Run Instructions

```bash
cd CivicClean_India_Production_Hardened
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
python3 -m py_compile app.py
python3 -m streamlit run app.py
```

Open http://localhost:8501.

Clean restart:

```bash
pkill -f "streamlit run" 2>/dev/null || true
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```
