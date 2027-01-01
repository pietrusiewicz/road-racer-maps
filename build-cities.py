"""Run inside road-racer-maps: python build-cities.py /path/to/warminsko-mazurskie-261231.osm.pbf"""
import osmium,math,sys,json,hashlib,gzip,pathlib
P=pathlib.Path
source=P(sys.argv[1])
sha=lambda b:hashlib.sha256(b).hexdigest()
encode=lambda d:json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()
version='osm-20261231-v2'
origin=json.loads((P('packs/osm-20261230-v1/mazury-sample/manifest.json')).read_text())['dataset']
origin.update(bytes=source.stat().st_size,sha256=sha(source.read_bytes()),timestamp=osmium.io.Reader(str(source)).header().get('osmosis_replication_timestamp'),source='https://download.geofabrik.de/europe/poland/warminsko-mazurskie/warminsko-mazurskie-261231.osm.pbf')
cat=json.loads(P('catalog.json').read_text())
n=32768
def tile(x,y):
 return int(n*(x+180)/360),int(n*(1-math.asinh(math.tan(math.radians(y)))/math.pi)/2)
def ll(i,j):
 return i*360/n-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*j/n))))
layers=['segments','nodes','polygons','roundabouts']
cells={}
regions=[]
for key,name,start,height in [('elblag','Elbląg',[19.407,54.158],14),('gizycko','Giżycko i okolice',[21.768,54.039],15)]:
 x,y=tile(*start)
 x-=7;y-=7
 west,north=ll(x,y);east,south=ll(x+14,y+height)
 cells.update({(i,j):{k:[] for k in layers} for i in range(x,x+14) for j in range(y,y+height)})
 regions.append((key,name,start,x,y,height,[west,south,east,north]))
class Handler(osmium.SimpleHandler):
 def way(self,w):
  road='highway' in w.tags
  building='building' in w.tags
  if not (road or building) or len(w.nodes)<2:return
  f=w.nodes[0]
  if not f.location.valid() or not any(a-.1<f.lon<c+.1 and b-.1<f.lat<d+.1 for *_,(a,b,c,d) in regions):return
  pts=[(v.ref,round(v.lon*1e7),round(v.lat*1e7)) for v in w.nodes if v.location.valid()]
  if len(pts)!=len(w.nodes):return
  tags={k:v for k,v in w.tags if len(v)<=240 and k in 'highway name ref building building:levels height roof:shape access vehicle motor_vehicle motorcar motorcar:conditional motor_vehicle:conditional access:conditional oneway:conditional service junction oneway layer bridge tunnel maxspeed'.split()}
  if road:
   for i,((a,x,y),(b,u,v)) in enumerate(zip(pts,pts[1:])):
    if a==b:continue
    for t in {tile(x/1e7,y/1e7),tile(u/1e7,v/1e7)}:
     if t in cells:cells[t]['segments'].append([w.id,i,a,b,x,y,u,v,tags])
  if building or tags.get('junction')=='roundabout':
   for t in {tile(x/1e7,y/1e7) for _,x,y in pts}:
    if t in cells:cells[t]['polygons' if building else 'roundabouts'].append([w.id,[a for a,x,y in pts],[v for a,x,y in pts for v in (x,y)],tags])
Handler().apply_file(str(source),locations=True,idx='flex_mem')
for key,name,start,x,y,height,coverage in regions:
 root=P('packs')/version/key
 m=dict(schema='rr-map-pack-v1',dataset=origin,zoom=15,coverage=coverage,chunks={})
 total=0
 for i in range(x,x+14):
  for j in range(y,y+height):
   tileid=f'15/{i}/{j}'
   cell=cells[i,j]
   raw=encode(dict(schema=m['schema'],tile=tileid,**cell));blob=gzip.compress(raw,mtime=0)
   assert len(raw)<2000000 and len(blob)<600000
   path='tiles/'+tileid+'.json.gz'
   (root/path).parent.mkdir(exist_ok=True,parents=True);(root/path).write_bytes(blob)
   m['chunks'][tileid]=dict(path=path,bytes=len(blob),rawBytes=len(raw),sha256=sha(blob),rawSha256=sha(raw),counts={k:len(cell[k]) for k in layers})
   total+=len(blob)
 blob=encode(m);(root/'manifest.json').write_bytes(blob)
 row=dict(id=key,name=name+' · prostokąt ok. 10 × '+('10' if height==14 else '11')+' km',manifest='/road-racer-maps/'+str(root)+'/manifest.json',bytes=total+len(blob),manifestBytes=len(blob),manifestSha256=sha(blob),coverage=coverage,start=start)
 cat['regions']=[r for r in cat['regions'] if r['id']!=key]+[row]
 print(row)
P('catalog.json').write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
