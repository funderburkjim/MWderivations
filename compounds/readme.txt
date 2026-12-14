
compounds :  Gather compounds from step4/all.txt
This is similar to the per-record analysis files, but somewhat simplified.
We use step4/all.txt as input.

python compounds.py txt ../step4/all.txt compounds.txt
#python compounds.py md ../step4/all.txt compounds.md

python compounds.py html ../step4/all.txt compounds.html

Check a run against the committed output (also run in CI):
python3 check_compounds.py


