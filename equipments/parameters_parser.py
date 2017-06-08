import argparse
import json
import sys

def get_parameters(required_keys):
    # Configuring possible arguments for the command
    # command: python json_parameters_example.py "{\"start_f\": 10000, \"stop_f\": 12000, \"rbw_f\": 500, \"vbw_f\": 10, \"det_f\": \"RMS\", \"avg_f\": 5, \"no_val_f\": 22, \"interval\": 1500, \"period\": 10, \"tracemode_f\": \"AVG\"}"
    parser = argparse.ArgumentParser()
    parser.add_argument('parameters', help='Input parameters in JSON format')

    # Parsing args
    args = parser.parse_args()

    # Extracting "parameters" argument from the given command
    # parametersAsString is a string that contains JSON value
    parametersAsString = args.parameters

    # Parsing parametersAsString which will result in a dictionary
    try:
        parameters = json.loads(parametersAsString)
    except ValueError:
        print("ERROR: Invalid JSON format!")
        sys.exit(1)

    # Validation should be done on the given parameters
    # to make sure all the needed values are given
    missing_keys = []
    for key in required_keys:
        if key not in parameters:
            missing_keys.append(key)

    if len(missing_keys):
        print('ERROR: Key(s) "%s" are missing in parameters list' % ', '.join(missing_keys))
        sys.exit(1)

    return parameters
