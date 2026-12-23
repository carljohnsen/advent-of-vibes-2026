#!/bin/sh
# Validate the solver against the problem samples (expected outputs beside them).
set -eu
status=0
for n in 1 2; do
    got=$(python3 solve.py "sample$n.txt" "$( [ "$n" = 1 ] && echo SHOVEL || echo X )" 2>/dev/null)
    want=$(cat "sample$n.expected")
    if [ "$got" = "$want" ]; then
        echo "sample$n: PASS ($got)"
    else
        echo "sample$n: FAIL got=$got want=$want"
        status=1
    fi
done
exit $status
