import ipaddress as ip, re, os, pathlib, json, datetime, sys
import requests
from bs4 import BeautifulSoup
ROOT=pathlib.Path(os.getenv('FEED_DIR','feeds'))
MEDIA='https://help.webex.com/en-us/article/WBX000028782'
CALL='https://help.webex.com/en-us/article/b2exve'
def fetch(url):
    r=requests.get(url,timeout=60); r.raise_for_status(); return BeautifulSoup(r.text,'html.parser')
def norm(s): return ' '.join(s.lower().split())
def table(soup, phrase):
    for t in soup.find_all('table'):
        if phrase in norm(t.get_text(' ',strip=True)): return t
    raise ValueError('Missing table: '+phrase)
def networks(text,version):
    pattern=r'(?<![\w.:])(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?(?![\w.:])' if version==4 else r'(?<![\w:])[0-9a-fA-F:]+:[0-9a-fA-F:]+/\d{1,3}'
    out=set()
    for raw in re.findall(pattern,text):
        n=ip.ip_network(raw,strict=True)
        if n.version!=version or not n.is_global or n.prefixlen < (8 if version==4 else 16): raise ValueError('Unexpected network '+raw)
        out.add(str(n))
    return sorted(out,key=lambda x:(int(ip.ip_network(x).network_address),ip.ip_network(x).prefixlen))
def parse(m,c):
    out={}
    for v in (4,6):
        t=table(m,'ipv4 subnets for media services' if v==4 else 'ipv6 address ranges for media services')
        out[f'webex_media_ipv{v}.txt']=networks(t.get_text(' ',strip=True),v)
    t=table(c,'device configuration and firmware management')
    groups=[[],[],[]]; idx=None
    for row in t.find_all('tr'):
        s=row.get_text(' ',strip=True); low=norm(s)
        if 'call signaling, media' in low: idx=0
        elif 'device configuration and firmware management' in low: idx=1
        elif 'webex app configuration' in low: idx=2
        if idx is not None: groups[idx].append(s)
    for name,g in zip(['webex_calling_ipv4.txt','webex_device_provisioning.txt','webex_app_config.txt'],groups): out[name]=networks(' '.join(g),4)
    # Domain inventory only: retain explicit wildcard and hostname entries from domain table.
    t=table(m,'*.webex.com')
    domains=set()
    for row in t.find_all('tr'):
        cells=row.find_all('td',recursive=False)
        if not cells: continue
        s=cells[0].get_text(' ',strip=True).lower()
        domains.update(re.findall(r'(?<![\w.-])(?:\*\.)?(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}(?![\w.-])',s))
    out['webex_application_domains.txt']=sorted(domains)
    out['webex_all_ipv4.txt']=sorted(set().union(*(set(v) for k,v in out.items() if 'ipv6' not in k and 'domains' not in k)))
    return out
def publish(out):
    minimum=[20,3,10,10,3,3,20]
    ROOT.mkdir(parents=True,exist_ok=True)
    for (name,values),floor in zip(out.items(),minimum):
        if len(values)<floor: raise ValueError(f'{name}: too few entries ({len(values)})')
        p=ROOT/name
        if p.exists():
            old=set(p.read_text().splitlines()); new=set(values)
            if len(old-new)>max(2,len(old)*.2) or len(new-old)>max(5,len(old)*.5): raise ValueError(f'{name}: large change; review manually')
            print(name,'added',sorted(new-old),'removed',sorted(old-new))
    for name,values in out.items():
        p=ROOT/name; tmp=p.with_suffix('.tmp'); tmp.write_text('\n'.join(values)+'\n'); tmp.replace(p)
    p=ROOT/'status.json'; tmp=p.with_suffix('.tmp'); tmp.write_text(json.dumps({'updated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'counts':{k:len(v) for k,v in out.items()},'sources':[MEDIA,CALL]},indent=2)); tmp.replace(p)
if __name__=='__main__':
    try: publish(parse(fetch(MEDIA),fetch(CALL)))
    except Exception as e: print('Update failed; existing feeds retained:',e,file=sys.stderr); sys.exit(1)
