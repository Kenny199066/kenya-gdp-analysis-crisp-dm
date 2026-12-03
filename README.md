# Kenya GDP CRISP-DM project
1. Extract the ZIP into Documents (do not run inside the ZIP).
2. In VS Code select File > Open Folder and select kenya_gdp_project.
3. Open Terminal > New Terminal; choose Git Bash.
4. Run `uv venv`, then `uv pip install -r requirements.txt`.
5. Run `uv run --no-project python gdp_analysis.py` (or activate with `source .venv/Scripts/activate` on Windows and run `python gdp_analysis.py`).
6. Open outputs for three cleaned CSVs, the sector summary and seven PNG charts.
The PDF is included. The script uses paths relative to itself. For interactive cells, install the Python and Jupyter VS Code extensions and install ipykernel in the same environment; select that interpreter.
