param([int]$Port = 8502)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Test-Path ".venv")) {
  python -m venv .venv
  .\.venv\Scripts\python.exe -m pip install -r requirements.txt
}
if (-not (Test-Path "data\kerja_mismatch.db")) {
  .\.venv\Scripts\python.exe scripts\prepare_db.py
}
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.port $Port
