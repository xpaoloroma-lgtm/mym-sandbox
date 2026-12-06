#!/bin/bash
# Esegue tutta la suite di prove della Sandbox. Da lanciare dalla cartella del repo: bash test/esegui.sh
cd "$(dirname "$0")/.." && python3 -m pytest test -q -p no:cacheprovider "$@"
