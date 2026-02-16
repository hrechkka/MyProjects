import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from typing import Optional


def plot_age_weight_norms(age_norms_df: pd.DataFrame, save_path: Optional[str] = None):
    fig, ax = plt.subplots(figsize=(12, 7))
    
    ages = age_norms_df['age_years']
    
    ax.fill_between(ages, 
                    age_norms_df['weight_kg_min'], 
                    age_norms_df['weight_kg_max'],
                    alpha=0.3, color='lightblue', label='Normal weight range')
    
    ax.plot(ages, age_norms_df['weight_kg_avg'], 
           'b-', linewidth=2, marker='o', markersize=4, label='Average weight')
    
    ax.set_xlabel('Age (years)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Weight (kg)', fontsize=12, fontweight='bold')
    ax.set_title('Age-Weight Norms for Children', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=10)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Chart saved to {save_path}")
    
    return fig


def plot_dosage_comparison(weight_kg: float, age_years: float, save_path: Optional[str] = None):
    weights = np.arange(5, min(weight_kg * 2, 70), 1)
    
    single_doses = weights * 12.5
    daily_maxes = weights * 75
    
    if age_years >= 12:
        daily_maxes = np.minimum(daily_maxes, 4000)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    ax1.plot(weights, single_doses, 'g-', linewidth=2, label='Single dose')
    ax1.axvline(x=weight_kg, color='r', linestyle='--', linewidth=2, label=f'Child weight: {weight_kg} kg')
    ax1.axhline(y=weight_kg * 12.5, color='r', linestyle='--', linewidth=1, alpha=0.5)
    ax1.set_xlabel('Weight (kg)', fontsize=11, fontweight='bold')
    ax1.set_ylabel('Dose (mg)', fontsize=11, fontweight='bold')
    ax1.set_title('Paracetamol Single Dose', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    
    ax2.plot(weights, daily_maxes, 'b-', linewidth=2, label='Daily maximum dose')
    ax2.axvline(x=weight_kg, color='r', linestyle='--', linewidth=2, label=f'Child weight: {weight_kg} kg')
    ax2.axhline(y=min(weight_kg * 75, 4000 if age_years >= 12 else weight_kg * 75), 
               color='r', linestyle='--', linewidth=1, alpha=0.5)
    ax2.set_xlabel('Weight (kg)', fontsize=11, fontweight='bold')
    ax2.set_ylabel('Dose (mg)', fontsize=11, fontweight='bold')
    ax2.set_title('Paracetamol Daily Maximum Dose', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Chart saved to {save_path}")
    
    return fig


def plot_dosage_by_age(age_norms_df: pd.DataFrame, save_path: Optional[str] = None):
    fig, ax = plt.subplots(figsize=(12, 7))
    
    ages = age_norms_df['age_years']
    avg_weights = age_norms_df['weight_kg_avg']
    
    single_doses = avg_weights * 12.5
    daily_maxes = avg_weights * 75
    
    daily_maxes = np.minimum(daily_maxes, 4000)
    
    ax.plot(ages, single_doses, 'g-', linewidth=2, marker='o', markersize=5, 
           label='Single dose (average)')
    ax.plot(ages, daily_maxes, 'b-', linewidth=2, marker='s', markersize=5, 
           label='Daily maximum dose (average)')
    
    ax.set_xlabel('Age (years)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Dose (mg)', fontsize=12, fontweight='bold')
    ax.set_title('Recommended Paracetamol Dosages by Age\n(for average weight)', 
                fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=10)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Chart saved to {save_path}")
    
    return fig

