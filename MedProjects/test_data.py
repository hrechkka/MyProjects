import pandas as pd
from typing import List, Dict


def create_test_cases() -> List[Dict]:
    test_cases = [
        {'weight_kg': 10.0, 'age_years': 1.0, 'description': 'Child 1 year, weight 10 kg'},
        {'weight_kg': 15.5, 'age_years': 3.0, 'description': 'Child 3 years, weight 15.5 kg'},
        {'weight_kg': 20.0, 'age_years': 5.0, 'description': 'Child 5 years, weight 20 kg'},
        {'weight_kg': 30.0, 'age_years': 8.0, 'description': 'Child 8 years, weight 30 kg'},
        {'weight_kg': 45.0, 'age_years': 12.0, 'description': 'Child 12 years, weight 45 kg'},
        {'weight_kg': 55.0, 'age_years': 15.0, 'description': 'Teenager 15 years, weight 55 kg'},
        {'weight_kg': 5.0, 'age_years': 0.5, 'description': 'Infant 6 months, weight 5 kg'},
        {'weight_kg': 70.0, 'age_years': 16.0, 'description': 'Teenager 16 years, weight 70 kg'},
        {'weight_kg': 12.0, 'age_years': None, 'description': 'Weight 12 kg, age not specified'},
        {'weight_kg': 25.0, 'age_years': None, 'description': 'Weight 25 kg, age not specified'},
    ]
    
    return test_cases


def create_error_test_cases() -> List[Dict]:
    error_cases = [
        {'weight_kg': -5.0, 'age_years': 5.0, 'expected_error': ValueError, 
         'description': 'Negative weight'},
        {'weight_kg': 0.0, 'age_years': 3.0, 'expected_error': ValueError, 
         'description': 'Zero weight'},
        {'weight_kg': 10.0, 'age_years': -2.0, 'expected_error': ValueError, 
         'description': 'Negative age'},
        {'weight_kg': 150.0, 'age_years': 10.0, 'expected_error': None, 
         'description': 'Very high weight (should warn)'},
        {'weight_kg': 3.0, 'age_years': 20.0, 'expected_error': None, 
         'description': 'Adult age with child weight (should warn)'},
    ]
    
    return error_cases


def run_tests(calculator) -> pd.DataFrame:
    test_cases = create_test_cases()
    results = []
    
    print("=" * 70)
    print("DOSAGE CALCULATION TESTING")
    print("=" * 70)
    
    for i, test_case in enumerate(test_cases, 1):
        try:
            result = calculator.calculate_paracetamol_dose(
                test_case['weight_kg'], 
                test_case['age_years']
            )
            
            results.append({
                'test_num': i,
                'description': test_case['description'],
                'weight_kg': test_case['weight_kg'],
                'age_years': test_case['age_years'],
                'single_dose_mg': result['single_dose_mg'],
                'daily_max_mg': result['daily_max_mg'],
                'dose_per_kg': result['dose_per_kg'],
                'warnings_count': len(result['warnings']),
                'status': 'OK'
            })
            
            print(f"\nTest {i}: {test_case['description']}")
            print(f"  Single dose: {result['single_dose_mg']} mg")
            print(f"  Daily maximum: {result['daily_max_mg']} mg")
            if result['warnings']:
                for warning in result['warnings']:
                    print(f"  {warning}")
        
        except Exception as e:
            results.append({
                'test_num': i,
                'description': test_case['description'],
                'weight_kg': test_case['weight_kg'],
                'age_years': test_case['age_years'],
                'single_dose_mg': None,
                'daily_max_mg': None,
                'dose_per_kg': None,
                'warnings_count': 0,
                'status': f'ERROR: {str(e)}'
            })
            print(f"\nTest {i}: {test_case['description']}")
            print(f"  ERROR: {str(e)}")
    
    print("\n" + "=" * 70)
    print("ERROR HANDLING TESTING")
    print("=" * 70)
    
    error_cases = create_error_test_cases()
    for i, error_case in enumerate(error_cases, 1):
        try:
            result = calculator.calculate_paracetamol_dose(
                error_case['weight_kg'], 
                error_case['age_years']
            )
            
            if error_case['expected_error'] is None:
                print(f"\nError test {i}: {error_case['description']}")
                print(f"  Status: OK (warnings received)")
                if result['warnings']:
                    for warning in result['warnings']:
                        print(f"  {warning}")
            else:
                print(f"\nError test {i}: {error_case['description']}")
                print(f"  ERROR: Expected {error_case['expected_error'].__name__}, but calculation succeeded")
        
        except Exception as e:
            if isinstance(e, error_case['expected_error']):
                print(f"\nError test {i}: {error_case['description']}")
                print(f"  Status: OK (expected error received: {type(e).__name__})")
            else:
                print(f"\nError test {i}: {error_case['description']}")
                print(f"  ERROR: Unexpected error: {type(e).__name__}: {str(e)}")
    
    return pd.DataFrame(results)

