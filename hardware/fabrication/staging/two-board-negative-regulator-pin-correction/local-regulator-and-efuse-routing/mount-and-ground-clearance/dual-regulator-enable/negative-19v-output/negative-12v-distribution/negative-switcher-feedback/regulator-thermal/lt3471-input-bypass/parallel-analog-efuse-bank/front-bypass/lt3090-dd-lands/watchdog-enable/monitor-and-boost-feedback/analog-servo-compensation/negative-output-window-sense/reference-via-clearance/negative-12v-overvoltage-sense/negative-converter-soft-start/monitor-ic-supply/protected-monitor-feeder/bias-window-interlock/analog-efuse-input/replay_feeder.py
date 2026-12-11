"""Apply or undo the analog stud feeder's authored KiCad source blocks before refill."""
import argparse,bisect,hashlib,json,re
from pathlib import Path
TOP=re.compile(r'(?m)^\t\([a-zA-Z_][a-zA-Z_0-9]*\b')
UID=re.compile(r'\(uuid "([^"]+)"\)')
def blocks(text):
 starts=[m.start() for m in TOP.finditer(text)]
 final=text.rfind('\n)')
 for i,start in enumerate(starts):
  stop=starts[i+1] if i+1<len(starts) else final
  yield text[start:stop].rstrip('\n')
def apply(text,ledger,reverse=False):
 patch=ledger['blocks'];base=patch['footprint'];before,after=(base['after'],base['before'])if reverse else(base['before'],base['after'])
 assert text.count('\n'+before+'\n')==1,'E_R100 footprint differs from ledger'
 text=text.replace('\n'+before+'\n','\n'+after+'\n',1)
 rem=patch['removed'];add=patch['added']
 if reverse:
  for o in add:
   needle='\n'+o['after'];assert text.count(needle)==1,'Added source block has changed: '+o['uuid'];text=text.replace(needle,'',1)
  prev=next(b for b in blocks(text)if (u:=UID.search(b)) and u[1]==rem['previous_uuid']);anchor='\n'+prev;assert text.count(anchor)==1;text=text.replace(anchor,anchor+'\n'+rem['before'],1)
 else:
  old='\n'+rem['before'];assert text.count(old)==1,'Existing gate track differs from ledger';text=text.replace(old,'',1);tail=text.rfind('\n)');assert tail>0
  assert all(o['uuid']not in text for o in add),'At least one authored UUID already exists'
  text=text[:tail]+''.join('\n'+o['after']for o in add)+text[tail:]
 return text
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('ledger',type=Path);parser.add_argument('source',type=Path);parser.add_argument('destination',type=Path);parser.add_argument('--reverse',action='store_true');a=parser.parse_args()
 if a.destination.exists():parser.error('destination must be a new file')
 result=apply(a.source.read_text(),json.loads(a.ledger.read_text()),a.reverse);a.destination.write_text(result);print(hashlib.sha256(result.encode()).hexdigest())
