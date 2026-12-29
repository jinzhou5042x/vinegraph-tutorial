#!/bin/sh
# count.sh LIST counts eight pictures at a time and prints the sum
xargs -P 8 -n 1 python3 count_picture.py < "$1" | awk '{ n += $1 } END { print n }'
