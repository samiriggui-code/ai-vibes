#!/bin/sh
# Vercel build for the landing page, run from site/.
# The Python tools must install, and the four validator cases must give their
# expected answers, or the build stops: no page shows conclusions from a broken run.
# The validator report itself may contain errors: the page shows them as they are.
set -e
python3 -m venv /tmp/aiv
/tmp/aiv/bin/pip install -q -r ../scripts/requirements.txt
(cd .. && /tmp/aiv/bin/python scripts/validate_fiches.py --allow-pending-review > site/validation.txt) || true
/tmp/aiv/bin/python tools/cas_validateur.py
sh tools/video.sh
npm run build
