import pandas as pd


def create_medications_database() -> pd.DataFrame:
    medications_data = {
        'name': [
            'Paracetamol',
            'Ibuprofen',
            'Amoxicillin',
            'Azithromycin',
            'Ceftriaxone'
        ],
        'single_dose_per_kg': [12.5, 10.0, 20.0, 10.0, 50.0],
        'daily_max_per_kg': [75.0, 30.0, 50.0, 10.0, 100.0],
        'unit': ['mg', 'mg', 'mg', 'mg', 'mg'],
        'indication': [
            'Antipyretic, analgesic',
            'Antipyretic, anti-inflammatory',
            'Broad-spectrum antibiotic',
            'Macrolide antibiotic',
            'Cephalosporin antibiotic'
        ],
        'min_age_months': [1, 3, 0, 6, 0]
    }
    
    return pd.DataFrame(medications_data)


def get_age_norms() -> pd.DataFrame:
    age_norms_data = {
        'age_months': [0, 3, 6, 9, 12, 18, 24, 36, 48, 60, 72, 84, 96, 108, 120, 132, 144, 156, 168, 180, 192, 204, 216],
        'age_years': [0, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18],
        'weight_kg_min': [2.5, 4.5, 6.0, 7.0, 8.0, 9.5, 10.5, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0, 28.0, 30.0, 32.0, 35.0, 38.0, 42.0, 45.0, 48.0],
        'weight_kg_avg': [3.5, 5.5, 7.5, 9.0, 10.0, 11.5, 12.5, 14.5, 16.5, 18.5, 20.5, 22.5, 25.0, 27.5, 30.0, 32.5, 35.0, 38.0, 42.0, 46.0, 50.0, 54.0, 58.0],
        'weight_kg_max': [4.5, 6.5, 9.0, 11.0, 12.0, 13.5, 14.5, 17.0, 19.0, 21.0, 23.0, 25.0, 28.0, 31.0, 34.0, 37.0, 40.0, 44.0, 49.0, 54.0, 58.0, 62.0, 66.0]
    }
    
    return pd.DataFrame(age_norms_data)

