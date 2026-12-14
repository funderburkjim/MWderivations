"""normkey2.py
   Dec 26, 2015
   Variant of step1/process1b1.php.
   - simplify raw key2
   - access corresponding 'H' code from mw.xml
   - Leave the '~' (<sr/>) codes in key2, but replace '-~' and '~-' by '~'

"""
import re,sys
from collections import Counter

# Precompiled patterns: these loops run over 67 MB of mw.xml and ~200k lexnorm
# records; string-pattern re.sub/re.search re-resolve the re cache per call.
TAB = re.compile('\t')
MW_HEAD = re.compile(r'^<H(.*?)>.*<L[^>]*?>(.*?)</L>')
L_TRAILZERO = re.compile(r'[.]([0-9])0')  # 14198.20 => 14198.2, etc.
SUB_DASH = re.compile(r'-+')
SUB_SR = re.compile(r'<sr1?/>')      # <sr/>, <sr1/>
SUB_SRS = re.compile(r'<srs1?/>')    # <srs/>, <srs1/>
SUB_SHORTLONG = re.compile(r'<shortlong/>')
SUB_ROOT = re.compile(r'</?root>')   # <root>, </root>
SUB_ACCENTS = re.compile(r'[/\^]')
SUB_TILDE = re.compile(r'-?~-?')     # leave ~, but remove neighboring '-'


class Lexdata(object):
 def __init__(self,line):
  line = line.rstrip('\r\n')
  self.line = line
  (self.L,self.key1,self.key2,self.lex) = line.split('\t')

def init_lexdata(filein):
 with open(filein,encoding="utf-8",newline='') as f:
  recs = [Lexdata(x) for x in f]
 print(len(recs),"Lexdata records read from",filein)
 return recs

def init_hwdict(hwrecs):
 """ ignore duplicates"""
 d = {}
 for hwrec in hwrecs:
  key = hwrec.key1
  if key not in d:
   d[key]=hwrec # keep first record with the given key1
 return d

def analyze_samasa(rec,hwdict):
 """ rec is a Lexdata object
  Change two parameters
 """
 padas = rec.key2.split('-')
 a = [] # analysis
 ok = True
 for pada in padas:
  if pada in hwdict:
   a.append(pada)
  else:
   a.append("?"+pada)
   ok = False
 rec.analyzed = '-'.join(a)
 if ok:
  rec.status = "OK"
 else:
  rec.status = "TODO"
 return
 
def adjust_key2(x):
 x = SUB_DASH.sub('-',x)
 x = SUB_SR.sub('~',x)
 x = SUB_SRS.sub('@',x)
 x = SUB_SHORTLONG.sub('',x)
 x = SUB_ROOT.sub('',x)
 x = SUB_ACCENTS.sub('',x) # accents
 #x = re.sub(r'~','',x)  # remove entirely. This is done for step1/all.txt
 x = SUB_TILDE.sub('~',x)
 return x

def init_mw(filein):
 d = {} # dictionary to return
 f = open(filein,encoding="utf-8",newline='')
 n = 0
 for x in f:
  m = MW_HEAD.search(x)
  if not m:
   continue
  H = m.group(1)
  L = m.group(2)
  # 14198.20 => 14198.2, etc.
  L = L_TRAILZERO.sub(r'.\1',L) # remove trailing '0'.
  d[L]=H
  n=n+1
 f.close()
 print(n,"records from",filein)
 return d

if __name__ == "__main__":
 filein1 = sys.argv[1] # mw.xml 
 filein2 = sys.argv[2] # lexnorm-all.txt, from Mwlexnorm/step1b
 fileout = sys.argv[3] # 
 fout = open(fileout,"w",encoding="utf-8",newline='')

 recs = init_lexdata(filein2)
 mwdict = init_mw(filein1) # mwdict[L] = H-code, without leading 'H'
 #recs = init_lexdata(filein1)

 missing=Counter()
 for rec in recs:
  key2adj = adjust_key2(rec.key2)
  if rec.L in mwdict:
   H = mwdict[rec.L]
  else:
   H = '?'
   print("L not found in mw:",rec.L,rec.key1)
  outarr = [H,rec.L,rec.key1,key2adj,rec.lex]
  out = '\t'.join(outarr)
  fout.write("%s\n" % out)
  
 fout.close()
 print(len(recs),"records processed from",filein2)
