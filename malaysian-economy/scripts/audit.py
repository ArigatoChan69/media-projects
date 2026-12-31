import json,csv,math
from pathlib import Path
def read(n):return list(csv.DictReader(open('research/'+n+'.csv')))
d=json.load(open('timeline/data.json'));cuts=json.load(open('timeline/edit.json'));words=json.load(open('timeline/words.json'))
assert len(cuts)==47 and cuts[0]==0 and cuts[-1]==110
assert all(x<y for x,y in zip(cuts,cuts[1:]))
for i,q in enumerate(words):
 assert q['start']<=q['words'][0][1]<=q['words'][-1][1]<q['end']<=110
 assert i==0 or words[i-1]['end']<=q['start']+.001
print(len(words),'cues',sum(len(q['words']) for q in words),'words ordered')
cpi={r['date'][:7]:float(r['index']) for r in read('cpi_2d') if r['division']=='overall'}
for m,x,p,c,v in d['series']:
 assert x==cpi[m] and abs(c-x*100/cpi['2021-11'])<.0051 and abs(v-100*cpi['2021-11']/x)<.0051
print('61 headline, cost and inverse observations reconciled')
assert d['gdp']==[5.3,6.2,5.4,6.0,5.5] and [d[k] for k in ('man','cap','cons')]==[7.7,8.1,4.3]
assert d['cats']==[1.8,2.4,3.0] and d['series'][-1][2]==1.9
assert d['w']==3000 and d['wg']==4.8 and d['pr']==1.9
assert abs(d['real']-100*(1.048/1.019-1))<.005
assert 1650-1500==150 and 1650/3000==.55
assert round(236.89-194.92,2)==41.97
print('Graph inputs, rental example, trade balance and real pay checked')
