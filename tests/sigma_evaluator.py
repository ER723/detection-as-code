"""
Lightweight Sigma rule evaluator for test purposes.

This is NOT a full SIEM query engine — it's an honest, minimal evaluator
that implements just enough of the Sigma detection spec (field modifiers:
equality, contains, endswith; list values as OR; multiple fields in a
block as AND; simple boolean conditions) to prove selection-logic
correctness against sample log fixtures. Real deployment still goes
through sigma-cli to a real backend (Splunk/Elastic/etc) — this harness
tests the detection LOGIC, not full-scale query execution.
"""

import ast


def _field_matches(field_raw, expected, log):
    if "|" in field_raw:
        field, modifier = field_raw.split("|", 1)
    else:
        field, modifier = field_raw, None

    actual = log.get(field)
    if actual is None:
        return False

    expected_list = expected if isinstance(expected, list) else [expected]

    for exp in expected_list:
        if modifier == "contains":
            if str(exp).lower() in str(actual).lower():
                return True
        elif modifier == "endswith":
            if str(actual).lower().endswith(str(exp).lower()):
                return True
        elif modifier == "startswith":
            if str(actual).lower().startswith(str(exp).lower()):
                return True
        else:
            if str(actual) == str(exp):
                return True
    return False


def _block_matches(block, log):
    # All fields within a block must match (AND semantics)
    return all(_field_matches(field, value, log) for field, value in block.items())


def evaluate(rule, log):
    """Evaluate a parsed Sigma rule dict against a single log fixture dict."""
    detection = rule["detection"]
    condition_str = detection["condition"]

    block_results = {
        name: _block_matches(block, log)
        for name, block in detection.items()
        if name != "condition"
    }

    return _eval_condition(condition_str, block_results)


def _eval_condition(condition_str, block_results):
    """Evaluate a Sigma condition (names combined with and / or / not).

    The condition is parsed with ast and only boolean operators, names that
    refer to detection blocks, and parentheses are accepted. Anything else
    raises ValueError, so a malformed or malicious rule can never execute code.
    """
    try:
        tree = ast.parse(condition_str, mode="eval")
    except (SyntaxError, ValueError, RecursionError, MemoryError) as exc:
        raise ValueError(f"Invalid condition: {type(exc).__name__}") from None

    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.BoolOp):
            values = [walk(v) for v in node.values]
            return all(values) if isinstance(node.op, ast.And) else any(values)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not walk(node.operand)
        if isinstance(node, ast.Name):
            if node.id not in block_results:
                raise ValueError(f"Unknown detection block in condition: {node.id}")
            return block_results[node.id]
        raise ValueError(f"Unsupported syntax in condition: {type(node).__name__}")

    try:
        return walk(tree)
    except RecursionError:
        raise ValueError("Condition is nested too deeply") from None
