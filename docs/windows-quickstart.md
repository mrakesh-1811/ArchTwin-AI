# Run ArchTwin AI on Windows

Use **PowerShell**, **Git for Windows**, and **64-bit Python 3.13**. You do not need Blender to view the exported floor models; it is only needed to regenerate them.

## Set up and start the dashboard

Check that `git --version` and `py -3.13 --version` work in a new PowerShell window. Then run:

```powershell
git clone https://github.com/mrakesh-1811/ArchTwin-AI.git
Set-Location .\ArchTwin-AI
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If you already cloned the repository, open PowerShell in `ArchTwin-AI` and start at `py -3.13`. Calling the virtual environment’s Python directly avoids `Activate.ps1`; no PowerShell execution policy changes are needed. If `py` is missing but `python --version` shows Python 3.13, use `python -m venv .venv` instead.

Open the **Local URL** printed by Streamlit (usually `http://localhost:8501`). In the sidebar, choose **Floor Explorer** and select a floor to check that its 3D model loads. The browser needs internet access to load the 3D viewer script. Press **Ctrl+C** in PowerShell to stop the server.

## Troubleshoot

- **Port in use:** Run `.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8502` and open the new Local URL.
- **Dependencies fail or Streamlit is missing:** Check `.\.venv\Scripts\python.exe --version`, then rerun the install command from the folder containing `requirements.txt`. Do not install `streamlit-model-viewer`; ArchTwin loads the viewer in the browser.

Run `.\.venv\Scripts\python.exe test_archtwin.py` to validate the repository. The command writes `reports/project_validation.json`.
