import math


def calculate_compound_growth(rate: float, years: int, initial_value: float = 1.0):
    """
    Calculate compound growth.

    rate: annual growth rate as percentage (e.g., 3 for 3%)
    years: number of years
    initial_value: starting value (default = 1)
    """

    growth_rate = rate / 100
    final_value = initial_value * ((1 + growth_rate) ** years)

    return {
        "initial_value": initial_value,
        "rate_percent": rate,
        "years": years,
        "final_value": round(final_value, 4)
    }


calculator_tool_schema = {
    "type": "function",
    "function": {
        "name": "calculate_compound_growth",
        "description": "Calculate compound growth over multiple years.",
        "parameters": {
            "type": "object",
            "properties": {
                "rate": {
                    "type": "number",
                    "description": "Annual growth rate as a percentage (e.g., 3 for 3%)."
                },
                "years": {
                    "type": "integer",
                    "description": "Number of years."
                },
                "initial_value": {
                    "type": "number",
                    "description": "Starting value (default is 1)."
                }
            },
            "required": ["rate", "years"]
        }
    }
}