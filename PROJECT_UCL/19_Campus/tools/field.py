"""Bundle the existing frame proofs in a single offline photo matching sheet. No web service."""
from pathlib import Path
import json,base64,hashlib
D=Path(__file__).resolve().parents[1]
def generate():
    records=[]
    def get(p):return json.loads((D/p).read_text())
    spots=get('journey/track.json')['frames']
    def append(k,name,tips,fn,code,eye):
        b=(D/fn).read_bytes()
        records.append(dict(code=code,site=k,name=name,tips=tips,eye=[round(u,2)for u in eye],
           img='data:image/jpeg;base64,'+base64.b64encode(b).decode('ascii'),sha=hashlib.sha256(b).hexdigest()))
    for j,title,note in [
        (5,'Gower Street','站在行人通行区域拍向正门。让门房檐口、立柱与远处穹顶同时入画。'),
        (12,'Main Quad','入口内向东看。左右树池和门廊一起入镜，再向门房回拍一张。'),
        (44,'Portico Steps','站在侧梯下方，拍下首级、平台和两侧石墙。记录台阶数及一级的高度。'),
        (55,'Wilkins Building','从平台沿栏杆侧拍，保留上部台阶、柱础和主院。留意平台从哪里转向。'),
        (64,'Portico → Flaxman','从柱廊内侧看向敞开的门洞。让门框、门槛与室内地面同时可见。'),
        (68,'Flaxman Gallery','让中央群像、环形长椅和后墙进同一张图。若允许，再侧拍椅背与地面的关系。'),
        (78,'Flaxman → Donaldson','在最后一段台阶下方拍扶手与拱门，记录台阶数。登上平台后回望。'),
        (84,'Donaldson Reading Room','从长轴入口拍两侧书架、桌排和顶棚。记录一跨内的座位数。')]:
        q=spots[j];append('Bloomsbury',title,note,q['src'],f'116 / {q["frame"]:04d}',q['eye'])
    for k,title,note in [
        (47,'North Cloisters','沿走廊拍两侧柱距，回望通向 Octagon 的一端。'),
        (45,'Jeremy Bentham Room','拍长轴与窗列，从入口反拍门洞和露台。桌椅布置可能随活动变化。'),
        (46,'Garden Room','沿窗台朝端墙拍，再带入窗外的花园地平面。记录窗格数量。'),
        (51,'Student Centre','从中庭下方向上看楼梯转折，带入上下两个休息平台。再从上方回拍同一段栏杆。'),
        (58,'Science Library','在数学藏书区沿书架端头拍向远端墙面。记录柱距与书架排数。'),
        (62,'Archaeology Library','五层空置阅览区。拍窗、桌面与地面，保留一根重复的竖框。'),
        (66,'IOE · Newsam Library','从平台外侧看楼梯采光口。记录上下层栏杆与窗带的相对高度。'),
        (72,'Cruciform Hub','从开敞处拍接待台、顶面和临窗一侧。再从反方向看入口地坪。'),
        (34,'Petrie Museum','优先记录展厅连接处的台阶、柜角与天花。请遵守展馆拍摄规定。'),
        (38,'Grant Museum','从展厅两端相向拍摄，包含楼座底面、柜顶和通道边线。'),
        (88,'Bloomsbury Theatre','获准时从侧门向台口拍摄，带入池座、栏杆和楼座前缘。'),
        (140,'Marshgate','从河对岸拍塔楼与裙房交接，保留河堤栏杆和两端转角。'),
        (152,'One Pool Street','正对北入口，保留柱网、门楣和上方窗列。')]:
        east=k>100;prefix='east/' if east else '';id=k%100
        entry=next(c for c in get(prefix+('data'if east else 'Explore/data')+'/inside.json')['shots'] if c['id']==id)
        append('UCL East' if east else 'Bloomsbury', title,note,prefix+f'thumbs/Inside_{id:02d}.jpg',f'CAM {id:02d}',entry['eye'])
    assert len(records)==21
    html=(D/'tools/field.html.in').read_text().replace('/*SAMPLES*/',json.dumps(records,ensure_ascii=False,separators=(',',':')))
    (D/'Fieldbook.html').write_text(html)
    print('Fieldbook ·',len(records),'positions ·',len(html.encode()),'bytes')
if __name__=='__main__':generate()
