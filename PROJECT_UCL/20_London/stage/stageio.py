"""Bloomsbury Theatre • local file format, score markers and CPU-only I/O.

All time in the source is one-based, at 24 fps. Blender frame 1 = audio 0 s.
Both browser resources are JavaScript globals, containing JSON/string literals
only. The reader below parses the literals as data and never evaluates script.
"""
from pathlib import Path
import base64
import bisect
import hashlib
import json
import math
import struct

HERE = Path(__file__).resolve().parent
LONDON = HERE.parent
WORK = LONDON.parent / '17_Exports/London/Workshop'
CALL = 'Before the Call'
GEOMETRY, MANIFEST = 'geometry.b64.js', 'manifest.js'
HEAD, TAIL = b"window.PIT_DATA='", b"';\n"
META = 'window.PIT_META='
VERTEX = struct.Struct('<3f3hH')
FPS, FRAMES, SAMPLE_RATE = 24, 1008, 48000
ALWAYS = ('house','stalls','circle','stage','piano','well','apron','deck','keyWhite','keyBlack')
REGIONS = {
    'rows': [1, 72],
    'stairs': [73, FRAMES],
    'rail': [361, FRAMES],
    'band': [361, FRAMES],
}


def sha256(path):
    m = hashlib.sha256()
    with path.open('rb') as source:
        while block := source.read(131072):
            m.update(block)
    return m.hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sources(verify=True):
    orchestra = read(LONDON / 'logs/Orchestra.json')
    call = read(LONDON / 'logs/Before_the_Call.json')
    assert call['source_hash'] == orchestra['sha256']
    assert call['rate'] == FPS and call['frames'] == FRAMES
    assert call['test']['music_samples'] == SAMPLE_RATE * FRAMES // FPS
    assert orchestra['verified']['seating'] == [497,545,497]
    assert abs(orchestra['deck']['travel_m'] - call['travel_m']) < 1e-6
    assert [call['from_frame'],call['to_frame']] == [121,312]
    assert call['deck_parts'] == orchestra['deck']['parts'] == 6
    if verify:
        for p, digest in (
            (WORK/'Orchestra.blend', orchestra['sha256']),
            (WORK/(CALL+'.blend'), call['sha256']),
            (LONDON/'score'/(CALL+'.wav'), call['score_sha256']),
        ):
            assert sha256(p) == digest, 'Source has changed since its last audit: '+p.name
    return call, orchestra


def contacts():
    # Contact uses the same micro-timing as video/call.py and score/pianola.py.
    # A hammer attack is a few milliseconds *after* its recorded sample starts.
    out = []
    for row in read(LONDON/'score'/(CALL+'.performance.json')):
        if row['unit'] != 'piano':
            continue
        note = row['n']
        t = row['beat']*.75 + row['delay']
        lead = .0074 if note > 63 else .012
        assert round((t-lead)*SAMPLE_RATE) == row['start_sample']
        out.append(dict(midi=note,frame=round(1+t*FPS,9),seconds=round(t,10),
                        sample=row['start_sample'],velocity=row['vel']))
    return sorted(out, key=lambda item:(item['frame'],item['midi']))


def height(frame):
    # Independent closed form from pit_release.lift_height for integer frames.
    u = min(1.,max(0.,(frame-121.)/191.))
    return 1.196*(1-u*u*u*(10-15*u+6*u*u))


def interpolate(track, frame):
    if not track:
        return 0.
    i = bisect.bisect_right(track,frame,key=lambda key:key[0])
    if not i:
        return track[0][1]
    if i == len(track):
        return track[-1][1]
    x,y = track[i-1]
    xx,yy = track[i]
    return y + (yy-y)*(frame-x)/(xx-x)


def black(midi):
    return midi%12 in (1,3,6,8,10)


