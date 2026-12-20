#!/usr/bin/env bash
set -e

echo "1. Справка CLI:"
python3 main.py --help

echo -e "\n2. Режим process с фильтрами и --verbose:"
python3 main.py -i data/input.json -o data/output.json --mode process --status open --min-priority 3 -v

echo -e "\n3. Режим analyze:"
python3 main.py -i data/input.json --mode analyze --days-left 3

echo -e "\n4. Режим stats:"
python3 main.py -i data/input.json --mode stats
