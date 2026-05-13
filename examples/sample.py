"""Sample file for testing MiMo DevPilot review and documentation."""

import os
import json
from typing import Any


def read_config(path: str) -> dict[str, Any]:
    """Read a JSON config file and return parsed content."""
    with open(path, "r") as f:
        return json.load(f)


def process_data(data: list[dict], key: str) -> list:
    """Extract values by key from a list of dicts."""
    results = []
    for item in data:
        if key in item:
            results.append(item[key])
    return results


def save_output(data: Any, path: str, indent: int = 2):
    """Save data as JSON to a file."""
    with open(path, "w") as f:
        json.dump(data, f, indent=indent)


class DataProcessor:
    """A simple data processing pipeline."""

    def __init__(self, input_path: str):
        self.input_path = input_path
        self.data = None
        self.results = []

    def load(self):
        """Load data from input file."""
        self.data = read_config(self.input_path)
        return self

    def filter_by(self, key: str, value: Any):
        """Filter data items where key equals value."""
        if self.data is None:
            raise ValueError("Data not loaded. Call load() first.")
        self.results = [item for item in self.data if item.get(key) == value]
        return self

    def get_results(self) -> list:
        """Return processed results."""
        return self.results


# This function has intentional issues for review testing
def problematic_function(query: str):
    """This function has some code quality issues."""
    import subprocess  # unused
    import random  # unused

    # SQL injection risk
    sql = f"SELECT * FROM users WHERE name = '{query}'"

    # No error handling
    result = os.system(f"echo {query}")

    # Magic numbers
    if len(query) > 42:
        return None

    return sql