def base_manifest(call, orchestra):
    station = read(LONDON.parent/'02_GIS/transform.json')
    # The metre axes and absolute heights are carried through without centring.
    grid = {k:station[k] for k in ('wgs84_lon_lat','metres_per_degree',
        'x_bearing_from_true_north_deg','y_bearing_from_true_north_deg',
        'true_north_xy','geographic_grid','source','attribution')}
    grid.update(units='metres',up='+Z',upstage='+Y',houseRight='+X',
                zDatum='Local campus ground, not an ODN level')
    m = dict(title='Bloomsbury Theatre · Before the Call', version=1,
        sources=[
            dict(name='Orchestra.blend',sha256=orchestra['sha256'],
                 scenes=orchestra['verified']['room_names']),
            dict(name=CALL+'.blend',sha256=call['sha256']),
            dict(name=CALL+'.m4a',sha256=sha256(LONDON/'score'/(CALL+'.m4a')))],
        notes=[
            'Full house geometry in the UCL portico frame. No rebasing.',
            'Curved plan from venue documents. Stops, mechanism and speed are illustrative.',
            'Players’ chairs, instrument layout and lighting are an original stage setting.',
            'The moving keys belong to the onstage concert grand. The pit keyboard is a separate prop.',
            'Seat counts describe the model. Four outer end places in rows A/B are alternatives.',
            'Material values represent linear Principled finishes. Fine procedural texture is approximated.',
            'See research/Pit.md, research/pit_fit.json and research/Recital.md.'],
        grid=grid,
        stage=dict(axisX=-2.018,stageZ=3.187,pitZ=1.142,audienceZ=2.338,wellZ=-1.913,
                   stroke=1.196,opening=12.768,portal=9.13,backY=75.392,
                   apron=dict(y=72.827,radius=20,depth=2.565),
                   deck=dict(y=69.742,radius=23,depth=3.085),
                   grand=[-2.476,76.424,3.189]),
        always=list(ALWAYS), visibility=REGIONS,
        states=[
            dict(id='rows',scene=2,frames=[1,72],cam=2088,audience=545,players=0,
                 z=2.338,also=['rows'],description='A 22 + B 26. Four outer places are optional.'),
            dict(id='empty',scene=3,frames=[73,360],cam=2094,audience=497,players=0,
                 z=[2.338,1.142],also=['stairs'],description='Empty changeover. Move only deck.'),
            dict(id='band',scene=1,frames=[361,1008],cam=2080,audience=497,players=17,
                 z=1.142,also=['stairs','rail','band'],description='Rehearsal arrangement, 17 orchestral chairs.')],
        layout=dict(filename=GEOMETRY,byteOrder='little',stride=VERTEX.size,
                    vertex='float32x3 position at 0, snorm16x3 normal at 12, uint16 material at 18',
                    index='uint32 global after vertex stream. first/count in index units.',
                    transform='column-major mat4. deck: T(0,0,lift) * m. keyWhite/keyBlack: m * Rx(angle).',
                    pose='eye.xyz, aim.xyz, up.xyz, mm. 36 mm horizontal film gate. One sample per source frame.',
                    glow='linear emission RGB multiplied by radiance strength',
                    light='curve contains actual watts. watts is the maximum. Linear interpolation.'),
        motion=dict(fps=FPS,frames=FRAMES,seconds=FRAMES//FPS,rateHz=SAMPLE_RATE,
                    note='Frame = 1 + 24 * seconds. Clamp and linearly interpolate curves. '
                         'Deck in metres above its bottom stop. Keys in radians. '
                         'Attack frame and seconds indicate contact. Sample gives the 48 kHz pre-roll start.',
                    markers=[[1,'Rows A and B'],[73,'Empty deck'],[121,'Lowering'],
                             [312,'Pit level'],[361,'Orchestra'],[865,'Balance rail']],
                    attacks=contacts()))
    assert len(m['motion']['attacks']) == call['piano_attacks']
    return m


def write_payload(dst, *streams):
    # One continuous JS string. Alignment need not coincide with a base64 block.
    digest = hashlib.sha256()
    size = 0
    carry = b''
    with dst.open('wb') as out:
        out.write(HEAD)
        for source in streams:
            source.seek(0)
            while block := source.read(196608):
                digest.update(block)
                size += len(block)
                block = carry + block
                cut = len(block) // 3 * 3
                out.write(base64.b64encode(block[:cut]))
                carry = block[cut:]
        if carry:
            out.write(base64.b64encode(carry))
        out.write(TAIL)
    return dict(bytes=size,sha256=digest.hexdigest())


def decoded(path):
    with path.open('rb') as f:
        assert f.read(len(HEAD)) == HEAD
        left = path.stat().st_size-len(HEAD)-len(TAIL)
        assert left > 0 and left%4 == 0
        while left:
            chunk = f.read(min(left,262144))
            assert chunk
            yield base64.b64decode(chunk,validate=True)
            left -= len(chunk)
        assert f.read() == TAIL


def write_manifest(path, data):
    # One line per compact tuple or record, including matrices and poses.
    def single(key):
        return json.dumps(key,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    def format_value(value,n=0):
        if not isinstance(value,(dict,list)) or not value:
            return single(value)
        if n and (len(value) <= 30 and len(s := single(value)) <= 330):
            return s
        pad = '\n'+' '*n
        if isinstance(value, list):
            rows = [format_value(item,n+2) for item in value]
            return '['+pad+'  '+( ','+pad+'  ').join(rows)+pad+']'
        rows = [single(k)+': '+format_value(v,n+2) for k,v in value.items()]
        return '{'+pad+'  '+(','+pad+'  ').join(rows)+pad+'}'
    path.write_text(META+format_value(data)+';\n',encoding='utf-8')


def manifest(path):
    text = path.read_text(encoding='utf-8').rstrip()
    assert text.startswith(META) and text.endswith(';')
    return json.loads(text[len(META):-1])
