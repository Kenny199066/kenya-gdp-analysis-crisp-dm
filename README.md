# Kenya GDP CRISP-DM project
## Project Setup and Implementation

1. I created a dedicated project directory, `kenya_gdp_project`, to organise the source data, Python scripts and analytical outputs.

2. Using Visual Studio Code as my development environment and Git Bash as my terminal, I configured a Python virtual environment using `uv` to ensure consistent dependency management.

3. I installed the required Python libraries, including Pandas, NumPy, Matplotlib and PDFPlumber, using the following commands:

   `uv venv`

   `uv pip install -r requirements.txt`

4. I sourced the quarterly GDP report from the Kenya National Bureau of Statistics (KNBS) and developed a Python script, `gdp_analysis.py`, to automate data extraction, cleaning, transformation, exploratory analysis and visualisation.

5. I executed the analysis using:

   `uv run --no-project python gdp_analysis.py`

6. I validated the analytical results against the official KNBS statistics and exported the cleaned datasets, sector performance summary and seven economic visualisations to the `outputs` directory.

## Reproducibility

The project uses relative file paths to ensure portability and reproducibility across different computing environments. The Python script is organised into sequential sections following the CRISP-DM methodology, allowing each stage of the analysis to be executed and evaluated independently.

The original KNBS report, cleaned datasets, Python source code and analytical visualisations provide a transparent foundation for further economic research and analysis.
