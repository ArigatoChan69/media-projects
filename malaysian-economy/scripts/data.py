import csv,json
def read(name):return list(csv.DictReader(open('research/'+name+'.csv')))
rows=[]
def add(key,period,value,unit,src):
 rows.append([key,period,value,unit,src]);return value
infl={(r['date'],r['division']):float(r['inflation_yoy']) for r in read('cpi_2d_inflation') if r['inflation_yoy']}
cpi={r['date']:float(r['index']) for r in read('cpi_2d') if r['division']=='overall' and '2021-11'<=r['date']<'2026-12'}
assert len(cpi)==61
series=[]
for d,x in cpi.items():
 add('CPI',d[:7],x,'2010=100','C'); add('headline',d[:7],infl[d,'overall'],'pct YoY','C')
 series.append([d[:7],x,infl[d,'overall'],add('cost100',d[:7],round(100*x/124,2),'MYR for Nov 2021 RM100 basket','calc C'),add('power100',d[:7],round(12400/x,2),'Nov 2021 MYR','calc C')])
gdp=[add('real GDP',r['date'][:7],float(r['value']),'pct YoY quarter starting','G') for r in read('gdp_qtr_real') if r['series']=='growth_yoy' and r['date']>='2021-01']
assert gdp[-1]==5.5 and series[-1][3:]==[110.97,90.12]
def demand(k):return next(float(r['value']) for r in read('gdp_qtr_real_demand') if r['series']=='growth_yoy' and r['date']=='2026-07-01' and r['type']==k)
cap=add('fixed investment','2026Q3',demand('e3'),'pct YoY','G')
cons=add('private consumption','2026Q3',demand('e1'),'pct YoY','G')
cats=[add(n,'2026-11',infl['2026-11-01',k],'pct YoY','C') for k,n in [('01','food and beverages'),('04','housing and utilities'),('07','transport')]]
w=add('formal citizen median wage','2026-06',3000,'MYR/month','W')
wg=add('formal citizen median wage growth','2026-06',4.8,'pct YoY','W')
pr=infl['2026-06-01','overall'];real=add('approx real median growth','2026-06',round(100*((100+wg)/(100+pr)-1),2),'pct YoY','calc W C')
for line in '''nominal GDP,2026Q3,578.7,MYR bn,G
real GDP SA,2026Q3,1.5,pct QoQ,G
manufacturing,2026Q3,7.7,pct YoY,G
core inflation,2026-11,1.6,pct YoY,C
unemployment,2026-10,3.0,pct,L
output per hour,2026Q3,4.4,pct YoY,P
FDI net inflows,2026Q3,14.3,MYR bn,F
OPR,2026-11-05,2.75,pct,B
household debt,2026-06,83.2,pct GDP,H
federal debt,2026-06,63.1,pct GDP,H
fiscal deficit estimate,2026,3.6,pct GDP,H
GDP per capita,2025,13139.50,current USD,U
Gini,2024,0.390,ratio,I
goods exports,2026-11,236.89,MYR bn,T
goods trade,2026-11,431.81,MYR bn,T
approved investments,2026 Jan-Sep,350.4,MYR bn,A'''.splitlines():rows.append(line.split(','))
for r in read('wages'):
 if r['date'][5:7]=='06' and (r['sex'],r['ethnicity'],r['age'])==('both','overall','overall'):
  add('formal median June levels',r['date'][:7],int(r['wages_median']),'MYR/month','W')
  add('formal employees',r['date'][:7],int(r['employees']),'individuals','W')
  add('June wage in June 2022 prices',r['date'][:7],round(int(r['wages_median'])*127.4/cpi[r['date']],2),'June 2022 MYR','calc W C')
for item in [
 ('federal expenditure revised estimate','2026',444.1,'MYR bn','H'),
 ('goods imports','2026-11',194.92,'MYR bn','T'),
 ('trade surplus','2026-11',41.97,'MYR bn','T'),
 ('FX bid','2026-12-31 08:00 MYT',4.1650,'MYR/USD','X'),
 ('FX ask','2026-12-31 08:00 MYT',4.1760,'MYR/USD','X'),
 ('Gini','2022',.404,'ratio','I'),
 ('real median from levels','2026-06',round(100*((3000/2864)/(137.1/134.5)-1),2),'pct YoY','calc W C'),
 ('RON95 unsubsidised','2026-12-31 to 2027-01-06',3.37,'MYR/L','E'),
 ('RON95 subsidy eligible','2026-12-31 to 2027-01-06',1.38,'MYR/L','E')]:add(*item)
with open('exports/Verified_Economic_Data.csv','w') as f:
 out=csv.writer(f);out.writerow(['indicator','period','value','unit','source']);out.writerows(rows)
json.dump(dict(man=next(float(r['value']) for r in read('gdp_qtr_real_supply') if r['series']=='growth_yoy' and r['date']=='2026-07-01' and r['sector']=='p3'),series=series,gdp=gdp[-5:],cap=cap,cons=cons,cats=cats,w=w,wg=wg,pr=pr,real=real),open('timeline/data.json','w'))
