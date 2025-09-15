from flask import Flask, jsonify, request
from flask import abort, render_template
from flask_bootstrap import Bootstrap

# DEBUG: Add debugging information before imports
import os
import sys

print("=== DEBUGGING IMPORT ISSUES ===")
print("Current working directory:", os.getcwd())
print("Python path:")
for path in sys.path:
    print(f"  {path}")

print("\nContents of current directory:")
for item in os.listdir('.'):
    print(f"  {item}")

print("\nLooking for gail directory...")
if os.path.exists('./gail'):
    print("✓ gail directory found at ./gail")
    print("Contents of gail directory:")
    for item in os.listdir('./gail'):
        print(f"  {item}")
    
    # Check if __init__.py exists
    if os.path.exists('./gail/__init__.py'):
        print("✓ __init__.py found in gail directory")
    else:
        print("✗ __init__.py NOT found in gail directory")
        
    # Check for the specific files we need
    if os.path.exists('./gail/gail.py'):
        print("✓ gail.py found")
    else:
        print("✗ gail.py NOT found")
        
    if os.path.exists('./gail/gail_api.py'):
        print("✓ gail_api.py found")
    else:
        print("✗ gail_api.py NOT found")
        
else:
    print("✗ gail directory NOT found at ./gail")
    
# Also check absolute path
if os.path.exists('/app/gail'):
    print("✓ gail directory found at /app/gail")
    print("Contents of /app/gail directory:")
    for item in os.listdir('/app/gail'):
        print(f"  {item}")
else:
    print("✗ gail directory NOT found at /app/gail")

print("=== END DEBUGGING INFO ===\n")

# Try different import approaches
print("=== TESTING IMPORTS ===")

try:
    print("Attempting: import gail.gail_api as gail_api")
    import gail.gail_api as gail_api
    print("✓ SUCCESS: gail.gail_api imported successfully")
except ImportError as e:
    print(f"✗ FAILED: {e}")
    
    # Try alternative approach
    try:
        print("Attempting: sys.path.insert approach")
        gail_path = os.path.join(os.path.dirname(__file__), 'gail')
        if gail_path not in sys.path:
            sys.path.insert(0, gail_path)
        import gail_api
        print("✓ SUCCESS: gail_api imported with sys.path.insert")
    except ImportError as e2:
        print(f"✗ FAILED: {e2}")
        
        # Try direct file import
        try:
            print("Attempting: direct file path import")
            import importlib.util
            spec = importlib.util.spec_from_file_location("gail_api", "./gail/gail_api.py")
            gail_api = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(gail_api)
            print("✓ SUCCESS: gail_api imported directly from file")
        except Exception as e3:
            print(f"✗ FAILED: {e3}")
            print("All import attempts failed!")
            gail_api = None

try:
    print("Attempting: from gail.gail import GailRiskCalculator")
    from gail.gail import GailRiskCalculator
    print("✓ SUCCESS: GailRiskCalculator imported successfully")
except ImportError as e:
    print(f"✗ FAILED: {e}")
    
    # Try alternative approach
    try:
        print("Attempting: GailRiskCalculator with sys.path.insert")
        if 'gail' not in sys.modules:
            gail_path = os.path.join(os.path.dirname(__file__), 'gail')
            if gail_path not in sys.path:
                sys.path.insert(0, gail_path)
        import gail
        from gail import GailRiskCalculator
        print("✓ SUCCESS: GailRiskCalculator imported with sys.path.insert")
    except ImportError as e2:
        print(f"✗ FAILED: {e2}")
        
        # Try direct file import
        try:
            print("Attempting: GailRiskCalculator direct file path import")
            import importlib.util
            spec = importlib.util.spec_from_file_location("gail", "./gail/gail.py")
            gail_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(gail_module)
            GailRiskCalculator = gail_module.GailRiskCalculator
            print("✓ SUCCESS: GailRiskCalculator imported directly from file")
        except Exception as e3:
            print(f"✗ FAILED: {e3}")
            print("All GailRiskCalculator import attempts failed!")
            GailRiskCalculator = None

import numpy as np
from RiskAssessment import BasicRiskAssessment as assessment

print("=== END TESTING IMPORTS ===\n")

app = Flask(__name__)
Bootstrap(app)


def get_calculator(calculator_name):
    if calculator_name.lower() == "gail":
        if gail_api is not None:
            return gail_api.GailAPI()
        else:
            print("ERROR: gail_api is None, cannot create GailAPI instance")
            return None
    return None

