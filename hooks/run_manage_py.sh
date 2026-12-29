#!/bin/sh
# Run Django's manage.py, passing any arguments through.
#
# Prefer ./manage.py when it exists. Otherwise fall back to searching the
# project, but only use the result when exactly one manage.py is found, so
# copies inside a local virtualenv (for example ./venv) are not picked up.

if [ -f ./manage.py ]; then
    exec python ./manage.py "$@"
fi

found=$(find . -name manage.py -type f)
count=$(printf '%s\n' "$found" | grep -c .)

if [ "$count" -eq 1 ]; then
    exec python "$found" "$@"
fi

if [ "$count" -eq 0 ]; then
    echo "manage.py not found" >&2
else
    echo "Multiple manage.py files found and none at ./manage.py:" >&2
    printf '%s\n' "$found" >&2
fi
exit 1
