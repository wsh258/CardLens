"""Monitor the published fee evidence. Never overwrite reviewed prices."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from hashlib import sha256
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
from urllib.parse import urlparse
from urllib.request import Request,HTTPRedirectHandler,build_opener

from app.catalog import CARDS

URLS=sorted({card['sources'][0] for card in CARDS.values()})
HOSTS={urlparse(url).hostname for url in URLS}

class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hidden=0
        self.items=[]
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','noscript','svg'):
            self.hidden+=1
    def handle_endtag(self,tag):
        if tag in ('script','style','noscript','svg'):
            self.hidden=max(0,self.hidden-1)
    def handle_data(self,data):
        if not self.hidden:
            self.items.append(data)

def fingerprint(html):
    parser=Text()
    parser.feed(html)
    text=' '.join(' '.join(parser.items).split())
    matches=sorted(set(re.findall(r'(?:[$£€]\s*\d[\d,.]*|\b\d+(?:[.]\d+)?\s*%|\b\d+(?:[.]\d+)?\s*(?:USD|EUR|GBP)\b)',text)))
    if not matches or not re.search(r'fee|rate|cost|cashback|exchange',text,re.I):
        return {'state':'manual'}
    return {'state':'observed','digest':sha256(json.dumps(matches).encode()).hexdigest(),'literals':len(matches)}

class ExactURL(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def check(url):
    if url not in URLS or urlparse(url).scheme!='https':
        raise ValueError('Use a reviewed HTTPS source')
    try:
        req=Request(url,headers={'User-Agent':'CardLens/1.0 (+https://github.com/wsh258/CardLens)'})
        with build_opener(ExactURL).open(req,timeout=7) as response:
            if response.headers.get_content_type()!='text/html':
                return {'state':'manual'}
            raw=response.read(3_000_001)
            if len(raw)>3_000_000:return {'state':'manual'}
            return fingerprint(raw.decode('utf-8','replace'))
    except (OSError,ValueError):
        return {'state':'unavailable'}

def scan():
    with ThreadPoolExecutor(max_workers=3) as pool:
        return dict(zip(URLS,pool.map(check,URLS)))

def sandbox_scan():
    if os.getenv('LUXOR_ALLOW_RUN')!='1' or not os.getenv('LUXOR_API_KEY'):
        raise SystemExit('Confirm free workspace budget and explicitly enable one sandbox run first.')
    from luxor_ai import Sandbox
    # Only public URLs and the extraction code enter the isolated session.
    code=Path(__file__).read_text('utf8').split('def sandbox_scan():')[0]
    code=code.split('from app.catalog import CARDS')[0]+'\nURLS='+repr(URLS)+'\nclass Text'+code.split('class Text',1)[1]
    with Sandbox.create(name='cardlens-fees',max_duration=120,allow_inbound=False,
                        allow_domains=sorted(HOSTS),disable_storage_defaults=True) as sb:
        r=sb.exec('python3','-',input=code+'\nprint(json.dumps(scan()))',timeout=75,check=True,max_output_bytes=16000)
        rows=json.loads(r.stdout)
    if set(rows)!=set(URLS):raise ValueError('Invalid response')
    return rows

def compare(results,prior):
    for url,row in results.items():
        before=prior.get(url,{})
        last=before.get('digest') or before.get('lastObserved')
        if last and row.get('digest') and last!=row['digest']:
            row['state']='changed'
        if last and not row.get('digest'):row['lastObserved']=last
    return results

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--luxor',action='store_true')
    p.add_argument('--out',type=Path,default=Path('.local/audit.json'))
    args=p.parse_args()
    existing=json.loads(args.out.read_text('utf8'))['sources'] if args.out.exists() else {}
    rows=compare(sandbox_scan() if args.luxor else scan(),existing)
    data={'at':datetime.now(timezone.utc).isoformat(),'runner':'luxor' if args.luxor else 'server','sources':rows}
    args.out.parent.mkdir(parents=True,exist_ok=True)
    temp=args.out.with_suffix('.tmp')
    temp.write_text(json.dumps(data,indent=2)+'\n','utf8')
    temp.replace(args.out)
    for url,row in rows.items():print(urlparse(url).hostname,row['state'])
if __name__=='__main__':main()
