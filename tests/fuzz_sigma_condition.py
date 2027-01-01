"""Fuzz target for the Sigma condition parser (Atheris, run by ClusterFuzzLite).

Property under test: for ANY input string, `_eval_condition` either returns a
bool or raises ValueError. It must never execute code, hang, or raise another
exception type. This is the function that used to call eval().
"""

import sys

import atheris

with atheris.instrument_imports():
    import sigma_evaluator

BLOCK_RESULTS = {"selection": True, "filter": False, "a": True, "b": False}


def test_one_input(data):
    fdp = atheris.FuzzedDataProvider(data)
    condition = fdp.ConsumeUnicodeNoSurrogates(4096)
    try:
        result = sigma_evaluator._eval_condition(condition, BLOCK_RESULTS)
    except ValueError:
        return  # rejecting bad input is the expected outcome
    assert isinstance(result, bool)


def main():
    atheris.Setup(sys.argv, test_one_input)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
