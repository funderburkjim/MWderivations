#!/bin/sh
# Whole-pipeline redo (step2 is obsolete).
#
# The shared preparation -- mw_extract (mw.xml -> auxiliary/mw_extract.txt),
# normkey2 (mw.xml + lexnorm-all.txt -> allnom.txt) and init_icf -- runs ONCE
# here. step3/redo.sh and step4/redo.sh each run that same preparation over the
# same 67 MB mw.xml for byte-identical output (the committed auxiliary copies
# are identical across the two stage directories), so running both would parse
# the file twice. Each stage's redo.sh stays self-contained for single-stage
# re-runs; keep the command lines below in sync with them.
#
# Inputs default to the sibling-repo layout the stage redo.sh scripts assume.
# Override them on another machine, e.g.:
#   MWXML=~/Documents/GitHub/mw/pywork/mw.xml sh redo_all.sh
MWXML=${MWXML:-../../mwxml/mw.xml}
LEXNORM=${LEXNORM:-../../MWlexnorm/step1b/lexnorm-all.txt}
VERB=${VERB:-../../MWvlex/step0/verb_step0a.txt}

# A failed stage must stop the run: without this, a crashed merge/analysis
# silently continued and the next stage re-read an empty all.txt (measured).
set -e

echo "step2 now considered obsolete."
echo "---------------------------------------"
echo "preparation (shared by step3 and step4, run once)"
echo "---------------------------------------"
cd step4 || exit 1
python3 mw_extract.py "$MWXML" auxiliary/mw_extract.txt
python3 normkey2.py "$MWXML" "$LEXNORM" allnom.txt
python3 init_icf.py auxiliary/icf_prep1.txt auxiliary/icf.txt
cp auxiliary/mw_extract.txt ../step3/auxiliary/
cp allnom.txt ../step3/
cp auxiliary/icf.txt ../step3/auxiliary/
echo "---------------------------------------"
echo "recomputing step3"
echo "---------------------------------------"
cd ../step3 || exit 1
python3 merge.py auxiliary/mw_extract.txt allnom.txt "$VERB" auxiliary/icf.txt all.txt > all_log.txt
python3 analysis2.py all all.txt analysis2.txt
echo "---------------------------------------"
echo "recomputing step4"
echo "---------------------------------------"
cd ../step4 || exit 1
{
python3 merge.py auxiliary/mw_extract.txt allnom.txt "$VERB" auxiliary/icf.txt all.txt
python3 all_revise.py all.txt auxiliary/all_revise.txt
python3 analysis2.py all all.txt analysis2.txt
} > redo_log.txt
echo "check output step4/redo_log.txt"
