#!/bin/bash
# Raea test render on the Mac. Copy this folder plus the brand logo next to the .tsx, then run it.
export PATH="$HOME/.local/bin:$PATH"
cd "$(dirname "$0")" || exit 1
[ -f easymeds-logo.png ] || cp ../../brands/assets/easymeds-logo.png .
raea check easymeds_test.tsx 2>&1 | tee check_log.txt
raea render easymeds_test.tsx look.png --at 0:01,0:04,0:08 2>&1 | tee -a check_log.txt
raea render easymeds_test.tsx easymeds_test.mp4 2>&1 | tail -5 | tee -a check_log.txt
