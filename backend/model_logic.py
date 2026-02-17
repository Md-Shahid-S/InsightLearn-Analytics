from sklearn.neighbors import KNeighborsClassifier
import pandas as pd
import numpy as np

def predict_risk(student_data):
    # student_data is a list of dicts from our API
    df = pd.DataFrame(student_data)
    
    # Feature Engineering: Normalized Score/Time ratio
    # High score + Low time = Topper
    # Low score + Low time = Rusher (At-Risk)
    # Low score + High time = Struggler (At-Risk)
    
    # Mock Training: In a real scenario, you'd load a .pkl file
    # Here, we classify based on the 'Personas' we seeded
    conditions = [
        (df['avg_score'] >= 80),
        (df['avg_score'] < 50) & (df['avg_time'] < 20),
        (df['avg_score'] < 50) & (df['avg_time'] >= 20)
    ]
    choices = ['Stable', 'High Risk (Rusher)', 'High Risk (Struggler)']
    df['risk_level'] = np.select(conditions, choices, default='Average')
    
    return df.to_dict(orient="records")
