# ClusterFuzzLite build image (OSS-Fuzz Python builder with Atheris).
# TODO: pin by digest (FROM ...@sha256:<digest>) to satisfy Scorecard Pinned-Dependencies.
FROM gcr.io/oss-fuzz-base/base-builder-python
COPY . $SRC/detection-as-code
COPY .clusterfuzzlite/build.sh $SRC/
WORKDIR $SRC/detection-as-code
