#!/bin/sh
python3 watch.py "$@" 2>&1 | grep -E "^DONE|Error|Traceback|line [0-9]+"
