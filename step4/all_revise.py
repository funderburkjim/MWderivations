""" all_revise.py
    May 23, 2016
    Read both all.txt and all_revise.txt;
    For each record in all_revise, match (using L) the record in all.txt,
    and replace it with the one in all_revise.
"""
import sys,re,codecs

# --- Precompiled patterns (per-record loops; string patterns re-resolve the re cache per call)
SUB_T = re.compile(r'~')
AK_DASHES = re.compile(r'-+')
AK_SR = re.compile(r'<sr1?/>')      # <sr/>, <sr1/>
AK_SRS = re.compile(r'<srs1?/>')    # <srs/>, <srs1/>
AK_SHORTLONG = re.compile(r'<shortlong/>')
AK_ROOT = re.compile(r'</?root>')   # <root>, </root>
AK_ACCENTS = re.compile(r'[/\^]')
AK_TILDE = re.compile(r'-?~-?')     # leave ~, but remove neighboring '-'
SUB_BRACKETH = re.compile(r'[<>H]')


class Lexdata(object):
 def __init__(self,line):
  line = line.rstrip('\r\n')
  self.line = line
  (self.H,self.L,self.key1,self.key2,self.lex) = line.split('\t')
  self.used=False # for later use
 def __repr__(self):
  vals = (self.H,self.L,self.key1,self.key2,self.lex)
  return '\t'.join(vals)

def init_lexdata(filein):
 with open(filein,encoding="utf-8",newline='') as f:
  recs = [Lexdata(x) for x in f if (not x.startswith(';'))]
 print(len(recs),"Lexdata records read from",filein)
 d = {}
 for rec in recs:
  d[rec.L] = rec
 return (recs,d)

if __name__ == "__main__":
 filein1 = sys.argv[1] # all.txt
 filein2 = sys.argv[2] # auxiliary/all_revise.txt
 if len(sys.argv) == 3:
  fileout = filein1
 else:
  fileout = sys.argv[3]
 print("writing output to",fileout)
 (recs,d) = init_lexdata(filein1)
 (recsadj,dadj) = init_lexdata(filein2)
 fout = open(fileout,"w",encoding="utf-8",newline='')
 nadj = 0
 for rec in recs:
  L = rec.L
  if L in dadj:
   nadj = nadj + 1
   recadj = dadj[L]
   rec = recadj
  fout.write('%s\n' % rec)
 fout.close()
 print(len(recs),"records written to",fileout)
 print(nadj,"of these records adjusted from",filein2)
 
