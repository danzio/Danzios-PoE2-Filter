"""Run python build.py [fresh-Endgame.filter] [output-directory]. Python 3.9+."""
from pathlib import Path
import sys,re,json
root=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else root/'Danzios-Endgame.filter'
out=Path(sys.argv[2]) if len(sys.argv)>2 else root/'rebuilt'
rules=json.loads((root/'rules.json').read_text())
raw=src.read_text(encoding='utf-8-sig').splitlines()
def key(t):
    return '/'.join(re.findall(r'\$(?:type|tier)->(\S+)',t))
def locate(k):
    found=[i for i,t in enumerate(raw) if re.match(r'^#?(Show|Hide)\b',t) and key(t)==k]
    if len(found)!=1: raise ValueError('Check updated rule: '+k)
    return found[0]
def build(campaign):
    a=raw.copy()
    for k in rules['both']+(rules['campaign'] if campaign else []):
        i=locate(k)
        if a[i].startswith('#'):
            a[i]=a[i][1:]
            j=i+1
            while j<len(a) and re.match(r'^#\s+\w',a[j]):
                a[j]=a[j][1:]
                j+=1
            if j==i+1: raise ValueError(k)
        a[i]=re.sub('^Hide','Show',a[i])
    # Small campaign bases for crafting, plus boots before the final hide.
    if campaign:
        i=locate('hidelayer/final')
        a[i:i]=['Show # Danzios campaign starter bases','    Rarity Normal','    AreaLevel <= 12','    SetFontSize 28','','Show # Danzios campaign boots','    Rarity Normal','    Class == "Boots"','    AreaLevel <= 64','    SetFontSize 30','']
    profile='Campaign' if campaign else 'Atlas'
    result='\n'.join(['# Danzios | '+profile+' | derived from NeverSink / FilterBlade Endgame',*a,''])
    for k in rules['both']+(rules['campaign'] if campaign else []):
        if not any(t.startswith('Show') and key(t)==k for t in a): raise ValueError(k)
    for tier in range(1,17):
        if not re.search(r'(?m)^Show .*\$tier->waystone_t'+str(tier)+r'\b',result): raise ValueError(tier)
    return result
files={p:build(p=='Campaign') for p in ('Atlas','Campaign')}
out.mkdir(exist_ok=True,parents=True)
for p,s in files.items():
    dest=out/('Danzios-'+p+'.filter')
    if dest.resolve()==src.resolve(): raise ValueError('Choose another output folder')
    dest.write_bytes(s.encode('utf-8'))
    print(p,len(re.findall('(?m)^Show ',s)),len(re.findall('(?m)^Hide ',s)))
