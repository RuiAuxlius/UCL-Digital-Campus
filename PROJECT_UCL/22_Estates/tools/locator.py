"""Geographic key, drawn from the centres of each card's first outline.
Groups are indexing devices, never inferred cross-city pathways.
"""
from html import escape
import math
from catalogue import ROOT
# Label offsets in diagram points. Anchors below are computed in metres.
LABELS={
 'north':(-94,-27),'east':(93,32),'west':(-36,14),'cross':(83,-33),
 'here':(10,-53),'stratford':(34,10),'camden':(-49,6),'cal':(24,-13),
 'fortis':(-28,-16),'mill':(24,-23),'stan':(29,-20),'free':(-28,-8),
 'arch':(32,-20),'old':(46,-11),'shore':(93,2),'may':(-51,15),
 'victoria':(47,12),'wharf':(81,27),'dagenham':(-42,-29),'blakeney':(31,1)}
def locator(d):
    assert set(d['sites'])==set(LABELS)
    frame=d['sites']['north']['frame']
    lon,lat=frame['origin_lon_lat'];ex,ny=frame['m_per_degree']
    px=.027
    def xy(p):
        return (422+(p[0]-lon)*ex*px,422-(p[1]-lat)*ny*px)
    def distance(p):
        w=math.pi/180
        return 12742*math.asin(math.sqrt(math.sin(.5*w*(p[1]-lat))**2+math.cos(w*lat)*math.cos(w*p[1])*math.sin(.5*w*(p[0]-lon))**2))
    def mean(points):return tuple(sum(q)/len(points)for q in zip(*points))
    parts=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 605" role="group" aria-label="按校址分组的伦敦定位图，真北朝上，诺福克另列">
    <style>
      .locator{font:14px -apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif;fill:#244444}
      .locator text{font-weight:560}.locator .quiet{fill:#627777;font-size:12px;font-weight:400}
      .locator .hair{fill:none;stroke:#698983;stroke-width:1.2}
      .locator .marker{stroke:#f3f1e9;stroke-width:2}
      .locator a:hover text,.locator a:focus text{fill:#b35128}
      .locator a:hover path,.locator a:focus path{stroke:#b35128;stroke-width:2}
      .locator .at{paint-order:stroke;stroke:#f7f6f0;stroke-width:6px;stroke-linejoin:round}
    </style>
    <defs><pattern id="locator-grid" width="27" height="27" x="17" y="17" patternUnits="userSpaceOnUse">
      <path d="M27,0H0V27" fill="none" stroke="#d8dacc" stroke-width=".7"/>
    </pattern></defs>
    <g class="locator">
    <rect width="1120" height="605" fill="#f7f6f0"/>
    <rect width="1120" height="605" fill="url(#locator-grid)"/>
    <g fill="none" stroke="#c0c9c0" stroke-dasharray="4 4" stroke-width="1.2">
      <circle cx="422" cy="422" r="135"/>
      <circle cx="422" cy="422" r="270"/>
      <circle cx="422" cy="422" r="405"/>
    </g>
    <text x="430" y="282" class="quiet">5 km</text>
    <text x="430" y="147" class="quiet">10 km</text>
    <text x="831" y="405" class="quiet">15 km</text>
    <g transform="translate(50 42)">
      <text text-anchor="middle" style="font:bold 15px Georgia">N</text>
      <path fill="#955031" d="M0 6 L-8 39 0 32 8 39Z"/>
    </g>
    <g transform="translate(39 566)">
      <text x="0" y="-13" class="quiet">0</text><text x="135" y="-13" text-anchor="end" class="quiet">5 km</text>
      <path d="M0 -7V0H135V-7" stroke="#244444" stroke-width="2" fill="none"/>
      <path d="M27 -6V0M54 -6V0M81 -6V0M108 -6V0" stroke="#244444"/>
    </g>
    <g transform="translate(792 44)">
      <rect width="282" height="127" rx="4" stroke="#d9ccb7" fill="#f6f1e6"/>
      <text x="22" y="29" class="quiet">NORFOLK　/　独立校址，另列</text>
    </g>
    <text x="1081" y="571" class="quiet" text-anchor="end">Wilkins 楼前为原点　·　投影网格 1 km　·　© OpenStreetMap contributors</text>''']
    for ordinal,(k,s) in enumerate(d['sites'].items(),1):
        points=[d['entries'][q]['point']for q in s['entries']]
        centre=mean(points)
        s['average_lon_lat']=[round(v,7)for v in centre]
        s['distance_km']=round(distance(centre),2)
        x,y=xy(centre)if k!='blakeney'else (824,107)
        dx,dy=LABELS[k]
        L='start'if dx>0 else'end'
        a=x+dx;b=y+dy
        t=a+(6 if dx>0 else -6)
        label=escape(s['en'])
        fill={'Bloomsbury':'#af572e','UCL East':'#43669a'}.get(s['grid'],'#1b6660')
        parts.append(f'''<a href="#group-{k}" aria-label="{label}" tabindex="0">
          <title>{label} · {len(points)} 张建筑卡</title>
          <path d="M{x:.2f} {y:.2f} L{a:.2f} {b:.2f}" class="hair"/>
          <circle cx="{x:.2f}" cy="{y:.2f}" r="5.75" fill="{fill}" class="marker"/>
          <text x="{t:.2f}" y="{b+4:.2f}" text-anchor="{L}" class="at"><tspan fill="{fill}">{ordinal:02d}</tspan>　{label}</text>
        </a>''')
        if k=='blakeney':parts.append(f'<text x="860" y="141" class="quiet">距主校区约 {s["distance_km"]:.0f} km</text>')
    parts.append('</g></svg>')
    svg='\n'.join(parts)
    (ROOT/'Region.svg').write_text(svg.replace('href="#group-','href="index.html#group-')+'\n')
    return svg