@app.route('/')
def index():
    return "VisExcell Calculators"

@app.route('/api/v2.0/<calculator>', methods=['POST'])
def doGailCalcv2(calculator):
    calc = get_calculator(calculator)
    if calc is None:
        abort(501)  # Not Implemented
    if not request.json: # TODO add more validation
        abort(400)
    else:
        # gailapi = gail_api.GailAPI()
        calculation = calc.run(request.json)
        if calculation["code"] != 200:
            # abort(calculation["code"])
            # print "Errors were found in input!"
            return jsonify(calculation)
        else:
            return jsonify(calculation)

@app.route('/api/v2.0/<calculator>/json', methods=['GET'])
def getFieldDescrptionsJson(calculator):
    calc = get_calculator(calculator)
    if calc is None:
        abort(501)  # Not Implemented
    # gailapi = gail_api.GailAPI()
    return jsonify(calc.get_input_fields_json())


@app.route('/api/v2.0/<calculator>', methods=['GET'])
def getFieldDescrptions(calculator):
    calc = get_calculator(calculator)
    if calc is None:
        abort(501)  # Not Implemented
    # gailapi = gail_api.GailAPI()
    return render_template("api_doc.html", name=calc.get_name(), version="2.0", apidef=calc.get_input_fields_json())

@app.route('/api/v1.0/gail', methods=['POST'])
def doGailCalc():
    """
    {
     "age":48,
     "num_biopsy":2,
     "menarch_age":2,
     "live_birth_age":3,
     "ever_had_biopsy":1,
     "first_deg_relatives":2,
     "ihyp":1,
     "race":1
    }
    """
    if not request.json: # TODO add more validation
        abort(400)
    else:
        # print request.json
        if GailRiskCalculator is None:
            return jsonify({"error": "GailRiskCalculator not available due to import issues"}), 500
            
        calc = GailRiskCalculator()
        calc.Initialize()  # TODO: look into moving this into the instantion of the object

        # TODO: move the rhyp and age indicator logic into the gail calculator, all it's logic should live in there.
        age_indicator = 0 if request.json['age'] < 50 else 1
        rhyp = np.float64(1.0)
        if request.json['ever_had_biopsy'] == 1:
            if request.json['ihyp'] == 0:
                rhyp = np.float64(0.93)
            elif request.json['ihyp'] == 1:
                rhyp = float(1.82)

        fiveYearABS = calc.CalculateAbsoluteRisk(request.json['age'],
                                                 request.json['age'] + 5,
                                                 age_indicator,
                                                 request.json['num_biopsy'],
                                                 request.json['menarch_age'],
                                                 request.json['live_birth_age'],
                                                 request.json['ever_had_biopsy'],
                                                 request.json['first_deg_relatives'],
                                                 request.json['ihyp'],
                                                 rhyp,
                                                 request.json['race'])
        fiveYearAVE = calc.CalculateAeverageRisk(request.json['age'],
                                                 request.json['age'] + 5,
                                                 age_indicator,
                                                 request.json['num_biopsy'],
                                                 request.json['menarch_age'],
                                                 request.json['live_birth_age'],
                                                 request.json['ever_had_biopsy'],
                                                 request.json['first_deg_relatives'],
                                                 request.json['ihyp'],
                                                 rhyp,
                                                 request.json['race'])
        lifetimeABS = calc.CalculateAbsoluteRisk(request.json['age'],
                                                 90,
                                                 age_indicator,
                                                 request.json['num_biopsy'],
                                                 request.json['menarch_age'],
                                                 request.json['live_birth_age'],
                                                 request.json['ever_had_biopsy'],
                                                 request.json['first_deg_relatives'],
                                                 request.json['ihyp'],
                                                 rhyp,
                                                 request.json['race'])
        lifetimeAve = calc.CalculateAeverageRisk(request.json['age'],
                                                 90,
                                                 age_indicator,
                                                 request.json['num_biopsy'],
                                                 request.json['menarch_age'],
                                                 request.json['live_birth_age'],
                                                 request.json['ever_had_biopsy'],
                                                 request.json['first_deg_relatives'],
                                                 request.json['ihyp'],
                                                 rhyp,
                                                 request.json['race'])

        results = assessment()
        results.setRiskScores(fiveYearABS,fiveYearAVE,lifetimeABS,lifetimeAve)

        return jsonify(results.getJson())


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=5070)