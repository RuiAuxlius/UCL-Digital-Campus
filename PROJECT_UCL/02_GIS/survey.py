#!/usr/bin/env python3
"""Local architectural grid from the included OpenStreetMap snapshot.
No third party libraries. See README.md for data licence and coordinate choices.
"""
import argparse, datetime, hashlib, json, math, pathlib, urllib.request
from xml.etree import ElementTree as ET
from math import cos, sin, sqrt, radians, pi
ROOT=pathlib.Path(__file__).resolve().parent
BBOX="-0.1360,51.5223,-0.1300,51.5268"
URL="https://api.openstreetmap.org/api/0.6/map?bbox="+BBOX
OSM=ROOT/"campus.osm"
A=6378137.; E2=0.0066943799901413165
# Front centre inferred from the mapped middle door at axis point as an offset.
BASE=(-0.1336171,51.5246916)
YAW=34.3
B=radians(YAW)
def scale(lat):
    """Ground metres per degree at latitude, WGS84 ellipsoid."""
    f=1-E2*sin(radians(lat))**2
    return pi/180*A*cos(radians(lat))/sqrt(f),pi/180*A*(1-E2)/f**1.5
def raw_inverse(x,y,origin=BASE):
    s,t=scale(origin[1])
    return origin[0]+(x*sin(B)+y*cos(B))/s,origin[1]+(-x*cos(B)+y*sin(B))/t
ORIGIN=raw_inverse(-0.20,-6.50)
def geographic(x,y):
    return raw_inverse(x,y,ORIGIN)
def local(lon,lat):
    m,n=scale(ORIGIN[1]);east=(lon-ORIGIN[0])*m;north=(lat-ORIGIN[1])*n
    return (east*sin(B)-north*cos(B),east*cos(B)+north*sin(B))
def xy(point):return [round(k,3) for k in local(*point)]
def tags(item):return {t.get('k'):t.get('v') for t in item.iter('tag')}
def read_snapshot():
    root=ET.parse(OSM).getroot()
    nodes={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in root.iter('node')}
    for point in nodes.values():
        check=geographic(*local(*point)); assert max(abs(a-b) for a,b in zip(point,check))<1e-10
    return root,nodes
def output(filename,data):
    (ROOT/filename).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def extract():
    root,nodes=read_snapshot()
    meta={'source':'© OpenStreetMap contributors, ODbL 1.0','attribution':'https://www.openstreetmap.org/copyright',
          'url':URL,'snapshot_sha256':hashlib.sha256(OSM.read_bytes()).hexdigest(),
          'units':'metres, local ground plane, no elevation data','wgs84_lon_lat':ORIGIN,
          'metres_per_degree':scale(ORIGIN[1]),'x_bearing_from_true_north_deg':145.7,
          'y_bearing_from_true_north_deg':55.7,'true_north_xy':[-cos(B),sin(B)],
          'origin_description':'Portico front shaft row centre, inferred at x=-0.2,y=-6.5 relative to mapped threshold',
          'geographic_grid':'WGS 84 / local linearized east–north, rotated to Wilkins axis. Not EPSG:27700.',
          'uncertainty':'C for locations estimated from OSM. Numeric precision does not establish positional accuracy.'}
    output("transform.json",meta)
    buildings=[];lawns=[];trees=[];routes=[];detail=[];context=[];roads=[];points=[]
    keynames={90021958:'Front Lodge • north',90021966:'Front Lodge • south',863414333:'Flaxman rotunda / roof circle',863414326:'Portico gable (roof outline)',863414331:'Main Library / east return',877709709:'North Junction',877709712:'Octagon core',863409202:'Cruciform central entry'}
    keyids=[680050665,847530485,50059489,50059492,50059493,50059498,4960709,4960711,90021958,90021966,90022990,863414333,863414326,863414331,877709709,877709712,877709713,877709714,877709715,863409196,863409202]
    for w in root.iter("way"):
        i=int(w.get('id')); t=tags(w)
        coords=[xy(nodes[n.get("ref")]) for n in w.iter('nd')]
        if not coords:continue
        name=t.get('name',keynames.get(i,""))
        row={"id":i,"name":name,"xy":coords,"updated":w.get('timestamp','')[:10]}
        if coords[0]==coords[-1] and len(coords)>3:row['xy']=coords[:-1];row['closed']=True
        else:row['closed']=False
        props={k:t[k] for k in ('building','building:levels','building:part','building:min_level','roof:shape','roof:levels','old_name','highway','natural','surface','barrier','landuse','height','leisure','water') if k in t}
        row.update(props)
        if i in keyids:buildings.append(row)
        if any(abs(x)<60 and -70<y<8 for x,y in coords):
            if t.get('landuse')=='grass':lawns.append(row)
            elif t.get('highway') and t.get('indoor')!='yes':routes.append(row)
            elif t.get('barrier'):detail.append(row)
        if any(abs(x)<275 and -198<y<270 for x,y in coords):
            if t.get('building') and t.get('building')!='no' or 'building:part' in t or t.get('leisure') in ('park','garden') or t.get('landuse')=='grass':
                context.append(row)
            if t.get('highway') in ('primary','secondary','tertiary','residential','unclassified','trunk','pedestrian','living_street','service','cycleway','footway') and t.get('indoor')!='yes' and 'level' not in t:roads.append(row)
    for n in root.iter('node'):
        i=int(n.get('id'));t=tags(n);x,y=xy(nodes[str(i)])
        if abs(x)>58 or y<-76 or y>9:continue
        row={'id':i,'xy':[x,y],'updated':n.get('timestamp','')[:10]}
        if t.get("natural")=="tree" and abs(x)<51 and -64.4<y<6.5:
            s=t.get('taxon','').lower()
            row['species']='Ginkgo biloba' if 'gingk' in s else 'Tilia × europaea' if 'tilia' in s else 'unknown'
            row['taxon_as_mapped']=t.get('taxon')
            trees.append(row)
        if any(k in t for k in ('entrance','artwork_type','natural','barrier','highway','amenity')):
            row2=dict(row);row2.update({k:t[k] for k in ('name','entrance','artwork_type','natural','barrier','highway','amenity') if k in t})
            points.append(row2)
    output('main_quad.json',dict(metadata=meta,buildings=buildings,lawns=lawns,trees=trees,routes=routes,barriers=detail,points=points))
    output('campus_context.json',dict(metadata=meta,polygons=context,routes=roads))
    print("origin",ORIGIN,"features",len(buildings),len(lawns),len(trees),len(context),len(roads))
    print("Round-trip OK:",len(nodes),"nodes; max. accepted angular discrepancy 1e-10°")
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--download-new',action='store_true',help='Download a separate OSM snapshot for review; never overwrite the original.')
    arg=p.parse_args()
    if arg.download_new:
        target=ROOT/("campus-"+datetime.datetime.now().strftime("%Y%m%dT%H%M%S")+".osm")
        req=urllib.request.Request(URL,headers={'User-Agent':'UCL architectural references / noncommercial study'})
        with urllib.request.urlopen(req,timeout=60) as r:target.write_bytes(r.read())
        print("Review newer file before replacing preserved snapshot:",target)
    extract()
