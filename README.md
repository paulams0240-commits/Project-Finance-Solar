# Cesar Solar PV | Investment & Financial Planning
Independent portfolio project by Paula Montañez. Hypothetical 50 MWac asset in Colombia.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
## Deploy
Upload all files in this folder (including .streamlit/config.toml) to a new GitHub repository. In Streamlit Community Cloud select the repository, main branch and app.py. Do not upload third-party reference models or private files.

The application reads cached values from the included original workbook. The three sliders implement independent sensitivity calculations, not a complete dynamic financial model. If changing Excel assumptions, recalculate and save the workbook in Excel before replacing the file. The app uses fixed workbook cell positions; keep the structure unchanged or update model.py. Dates and context refer to this case's December 2026 snapshot. Review the workbook and source links before public release.
