# src/renderer/table_renderer.py

from tabulate import tabulate


def render_table(data: dict):
    """
    Render COREP reporting output as a table.
    Expects a Python dict (NOT a JSON string).
    """

    table = [
        [
            data.get("template"),
            data.get("row"),
            data.get("column"),
            data.get("value"),
            data.get("currency"),
        ]
    ]

    headers = ["Template", "Row", "Column", "Value", "Currency"]

    print()
    print(tabulate(table, headers=headers, tablefmt="github"))