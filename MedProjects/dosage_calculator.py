import pandas as pd
from typing import Dict, Optional


class PediatricDosageCalculator:
    def __init__(self, medications_df: pd.DataFrame):
        self.medications = medications_df
    
    def calculate_paracetamol_dose(
        self, 
        weight_kg: float, 
        age_years: Optional[float] = None
    ) -> Dict[str, any]:
        warnings = []
        
        if weight_kg <= 0:
            raise ValueError("Weight must be positive")
        
        if weight_kg > 100:
            warnings.append("⚠️  Weight exceeds 100 kg. Please verify the data.")
        
        if age_years is not None:
            if age_years < 0:
                raise ValueError("Age cannot be negative")
            if age_years > 18:
                warnings.append("⚠️  Age exceeds 18 years. Use adult dosages.")
        
        single_dose_per_kg = 12.5
        single_dose_mg = round(weight_kg * single_dose_per_kg)
        
        if single_dose_mg < 100:
            single_dose_mg = round(single_dose_mg / 50) * 50
        else:
            single_dose_mg = round(single_dose_mg / 100) * 100
        
        daily_max_per_kg = 75
        daily_max_mg = round(weight_kg * daily_max_per_kg)
        
        if age_years is not None and age_years >= 12:
            daily_max_mg = min(daily_max_mg, 4000)
        
        if single_dose_mg > daily_max_mg:
            warnings.append(
                f"🚨 ERROR: Single dose ({single_dose_mg} mg) exceeds daily maximum ({daily_max_mg} mg)!"
            )
        
        if single_dose_mg < 50:
            warnings.append("⚠️  Single dose is very low. Please verify weight.")
        
        return {
            'single_dose_mg': single_dose_mg,
            'daily_max_mg': daily_max_mg,
            'warnings': warnings,
            'age_years': age_years,
            'weight_kg': weight_kg,
            'dose_per_kg': round(single_dose_per_kg, 1)
        }
    
    def get_medication_info(self, medication_name: str) -> Optional[Dict]:
        medication_name_lower = medication_name.lower()
        matches = self.medications[
            self.medications['name'].str.lower() == medication_name_lower
        ]
        
        if not matches.empty:
            return matches.iloc[0].to_dict()
        return None

