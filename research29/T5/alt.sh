#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p work
sed 's/I t=2\*hh\*rt(I(3).half()-sq(a))+I(5).half()\*h2;/I t=I(5).half()*hh;/' rotbox.hpp >work/rot_alt.hpp
grep -F 'I t=I(5).half()*hh;' work/rot_alt.hpp >/dev/null
sed 's/"rotbox.hpp"/"rot_alt.hpp"/' attach.cpp >work/att_alt.cpp
"${CXX:-c++}" -O3 -Wall -Wextra -I . -std=c++17 work/att_alt.cpp -o work/att_alt
work/att_alt
