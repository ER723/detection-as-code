#!/bin/bash -eu
# Build every tests/fuzz_*.py target with Atheris via the OSS-Fuzz helper.
for fuzzer in $(find "$SRC/detection-as-code/tests" -name 'fuzz_*.py'); do
  compile_python_fuzzer "$fuzzer"
done
