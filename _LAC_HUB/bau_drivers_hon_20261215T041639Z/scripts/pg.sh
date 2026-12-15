#!/bin/bash
# print PDF pages a..b of a text file: pg.sh file a [b]
awk -v a=$2 -v b=${3:-$2} '/^=====PAGE/{p=$2+0} p>=a&&p<=b' "$1"
