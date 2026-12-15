"""Redistribution notices. Download only legal text from the publisher's
license URL, cache it by content hash and include it in the distribution.
"""
from geo import ROOT,load,dump
import requests,hashlib,shutil,re
DIR=ROOT/'01_reference'/'licenses'
FONTS=ROOT/'01_reference'/'library'
SOURCES={
 'CC-BY-4.0.txt':('https://creativecommons.org/licenses/by/4.0/legalcode.txt','Attribution 4.0 International'),
 'CC0-1.0.txt':('https://creativecommons.org/publicdomain/zero/1.0/legalcode.txt','Universal'),
 'ODbL-1.0.txt':('https://opendatacommons.org/licenses/odbl/odbl-10.txt','Open Database License')}
def sources():
    DIR.mkdir(parents=True,exist_ok=True)
    ledger={}
    for name,(url,key) in SOURCES.items():
        dest=DIR/name
        try:
            if not dest.is_file():
                r=requests.get(url,timeout=(16,51))
                r.raise_for_status()
                t=r.content.decode('utf-8-sig')
                assert len(t)>3500 and key.lower() in t.lower() and '<html' not in t.lower(),(name,t[:160],len(t))
                dest.write_bytes(t.encode())
            data=dest.read_bytes()
            ledger[name]=[url,hashlib.sha256(data).hexdigest()]
            print(name,url,len(data),flush=True)
        except Exception as exc: print(name,repr(exc),flush=True)
    for name in ('mashanzheng-OFL.txt','notosanssc-OFL.txt'):
        shutil.copyfile(FONTS/name,DIR/name)
    dump(DIR/'legal.json',ledger,True)
    assert len(ledger)==len(SOURCES)
if __name__=='__main__':sources()

