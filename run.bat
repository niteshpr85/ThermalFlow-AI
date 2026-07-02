@echo off
setlocal

if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)

python heat_sink_assessment.py

echo.
echo Execution complete. Generated files:
echo - heat_sink_dataset.csv
echo - model_metrics.csv
echo - correlation_matrix.csv

echo.
pause
