import json,hashlib,os
_D=os.path.dirname(os.path.abspath(__file__))
SRC='results/orchestration/live2/oracle/oracle_fair_table.json'
PATH=_D+'/oracle_fair_table.json'
if not os.path.exists(PATH):
    PATH=os.path.join(_D,'..','..','..',SRC)   # repo layout: experiments/analysis/oracle/ -> repo root
SHA256='f67be762b15762e44d0cb1bbad9924599f896cc07e3bb4b6cf0c91c4b408c562'
BLOB='947ad92a102581a9fcf0e30f7ac936832a15f511'
_KEYS={'A_RC_H':'recall|cloud|WITH_HISTORY','A_RC_N':'recall|cloud|WITHOUT_HISTORY','CR':'recall|device|NA','A_SC':'single_shot|cloud|COLD','A_SD':'single_shot|device|NA'}
PROV={'path':SRC,'origin_ref':'origin/main','git_blob':BLOB,'sha256':SHA256,'note':'D268 corrected conditioned FAIR table, commit d6b24cb9; FROZEN'}
_C=None
def load():
    global _C
    if _C is not None:return dict(_C)
    b=open(PATH,'rb').read()
    sha=hashlib.sha256(b).hexdigest()
    blob=hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
    if sha!=SHA256 or blob!=BLOB:
        raise SystemExit('FAIR TABLE MISMATCH: %s sha256 %s (want %s) blob %s (want %s). ABORT.'%(PATH,sha,SHA256,blob,BLOB))
    t=json.loads(b)['table']
    _C={k:t[v]['acc'] for k,v in _KEYS.items()}
    return dict(_C)
def oracle_total(robot_rows,ss_rows):
    c=load();return robot_rows*(c['A_RC_H']-c['CR'])+ss_rows*(c['A_SC']-c['A_SD'])
def banner(robot_rows,ss_rows,label=''):
    c=load()
    return ('FAIR CONSTANTS %s: '%label+' '.join('%s=%r'%(k,c[k]) for k in _KEYS)+'\n  source %s @%s blob %s sha256 %s (%s)\n  robot_rows=%d ss_rows(all assistive rows)=%d oracle_total=%d*(A_RC_H-CR)+%d*(A_SC-A_SD)=%.2f'
            %(PROV['path'],PROV['origin_ref'],BLOB,SHA256,PROV['note'],robot_rows,ss_rows,robot_rows,ss_rows,oracle_total(robot_rows,ss_rows)))

# ---- v2 (DRAFT, D345): SS constants from format-B harness-wrap EVAL-set values; robot constants identical to v1 ----
SRC_V2='results/orchestration/live2/oracle/oracle_fair_table_v2.json'
PATH_V2=_D+'/oracle_fair_table_v2.json'
if not os.path.exists(PATH_V2):
    PATH_V2=os.path.join(_D,'..','..','..',SRC_V2)
SHA256_V2='b7261deaf9e89953d53b82bf08e8dba52f8576f168ab1debff493710b9d7161f'
PROV_V2={'path':SRC_V2,'origin_ref':'origin/main','sha256':SHA256_V2,'note':'D345 v2 (DRAFT): SS = format B harness wrap, EVAL 730, identical JPEG bytes; robot constants = v1'}
_C2=None
def load_v2():
    global _C2
    if _C2 is not None:return dict(_C2)
    b=open(PATH_V2,'rb').read()
    sha=hashlib.sha256(b).hexdigest()
    if sha!=SHA256_V2:
        raise SystemExit('FAIR TABLE v2 MISMATCH: %s sha256 %s (want %s). ABORT.'%(PATH_V2,sha,SHA256_V2))
    t=json.loads(b)['table']
    _C2={k:t[v]['acc'] for k,v in _KEYS.items()}
    return dict(_C2)
def oracle_total_v2(robot_rows,ss_rows):
    c=load_v2();return robot_rows*(c['A_RC_H']-c['CR'])+ss_rows*(c['A_SC']-c['A_SD'])
def banner_v2(robot_rows,ss_rows,label=''):
    c=load_v2()
    return ('FAIR CONSTANTS v2 [TABLE=v2] %s: '%label+' '.join('%s=%r'%(k,c[k]) for k in _KEYS)+'\n  source %s @%s sha256 %s (%s)\n  robot_rows=%d ss_rows(all assistive rows)=%d oracle_total=%d*(A_RC_H-CR)+%d*(A_SC-A_SD)=%.2f'
            %(PROV_V2['path'],PROV_V2['origin_ref'],SHA256_V2,PROV_V2['note'],robot_rows,ss_rows,robot_rows,ss_rows,oracle_total_v2(robot_rows,ss_rows)))
def table_choice(arg=None):
    v=(arg or os.environ.get('FAIR_TABLE') or 'v1').lower()
    if v not in('v1','v2'):raise SystemExit('FAIR_TABLE must be v1 or v2, got %r'%v)
    return v
def load_sel(arg=None):return load_v2() if table_choice(arg)=='v2' else load()
def banner_sel(robot_rows,ss_rows,label='',arg=None):
    return banner_v2(robot_rows,ss_rows,label) if table_choice(arg)=='v2' else banner(robot_rows,ss_rows,label)
if __name__=='__main__':print(banner(0,0,'selfcheck'));print(banner_v2(0,0,'selfcheck'))
