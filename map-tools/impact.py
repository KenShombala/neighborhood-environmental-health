import json,urllib.request as U,urllib.parse as Q
from shapely.geometry import LineString,shape,Point,mapping
from shapely.ops import transform
from concurrent.futures import ThreadPoolExecutor as P
import math
r=json.load(open('/tmp/w/route.json'));la0=32.38;kx=111320*math.cos(math.radians(la0));ky=110900
F=lambda x,y,z=None:((x+88.69)*kx,(y-la0)*ky)
line=transform(F,LineString(r));S='https://services.arcgis.com/cJ9YHowT8TU7DUyn/ArcGIS/rest/services/';T='https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/'
def get(u,**k):return json.loads(U.urlopen(u+'?'+Q.urlencode(k),timeout=30).read())
xs=[p[0] for p in r];ys=[p[1] for p in r];d=.02
env=dict(geometry=f'{min(xs)-d},{min(ys)-d},{max(xs)+d},{max(ys)+d}',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects')
pl=dict(geometry=json.dumps({'paths':[r],'spatialReference':{'wkid':4326}}),geometryType='esriGeometryPolyline',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects')
with P(8) as ex:
    b=ex.submit(get,T+'tigerWMS_Census2020/MapServer/10/query',**env,outFields='GEOID,POP100,HU100',returnGeometry='true',f='geojson')
    tr=ex.submit(get,T+'tigerWMS_Current/MapServer/8/query',**pl,outFields='GEOID,NAME',returnGeometry='false',f='json')
    ws=ex.submit(get,S+'Water_System_Boundaries/FeatureServer/0/query',**pl,outFields='PWS_Name,PWSID,Population_Served_Count',returnGeometry='false',f='json')
    at=ex.submit(get,S+'ATTAINS_Assessment/FeatureServer/1/query',**env,outFields='assessmentunitname,overallstatus',returnGeometry='true',f='geojson')
    fa=[ex.submit(get,f'https://geopub.epa.gov/ArcGIS/rest/services/EMEF/efpoints/MapServer/{i}/query',**env,outFields='primary_name,latitude,longitude',returnGeometry='false',f='json') for i in range(6)]
bl=[(transform(F,shape(f['geometry'])),f['properties']) for f in b.result()['features']];print('blocks',len(bl))
print('len mi',line.length/1609.344)
steps=list(range(0,2700,100));pop=[];hu=[]
for ft in steps:
    z=line.buffer(max(ft,.1)*.3048);p=h=0
    for g,a in bl:
        if g.intersects(z):f=g.intersection(z).area/g.area;p+=f*(a['POP100'] or 0);h+=f*(a['HU100'] or 0)
    pop.append(round(p));hu.append(round(h))
print(pop,hu,sep='\n')
half=line.buffer(804.67)
print('tracts',[a['attributes'] for a in tr.result()['features']]);print('ws',[a['attributes'] for a in ws.result()['features']])
cr=[]
for f in at.result()['features']:
    g=transform(F,shape(f['geometry']))
    if g.intersects(line):
        i=g.intersection(line);pts=[i] if i.geom_type=='Point' else list(i.geoms);cr.append((f['properties'],[(round(q.x/kx-88.69,5),round(q.y/ky+la0,5)) for q in pts if q.geom_type=='Point']))
    elif g.intersects(half):print('within half mile',f['properties'])
print('cross',cr)
fac={}
for i,x in enumerate(fa):
    l=[a['attributes'] for a in x.result()['features']];n=[(a['primary_name'],round(Point(F(a['longitude'],a['latitude'])).distance(line)/1609.344,2)) for a in l if a['latitude'] and Point(F(a['longitude'],a['latitude'])).within(half)];fac[i]=sorted(n,key=lambda q:q[1])
print({k:(len(v),v[:6]) for k,v in fac.items()})
json.dump(dict(pop=pop,hu=hu,mi=line.length/1609.344,tracts=[a['attributes']['GEOID'] for a in tr.result()['features']],cross=[[p['assessmentunitname'],p['overallstatus'],q] for p,q in cr],fac={k:len(v) for k,v in fac.items()},tri=fac[1][:5]),open('/tmp/w/impact.json','w'))
z=lambda m:[[round(x/kx-88.69,5),round(y/ky+la0,5)] for x,y in line.buffer(m,quad_segs=4).simplify(8).exterior.coords]
