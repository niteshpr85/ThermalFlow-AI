# ThermalFlow AI Assessment

ThermalFlow AI is a thermal engineering assessment project that combines physics-based heat sink modeling with machine learning surrogates. The goal is to generate a dataset from parameter sweeps, train predictive models for thermal resistance and junction temperature, and illustrate how AI can speed design decisions.

## Workspace Deliverables
- `heat_sink_assessment_v1.ipynb` — Jupyter notebook with heat sink model, parameter sweep, dataset generation, ML surrogate modeling, evaluation, and sensitivity analysis.
- `heat_sink_assessment.py` — Standalone Python script to generate the dataset, train surrogate models, and save metrics.
- `heat_sink_dataset.csv` — Generated heat sink parameter sweep dataset.
- `assessment_summary.md` — Summary report with assumptions, results, limitations, and improvement opportunities.
- `assessment_responses.md` — Written responses for agentic AI, workflow AI, AI features, and motivation/ownership.
- `assessment_runner.py` — Additional script used during notebook development for dataset/model generation and PDF inspection.
  <img width="1397" height="453" alt="Screenshot 2026-07-02 233448" src="https://github.com/user-attachments/assets/c95b3da6-e971-4426-bb78-7537f8c007b6" />
<img width="1172" height="643" alt="Screenshot 2026-07-02 233435" src="https://github.com/user-attachments/assets/af05591d-5c21-44a1-a3b4-61d7dae8b4c5" />


## Running the Notebook
1. Open `heat_sink_assessment_v1.ipynb` in Jupyter or VS Code.
2. Run the notebook cells in order.
3. The notebook generates `heat_sink_dataset.csv` and includes evaluation outputs for:
   - `R_total_C_per_W`
   - `T_junction_C`
   - MAE, RMSE, and R² metrics for Random Forest and Gradient Boosting.

## Running the Standalone Script
From the assessment folder, use one of the following options.

### Option 1: Run with Python directly
```bash
python heat_sink_assessment.py
```

### Option 2: Run with the provided Windows batch file
```powershell
run.bat
```

This will:
- Generate `heat_sink_dataset.csv`
- Save `model_metrics.csv`
- Save `correlation_matrix.csv`

## Notes
- The model uses a simplified forced convection heat transfer correlation and fixed thermal geometry assumptions.
- The dataset spans:
  - `TDP`: 30 W to 250 W
  - `air_velocity_m_s`: 0.5 m/s to 15 m/s
  - `k_tim_W_mK`: 1 to 12 W/m·K
- Surrogate models were trained using Random Forest and Gradient Boosting regression.
- The notebook includes sensitivity analysis and a final summary of findings.

## GitHub Repository
- `https://github.com/niteshpr85/ThermalFlow-AI.git`

## Files for Review
- `assessment_summary.md` — concise summary of assumptions, results, and future improvements.
- `assessment_responses.md` — written responses for the AI workflow and product questions.
