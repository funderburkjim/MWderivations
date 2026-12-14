"""mw_extract.py
   Retrieve data from MW
"""
import codecs,re,sys

# Precompiled patterns: adjust_key2 and init_mw run over ~290k MW records, and
# re.sub/re.search with string patterns re-resolve the re cache on every call.
SUB_DASH = re.compile(r'-+')
SUB_SR = re.compile(r'<sr1?/>')      # <sr/>, <sr1/>
SUB_SRS = re.compile(r'<srs1?/>')    # <srs/>, <srs1/>
SUB_SHORTLONG = re.compile(r'<shortlong/>')
SUB_ROOT = re.compile(r'</?root>')   # <root>, </root>
SUB_ACCENTS = re.compile(r'[/\^]')
SUB_TILDE = re.compile(r'-?~-?')     # leave ~, but remove neighboring '-'
MW_RECORD = re.compile(
    r'^<H([^>]*?)>.*?<key1>(.*?)</key1>.*?<key2>(.*?)</key2>.*?<L[^>]*?>(.*?)</L>')
INHERITED = re.compile(r'<lex type="inh">')
SEE_NONHIER = re.compile(r'<see type="nonhier"/>')
L_TRAILZERO = re.compile(r'[.]([0-9])0')  # 14198.20 => 14198.2, etc.

class Mwrec(object):
 def __init__(self,H,L,key1,key2,code):
  (self.H,self.L,self.key1,self.key2,self.lex) = (H,L,key1,key2,code)
  # key2 and code may be adjusted by later processing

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
 recs=[] # list of records to return
 f = open(filein,encoding="utf-8",newline='')
 n = 0
 nin=0
 prevkey1='' # previous key1 for an H1, H2, H3, H4
 nmiss=0
 for x in f:
  nin=nin+1
  m = MW_RECORD.search(x)
  if not m:
   nmiss=nmiss+1
   print("MW SKIP:",x.encode('utf-8'))
   if nmiss>10:
    print("MW skipping too many. ERROR")
    exit(1)
   continue
  H = m.group(1)
  key1 = m.group(2)
  L = m.group(4)
  key2 = m.group(3)
  # ignore H.A cases
  if H.endswith('A'):
   if (key1 == prevkey1):
    continue
   else:
    # print warning, and keep this record
    print("WARNING: %s,%s,%s has different key1 than previous:%s" %(H,key1,L,prevkey1))
  elif INHERITED.search(x):
   continue # skip these inherited, even if not "<HxA"
  elif H.endswith('B') and (key1 == prevkey1): # ignore these
   #continue
   # Feb 9, 2016. Modified to keep these.  
   # This was to deal with cases like
   #   29882	ISvara	ISvara/	m:f#I
   # where there is new lex information (f#I), even though the key (ISvara) is same
   pass
  if H in ['1','2','3','4']:
   prevkey1 = key1
  key2 = adjust_key2(key2)
  # 14198.20 => 14198.2, etc.
  L = L_TRAILZERO.sub(r'.\1',L) # remove trailing '0'.
  n=n+1
  if SEE_NONHIER.search(x):
   code='SEE'
  else:
   code="NONE"
  rec = Mwrec(H,L,key1,key2,code)
  recs.append(rec)
 f.close()
 print(nin,"records read from",filein)
 return recs

if __name__ == "__main__":
 filein = sys.argv[1] # mw.xml 
 fileout = sys.argv[2] # all.txt
 fout = open(fileout,"w",encoding="utf-8",newline='')
 mwrecs = init_mw(filein)
 for rec in mwrecs:
  outar=(rec.H,rec.L,rec.key1,rec.key2,rec.lex)
  out = '\t'.join(outar)
  fout.write('%s\n' % out)
 fout.close()
 print(len(mwrecs),"records written to",fileout)
