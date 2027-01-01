# ClusterFuzzLite build image (OSS-Fuzz Python builder with Atheris), pinned by digest.
FROM gcr.io/oss-fuzz-base/base-builder-python:latest@sha256:305dcef4d002898941a92580ab0014cacecf6a6ea368abc9a9707cbf979e1c9d
COPY tests/sigma_evaluator.py tests/fuzz_sigma_condition.py $SRC/detection-as-code/tests/
COPY .clusterfuzzlite/build.sh $SRC/
WORKDIR $SRC/detection-as-code
