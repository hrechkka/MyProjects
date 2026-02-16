# Pediatric Dosage Calculator

A program for calculating paracetamol dosages for children based on weight and age.

## Description

This project helps pediatricians calculate correct medication dosages for children. The program uses standard pediatric formulas based on child's weight.

## Features

- ✅ Single dose calculation (10-15 mg/kg)
- ✅ Daily maximum dose calculation (60-90 mg/kg)
- ✅ Overdose warnings
- ✅ Age-weight norms visualization
- ✅ Dosage visualization by weight and age
- ✅ Test data set for calculation verification
- ✅ Error handling (negative weight, invalid data)

## Installation

1. Ensure Python 3.7 or higher is installed (check with `python3 --version`)

2. Install dependencies using one of these methods:

**Option A: Using the installation script (recommended):**
```bash
chmod +x install_dependencies.sh
./install_dependencies.sh
```

**Option B: Manual installation:**
```bash
python3 -m pip install --break-system-packages pandas matplotlib numpy
```

Or if that doesn't work:
```bash
pip3 install pandas matplotlib numpy
```

## Usage

**In Terminal:**
```bash
python3 main.py
```

**Or use the run script:**
```bash
./run.sh
```

**In VS Code:**
1. Open `main.py`
2. Press F5 or click the Run button
3. Make sure Python 3 interpreter is selected (should be `/opt/homebrew/bin/python3`)

The program offers the following modes:

1. **Interactive dosage calculation** - enter child's data and get recommendations
2. **Run test data** - verify calculations on various examples
3. **Create age norms charts** - visualize normal weight and dosage indicators
4. **Exit**

## Project Structure

- `main.py` - main program file
- `dosage_calculator.py` - dosage calculation class
- `medications_data.py` - medications database and age norms
- `visualization.py` - chart generation module
- `test_data.py` - test data and testing functions
- `requirements.txt` - project dependencies

## Calculation Formulas

### Paracetamol

- **Single dose**: 12.5 mg/kg body weight (average between 10-15 mg/kg)
- **Daily maximum dose**: 75 mg/kg body weight (average between 60-90 mg/kg)
- **Limit**: for children over 12 years, maximum daily dose should not exceed 4 g (4000 mg)

## Usage Examples

### Example 1: Child 5 years old, weight 20 kg

```
Child weight: 20 kg
Child age: 5 years

Single dose: 250 mg
Daily maximum dose: 1500 mg
Dose per kg: 12.5 mg/kg
```

### Example 2: Teenager 15 years old, weight 55 kg

```
Child weight: 55 kg
Child age: 15 years

Single dose: 700 mg
Daily maximum dose: 4000 mg (limit for children over 12 years)
Dose per kg: 12.5 mg/kg
```

## Visualization

The program can create the following charts:

1. **Age-weight norms** - shows normal weight range for each age
2. **Dosages by age** - shows recommended dosages for average weight at each age
3. **Dosage comparison** - visualization of single and daily doses by weight

## Testing

The program includes a test data set with various ages and weights:

- Normal cases (different ages and weights)
- Edge cases (infants, teenagers)
- Error cases (negative weight, zero weight)

Test results are saved to `test_results.csv`.

## Important Notes

⚠️ **WARNING**: This program is for educational purposes only and does not replace professional medical consultation. Always consult a doctor before using medications.

## License

This project is created for educational purposes.
