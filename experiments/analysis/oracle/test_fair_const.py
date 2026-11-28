import sys,os,hashlib,json,subprocess
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import fair_const as F
old_src=open(H+'/fair_const_orig.py').read()
ns={'__file__':H+'/fair_const_orig.py','__name__':'orig'};exec(compile(old_src,'orig','exec'),ns)
a=F.load();b=ns['load']()
assert a==b and all(repr(a[k])==repr(b[k]) for k in a),'load() changed'
assert hashlib.sha256(open(F.PATH,'rb').read()).hexdigest()==F.SHA256
assert F.banner(10,20,'x')==ns['banner'](10,20,'x')
v2=F.load_v2()
for k in('A_RC_H','A_RC_N','CR'):assert repr(v2[k])==repr(a[k]),k
assert (v2['A_SC'],v2['A_SD'])==(0.712329,0.615068),v2
assert abs((v2['A_SC']-v2['A_SD'])-0.097261)<1e-9
assert a['A_SC']==0.621881 and a['A_SD']==0.547985
# hard error on v2 mismatch
F2=F.SHA256_V2;F.SHA256_V2='0'*64;F._C2=None
try:F.load_v2();raise AssertionError('no error')
except SystemExit as e:assert 'MISMATCH' in str(e)
F.SHA256_V2=F2;F._C2=None
# robot parts of the two table files identical
t1=json.load(open(F.PATH));t2=json.load(open(F.PATH_V2))
for k in t1['table']:
    if not k.startswith('single_shot'):assert t1['table'][k]==t2['table'][k]
for k in('prompt_tokens_histogram_robot_cloud','reference_only_cache_hit_split','context_sent_threshold_prompt_tokens'):assert t1[k]==t2[k]
assert F.table_choice()=='v1'
print('ALL OK');print(F.banner_v2(132,357,'t'))
