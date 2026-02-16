import pandas as pd
from dosage_calculator import PediatricDosageCalculator
from medications_data import create_medications_database, get_age_norms
from visualization import plot_age_weight_norms, plot_dosage_comparison, plot_dosage_by_age
from test_data import run_tests


def print_dosage_info(result: dict):
    print("\n" + "=" * 70)
    print("PARACETAMOL DOSAGE CALCULATION RESULT")
    print("=" * 70)
    print(f"Child weight: {result['weight_kg']} kg")
    if result['age_years'] is not None:
        print(f"Child age: {result['age_years']} years")
    else:
        print("Child age: not specified")
    print(f"\n📊 Single dose: {result['single_dose_mg']} mg")
    print(f"📊 Daily maximum dose: {result['daily_max_mg']} mg")
    print(f"📊 Dose per kg: {result['dose_per_kg']} mg/kg")
    
    if result['warnings']:
        print("\n⚠️  WARNINGS:")
        for warning in result['warnings']:
            print(f"   {warning}")
    else:
        print("\n✅ No warnings")
    
    print("=" * 70)


def interactive_mode(calculator: PediatricDosageCalculator):
    print("\n" + "=" * 70)
    print("INTERACTIVE DOSAGE CALCULATION MODE")
    print("=" * 70)
    
    while True:
        try:
            print("\nEnter child's data:")
            weight_input = input("Weight (kg): ").strip()
            
            if not weight_input:
                print("Weight cannot be empty!")
                continue
            
            weight_kg = float(weight_input)
            
            age_input = input("Age (years, optional): ").strip()
            age_years = float(age_input) if age_input else None
            
            result = calculator.calculate_paracetamol_dose(weight_kg, age_years)
            print_dosage_info(result)
            
            create_plot = input("\nCreate dosage comparison chart? (y/n): ").strip().lower()
            if create_plot == 'y' and age_years is not None:
                plot_dosage_comparison(weight_kg, age_years)
                print("Chart displayed in separate window.")
            
            continue_input = input("\nContinue calculations? (y/n): ").strip().lower()
            if continue_input != 'y':
                break
        
        except ValueError as e:
            print(f"Input error: {str(e)}")
        except KeyboardInterrupt:
            print("\n\nProgram interrupted by user.")
            break
        except Exception as e:
            print(f"Error: {str(e)}")


def main():
    print("=" * 70)
    print("PEDIATRIC DOSAGE CALCULATOR")
    print("=" * 70)
    print("\nProgram for calculating paracetamol dosages for children")
    print("based on weight and age.\n")
    
    medications_df = create_medications_database()
    age_norms_df = get_age_norms()
    
    calculator = PediatricDosageCalculator(medications_df)
    
    print("Select mode:")
    print("1. Interactive dosage calculation")
    print("2. Run test data")
    print("3. Create age norms charts")
    print("4. Exit")
    
    choice = input("\nYour choice (1-4): ").strip()
    
    if choice == '1':
        interactive_mode(calculator)
    
    elif choice == '2':
        results_df = run_tests(calculator)
        
        results_path = 'test_results.csv'
        results_df.to_csv(results_path, index=False, encoding='utf-8-sig')
        print(f"\nTest results saved to {results_path}")
        
        print("\n" + "=" * 70)
        print("TEST SUMMARY STATISTICS")
        print("=" * 70)
        print(f"Total tests: {len(results_df)}")
        print(f"Successful: {len(results_df[results_df['status'] == 'OK'])}")
        print(f"With errors: {len(results_df[results_df['status'] != 'OK'])}")
        print(f"With warnings: {len(results_df[results_df['warnings_count'] > 0])}")
    
    elif choice == '3':
        print("\nCreating charts...")
        
        plot_age_weight_norms(age_norms_df, 'age_weight_norms.png')
        print("Age-weight norms chart saved to age_weight_norms.png")
        
        plot_dosage_by_age(age_norms_df, 'dosage_by_age.png')
        print("Dosage by age chart saved to dosage_by_age.png")
        
        print("\nCharts created successfully!")
    
    elif choice == '4':
        print("Goodbye!")
        return
    
    else:
        print("Invalid choice!")


if __name__ == "__main__":
    main()

