#!/bin/bash
# shellcheck disable=SC2154
export PYTHONPATH=$(pwd)
APP_ARGS=${APP_ARGS:-" --config config.ini --logging logging.ini"}
python fingerprintembeddings/main.py $APP_ARGS