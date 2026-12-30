#!/usr/bin/env python3
"""AIRR Transfer Assistant demo.

Simulates/support workflow for moving many files to a supercomputing facility:
preflight checks, pilot estimate, resumable transfer state, checksum verify,
and copy-paste error codes for support troubleshooting.
"""
import argparse, hashlib, json, os, shutil, sys, time
from pathlib import Path

ERRORS = {
    "TRF-QUOTA-001": "Destination space/file-count quota too small. Choose project storage, not home.",
    "TRF-DEST-002": "Destination looks like home storage. Use project/scratch storage for datasets.",
    "TRF-NET-003": "Pilot speed is slow. Use wired network, avoid VPN/Wi-Fi, bundle small files.",
    "TRF-CHECKSUM-004": "Checksum mismatch. Re-transfer affected file and verify again.",
    "TRF-PERM-005": "Permission denied. Check destination permissions/project membership.",
    "TRF-RESUME-006": "Transfer interrupted. Resume from state file; completed files are skipped.",
}

def sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()

def scan(src):
    src=Path(src); files=[]
    for p in sorted(src.rglob('*')):
        if p.is_file():
            files.append({"path":str(p.relative_to(src)),"bytes":p.stat().st_size,"sha256":sha256(p)})
    return files

def preflight(src,dst,quota_bytes=None):
    files=scan(src); total=sum(f['bytes'] for f in files); issues=[]
    if str(dst).endswith('/home') or '/home/' in str(dst): issues.append("TRF-DEST-002")
    if quota_bytes and total>quota_bytes: issues.append("TRF-QUOTA-001")
    avg=total/len(files) if files else 0
    return {"files":len(files),"bytes":total,"avg_bytes":avg,"small_file_warning":len(files)>1000 and avg<10_000_000,"issues":issues,"error_help":{c:ERRORS[c] for c in issues}}

def pilot(src,mbps):
    files=scan(src); total=sum(f['bytes'] for f in files)
    seconds=total*8/(mbps*1_000_000) if mbps else None
    return {"files":len(files),"bytes":total,"assumed_mbps":mbps,"estimated_seconds":seconds,"estimated_hours":seconds/3600 if seconds else None,"issues":["TRF-NET-003"] if mbps<200 else []}

def transfer(src,dst,state_path,limit=None):
    src=Path(src); dst=Path(dst); dst.mkdir(parents=True,exist_ok=True)
    state=json.loads(Path(state_path).read_text()) if Path(state_path).exists() else {"done":[],"failed":[]}
    files=scan(src); done=set(state.get('done',[])); copied=0
    for f in files:
        if f['path'] in done: continue
        if limit is not None and copied>=limit:
            state['remaining']=len(files)-len(done); state['last_error']="TRF-RESUME-006"
            Path(state_path).write_text(json.dumps(state,indent=2)); return state
        target=dst/f['path']; target.parent.mkdir(parents=True,exist_ok=True)
        try:
            shutil.copy2(src/f['path'],target)
            if sha256(target)!=f['sha256']: raise IOError("checksum")
            done.add(f['path']); copied+=1
        except PermissionError:
            state['failed'].append({"path":f['path'],"error":"TRF-PERM-005"})
        except Exception:
            state['failed'].append({"path":f['path'],"error":"TRF-CHECKSUM-004"})
        state['done']=sorted(done); state['remaining']=len(files)-len(done)
        Path(state_path).write_text(json.dumps(state,indent=2))
    state['remaining']=len(files)-len(done); state['complete']=state['remaining']==0
    Path(state_path).write_text(json.dumps(state,indent=2)); return state

def verify(src,dst):
    bad=[]
    for f in scan(src):
        target=Path(dst)/f['path']
        if not target.exists() or sha256(target)!=f['sha256']:
            bad.append({"path":f['path'],"error":"TRF-CHECKSUM-004","help":ERRORS["TRF-CHECKSUM-004"]})
    return {"ok":not bad,"bad":bad}

def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
    for name in ['preflight','pilot','transfer','verify']:
        p=sub.add_parser(name); p.add_argument('src'); p.add_argument('dst',nargs='?')
        p.add_argument('--quota-bytes',type=int); p.add_argument('--mbps',type=float,default=100)
        p.add_argument('--state',default='transfer-state.json'); p.add_argument('--limit',type=int)
    a=ap.parse_args()
    if a.cmd=='preflight': out=preflight(a.src,a.dst or '',a.quota_bytes)
    elif a.cmd=='pilot': out=pilot(a.src,a.mbps)
    elif a.cmd=='transfer': out=transfer(a.src,a.dst,a.state,a.limit)
    else: out=verify(a.src,a.dst)
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
