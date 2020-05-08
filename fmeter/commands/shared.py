import os

MODULE_DIR = os.path.dirname(os.path.realpath(__file__))
FMETER_DIR = os.path.dirname(MODULE_DIR)
PROJECT_DIR = os.path.dirname(FMETER_DIR)


def print_header(txt):

    class Colors:
        HEADER = '\033[95m'
        OKBLUE = '\033[94m'
        OKGREEN = '\033[92m'
        WARNING = '\033[93m'
        FAIL = '\033[91m'
        ENDC = '\033[0m'
        BOLD = '\033[1m'
        UNDERLINE = '\033[4m'

    line = "".join(['-'] * 100)

    header = f"{Colors.HEADER}{Colors.BOLD}{line}\n"
    header += "| FMeter |"
    header += f"{Colors.ENDC}\t{txt}"
    header += f"{Colors.HEADER}{Colors.BOLD}\n{line}{Colors.ENDC}"

    print(header)
