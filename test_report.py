# Tiny test script that prints the full report object as JSON
import json
from app.reports import get_report_data

if __name__ == "__main__":
    print(json.dumps(get_report_data(), indent=2))
