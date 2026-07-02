import os
import json

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

# Heat sink model parameters
A_total = 0.02  # total heat sink area m^2 (assumed)
L_die = 0.02  # die length m
W_die = 0.02  # die width m
R_jc = 0.5  # junction-to-case thermal resistance °C/W (assumed)
t_tim = 0.0005  # TIM thickness m
T_ambient = 25.0  # ambient temperature °C


def compute_heat_sink_performance(TDP, velocity, k_tim, A_total=A_total,
                                  L_die=L_die, W_die=W_die, R_jc=R_jc,
                                  t_tim=t_tim, T_ambient=T_ambient):
    nu = 15.68e-6  # kinematic viscosity of air at approx 25°C, m^2/s
    Pr = 0.71  # Prandtl number of air at ambient conditions
    L_char = 0.05  # characteristic length of heat sink fins, m
    Re = velocity * L_char / nu

    if Re < 1e4:
        Nu = 0.664 * Re**0.5 * Pr**(1/3)
    else:
        Nu = 0.037 * Re**0.8 * Pr**(1/3)

    k_air = 0.026  # thermal conductivity of air W/m.K
    h = Nu * k_air / L_char

    A_die = L_die * W_die
    R_tim = t_tim / (k_tim * A_die)
    R_conv = 1.0 / (h * A_total)
    R_hs = R_conv + R_tim
    R_total = R_jc + R_hs
    T_j = T_ambient + TDP * R_total

    return {
        'TDP_W': TDP,
        'air_velocity_m_s': velocity,
        'k_tim_W_mK': k_tim,
        'Re': Re,
        'Nu': Nu,
        'h_W_m2K': h,
        'R_tim_C_per_W': R_tim,
        'R_conv_C_per_W': R_conv,
        'R_hs_C_per_W': R_hs,
        'R_total_C_per_W': R_total,
        'T_junction_C': T_j,
    }


def evaluate_model(y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = mean_squared_error(y_true, y_pred, squared=False)
    r2 = r2_score(y_true, y_pred)
    return mae, rmse, r2


def load_pdfs():
    pdf_data = {}
    if PyPDF2 is None:
        return {'error': 'PyPDF2 not installed'}
    for fname in ['1. ET_Assessment_AI_26.pdf', '2. Thermal_Reference.pdf']:
        if not os.path.exists(fname):
            pdf_data[fname] = 'missing'
            continue
        with open(fname, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            text = []
            for i, page in enumerate(reader.pages[:2]):
                page_text = page.extract_text() or ''
                text.append(page_text[:600])
            pdf_data[fname] = {
                'pages': len(reader.pages),
                'sample': text,
            }
    return pdf_data


def main():
    TDP_range = np.linspace(30, 250, 12)
    velocity_range = np.linspace(0.5, 15.0, 12)
    k_tim_range = np.linspace(1.0, 12.0, 12)

    rows = []
    for TDP in TDP_range:
        for v in velocity_range:
            for k_tim in k_tim_range:
                rows.append(compute_heat_sink_performance(TDP, v, k_tim))

    df = pd.DataFrame(rows)
    csv_path = 'heat_sink_dataset.csv'
    df.to_csv(csv_path, index=False)

    X = df[['TDP_W', 'air_velocity_m_s', 'k_tim_W_mK']]
    y_R = df['R_total_C_per_W']
    y_T = df['T_junction_C']

    X_train, X_test, yR_train, yR_test, yT_train, yT_test = train_test_split(
        X, y_R, y_T, test_size=0.2, random_state=42)

    models = {
        'RandomForest_R': RandomForestRegressor(n_estimators=150, random_state=42),
        'GradientBoosting_R': GradientBoostingRegressor(n_estimators=150, learning_rate=0.1, random_state=42),
        'RandomForest_T': RandomForestRegressor(n_estimators=150, random_state=42),
        'GradientBoosting_T': GradientBoostingRegressor(n_estimators=150, learning_rate=0.1, random_state=42),
    }

    models['RandomForest_R'].fit(X_train, yR_train)
    models['GradientBoosting_R'].fit(X_train, yR_train)
    models['RandomForest_T'].fit(X_train, yT_train)
    models['GradientBoosting_T'].fit(X_train, yT_train)

    predictions = {
        'RandomForest_R': models['RandomForest_R'].predict(X_test),
        'GradientBoosting_R': models['GradientBoosting_R'].predict(X_test),
        'RandomForest_T': models['RandomForest_T'].predict(X_test),
        'GradientBoosting_T': models['GradientBoosting_T'].predict(X_test),
    }

    metrics_R = {
        'RandomForest': evaluate_model(yR_test, predictions['RandomForest_R']),
        'GradientBoosting': evaluate_model(yR_test, predictions['GradientBoosting_R']),
    }
    metrics_T = {
        'RandomForest': evaluate_model(yT_test, predictions['RandomForest_T']),
        'GradientBoosting': evaluate_model(yT_test, predictions['GradientBoosting_T']),
    }

    results = [
        {'Model': 'RandomForest_R', 'Target': 'R_total', 'MAE': metrics_R['RandomForest'][0], 'RMSE': metrics_R['RandomForest'][1], 'R2': metrics_R['RandomForest'][2]},
        {'Model': 'GradientBoosting_R', 'Target': 'R_total', 'MAE': metrics_R['GradientBoosting'][0], 'RMSE': metrics_R['GradientBoosting'][1], 'R2': metrics_R['GradientBoosting'][2]},
        {'Model': 'RandomForest_T', 'Target': 'T_junction', 'MAE': metrics_T['RandomForest'][0], 'RMSE': metrics_T['RandomForest'][1], 'R2': metrics_T['RandomForest'][2]},
        {'Model': 'GradientBoosting_T', 'Target': 'T_junction', 'MAE': metrics_T['GradientBoosting'][0], 'RMSE': metrics_T['GradientBoosting'][1], 'R2': metrics_T['GradientBoosting'][2]},
    ]
    results_df = pd.DataFrame(results)

    corr = df[['TDP_W', 'air_velocity_m_s', 'k_tim_W_mK', 'R_total_C_per_W', 'T_junction_C']].corr()

    output = {
        'csv_path': csv_path,
        'results': results_df.to_dict(orient='records'),
        'correlation': corr.to_dict(),
        'pdf_data': load_pdfs(),
    }
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
