import json,urllib.request as U
i=json.load(open('/tmp/w/impact.json'))
d=json.loads(U.urlopen('https://data.cdc.gov/resource/yjkw-uj5s.json?countyfips=28075&$limit=500&$select=tractfips,totalpop18plus,casthma_crudeprev').read())
f=lambda l:sum(float(r['casthma_crudeprev'])*int(r['totalpop18plus']) for r in l)/sum(int(r['totalpop18plus']) for r in l)
a=[r for r in d if r['tractfips'] in i['tracts']];print(len(a),len(i['tracts']),f(a),f(d))
r=json.load(open('/tmp/w/route.json'))
P=dict(name='Proposed Pipeline',year=2028,town='Meridian',at=dict(lat=32.379,lon=-88.697),mi=round(i['mi'],2),route=r,pop=i['pop'],hu=i['hu'],cross=i['cross'],sites=[i['fac'][str(k)] for k in range(6)],tracts=len(a),asthma=round(f(a),1),county=round(f(d),1))
json.dump(P,open('/tmp/w/project.json','w'),separators=(',',':'));print(P)
