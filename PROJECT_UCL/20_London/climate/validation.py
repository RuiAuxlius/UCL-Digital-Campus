"""Publish a bilingual day chart and reproducible evidence ledger from observations.
Use only after laboratory.py controls compare wind day audit. No Blender import."""
import csv,json,re,hashlib,math,html,sys,datetime
from pathlib import Path
from collections import defaultdict
C=Path(__file__).resolve().parent
D=C.parent
O=D/'observatory'
L=D/'logs'
def read(f):return json.loads(f.read_text())
def sha(f):
 with f.open('rb')as src:return hashlib.file_digest(src,'sha256').hexdigest()
def atomic(f,text):
 p=f.with_name(f.name+'.new')
 p.write_text(text,encoding='utf8')
 p.replace(f)
def hh(minutes):
 h,m=divmod(int(minutes),60);return f'{h:02d}:{m:02d}'
def peak(a,k):return max(a,key=lambda r:float(r[k]))
def chart(z,panels,day):
 f=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1380 970" width="1380" height="970" role="img" aria-labelledby="title desc">',
    '<title id="title">光照、表面温度与墙内热流的时差</title><desc id="desc">Daily profiles on two opposing façades in the UCL Main Quad. Simulated half-hourly samples.</desc>',
    '<rect width="1380" height="970" fill="#10191c"/>',
    '<g font-family="Helvetica Neue,Arial,PingFang SC,sans-serif" font-weight="400">']
 add=f.append
 paper='#f4f0e4';muted='#a4b3b5';gold='#f2ba76';blue='#6dd0ce'
 def t(x,y,line,sz=19,hue=paper,pos='start',more=''):
  add(f'<text x="{x}" y="{y}" text-anchor="{pos}" font-size="{sz}" fill="{hue}" {more}>'+html.escape(str(line))+'</text>')
 def line(x,y,X,Y,hue,w=1.,d=''):
  add(f'<path d="M{x} {y}L{X} {Y}" stroke="{hue}" stroke-width="{w}" {d}/>')
 def point(x,y,r,hue):
  add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{hue}"/>')
 t(61,54,'PROJECT UCL     /     BLOOMSBURY     +     FIELD LAB',16,gold,more='letter-spacing="2.8"')
 t(1319,54,day+'     /     UTC',18,muted,'end')
 t(60,124,'两面墙的一天',44)
 t(365,124,'Opposite façades',42,paper,more='font-family="Baskerville,Georgia,serif" font-style="italic"')
 klist=[('north','北翼   North Wing',gold),('south','南翼   South Wing',blue)]
 for (key,label,hue),x in zip(klist,[891,1126]):
  line(x,111,x+33,111,hue,4)
  point(x+16,111,5,hue)
  t(x+45,117,label,18,hue)
 line(60,158,1320,158,'#3c484a')
 left=281;right=1299
 for i,(key,cn,en,unit,steps)in enumerate(panels):
  y0=207+i*219;h=148
  lo=min(float(r[key])for k,_,_ in klist for r in z[k]);hi=max(float(r[key])for k,_,_ in klist for r in z[k])
  q0=math.floor(lo/steps);q1=math.ceil(hi/steps)
  if q1<=q0:q1=q0+1
  def xaxis(tm):return round(left+tm/1440*(right-left),2)
  def yaxis(a):return round(y0+h*(q1-a/steps)/(q1-q0),2)
  for q in range(q0,q1+1):
   y=yaxis(steps*q);line(left,y,right,y,'#667476'if q==0 else'#2e3d3f',1.25 if q==0 else 1.)
   t(left-16,y+6,f'{q*steps:g}',17,muted,'end')
  for j in range(0,25,3):
   x=xaxis(j*60);line(x,y0,x,y0+h,'#324144',1.)
   if i==2:t(x,y0+h+34,hh(j*60),17,muted,'middle')
  t(61,y0+27,cn,24);t(61,y0+54,en,16,muted);t(61,y0+86,unit,20,paper)
  for k,label,hue in klist:
   paths=[(xaxis(int(r['minute_UTC'])),yaxis(float(r[key])))for r in z[k]]
   coords=' '.join(f'{a},{b}'for a,b in paths)
   add(f'<polyline points="{coords}" fill="none" stroke="{hue}" stroke-width="3.3" stroke-linejoin="round" stroke-linecap="round"/>')
   for x,y in paths:point(x,y,2.35,hue)
   p=peak(z[k],key);tm=int(p['minute_UTC'])
   x=xaxis(tm);y=yaxis(float(p[key]))
   point(x,y,6.7,'#10191c');point(x,y,4.7,hue)
   off=-13 if tm>1170 else 13
   t(x+off,y-9,hh(tm),17,hue,'end'if off<0 else'start','paint-order="stroke" stroke-width="5" stroke="#10191c"')
 t(61,824,'UTC',17,muted)
 line(60,867,1320,867,'#3c484a')
 t(61,909,'各点为半小时模拟值。标注为当天各曲线首次达到采样最大值的时刻。内侧热流为正时，热量进入室内。',19)
 t(61,941,'Simulated values at 30-minute intervals. Labels show the first sampled peak. Positive heat flux is into the room.',17,muted)
 add('</g></svg>')
 atomic(C/'Facades.svg','\n'.join(f))
def load():
 d=read(O/'audit.json');a=d['domain']
 assert d['station_data']==sha(O/'stations.csv')
 model=read(L/(a['scene']+'.json'))
 assert model['sha256']==a['source']==read(C/'assets/surface.json')['sha256']
 assert a['geometry']['sha256']==a['source']
 assert all(a['geometry'][k]==sha(C/'assets'/('quad.'+k))for k in ['grid','walls'])
 source=read(L/'solar_browser.json')
 assert source['id']==a['source']and a['alarms']==0 and source['values']==a['samples']*49*3
 z=defaultdict(list)
 for r in csv.DictReader((O/'stations.csv').open(encoding='utf-8-sig')):z[r['key']].append(r)
 assert set(z)==set(a['stations']) and len(z)==8
 for key,rows in z.items():
  assert [int(p['minute_UTC']) for p in rows]==list(range(0,1441,30))
  assert all(int(r['sample'])==a['stations'][key]['i']for r in rows)
 for key in ('dome','west','portico'):
  assert a['stations'][key]['material']==7 and a['stations'][key]['sky']>.015
 assert abs(a['stations']['north']['coord'][2]-a['stations']['south']['coord'][2])<.001
 return z,a,source
def report(log):
 z,a,source=load()
 s=log.read_text()
 model=read(C/'assets/surface.json')
 assert 'Verified geometry '+a['scene']+' '+a['source'] in s
 def hits(pattern):return re.findall(pattern,s,re.M)
 base=hits(r'^Uniform flow max speed-vector error (\S+) m/s density departure (\S+) reset cells (\d+)')[-1]
 slab=hits(r'^Steady homogeneous slab (.*?)\. Exact = (\S+) W/m2, got (\S+) W/m2')[-1]
 bluff=hits(r'^Bluff body test .*?Solid cells (\d+) max speed (\S+),.*?wake (\S+) alarms (\d+)')[-1]
 walls=hits(r'^Address test (\d+) interpolated (\d+) omitted (\d+) reverse (\d+) horizontal (\d+)')[-3:]
 steady=hits(r'^Steady through-flux (\S+) analytical (\S+) W')[-1]
 sun=hits(r'^Sample \d+ .*?direct (\S+) diffuse\+return (\S+) total (\S+)')[:3]
 night=hits(r'^Night exceptions (\d+) / (\d+)')[-1]
 times=hits(r'^UTC12 (\d+) elevation (\S+) bearing (\S+)')[:3]
 assert float(base[0])<.001 and int(base[2])==0 and abs(float(slab[1])-float(slab[2]))<.01
 assert float(bluff[1])==0 and float(bluff[2])<0 and int(bluff[3])==0
 assert float(sun[0][0])>600 and all(float(j[0])==0 for j in sun[1:]) and int(night[0])==0
 assert int(walls[1][0])==a['facets'] and all(int(x[2])==0 for x in walls)
 assert abs(float(steady[0])-float(steady[1]))<.001
 assert len(times)==3 and len(sun)==3 and len(walls)==3
 day=(datetime.date(a['year'],1,1)+datetime.timedelta(days=a['doy']-1)).isoformat()
 def timed(key,k):return hh(peak(z[key],k)['minute_UTC'])
 def amount(k):return float(z[k][0]['SW_daily_kWhm2'])
 panels=[('solar_Wm2','入射短波','Irradiance','W/m²',200),('temp_C','外表温度','Surface temperature','°C',5),('rear_Wm2','内侧热流','Inward heat flux','W/m²',1)]
 chart(z,panels,day)
 table=[]
 for key,rows in z.items():
  r=rows[0]
  high=peak(rows,'temp_C')
  table.append('| '+ ' | '.join([r['station'],r['material'],r['z_m'],r['speed_ms'],f"{amount(key):.3f}",f"{float(high['temp_C']):.2f}",hh(high['minute_UTC']),r['rear_daily_kWhm2']])+' |')
 table='\n'.join(table)
 tab='\n'.join('| '+' | '.join([k,*q])+' |'for k,q in zip(('控制几何','主院','校园'),walls))
 text=f"""# 两面墙的一天

[回到实验室](README.md)　·　[在三维视图中选择位置](../observatory/index.html)　·　[下载八处的读数](../observatory/stations.csv)

同在主院，北翼朝向庭院的一个石墙样点全天收到 {amount('north'):.2f} kWh/m² 短波，正对面的南翼样点为 {amount('south'):.2f} kWh/m²。两个样点的标高均为 {z['north'][0]['z_m']} m。北翼样点的短波峰值出现在 {timed('north','solar_Wm2')}，外表温度在 {timed('north','temp_C')} 到达采样峰值，传到房间一侧的热流峰值则在 {timed('north','rear_Wm2')}。墙体在白天储热，入射短波减弱后仍能向内传热。三个峰值来自不同的物理量。曲线之间的时间差会随墙体构造、遮挡和边界条件改变。

![北翼和南翼的短波、温度与内侧热流](Facades.svg)

## 情景和测点

计算采用 {day} 这一天的太阳几何。所有时刻均为 UTC。输入为 10 m 高度 {a['wind_10m']:.1f} m/s、来向 {a['wind_from']:.0f}° 的风，云量 {100*a['cloud']:.0f}%，室外参考气温 {a['air']:.1f} °C、室内 {a['room']:.1f} °C、深土 {a['ground']:.1f} °C。气象输入全天固定。地面构件的背面是土壤侧，墙和屋顶的背面是房间侧。正号代表热量向背面流出。高度相对局部基准。表中风速为模拟的近表面速度，太阳辐照和温度均为室外表面值。每项数字仅描述这个样点。

| 位置 | 构造 | 高度 m | 风速 m/s | 日短波 kWh/m² | 最高采样温度 °C | 峰值时刻 | 向内净热量 kWh/m² |
|---|---|---:|---:|---:|---:|---:|---:|
{table}

这组曲线来自假设构造的数值实验。穹顶、门廊上方和南门楼的采样点按金属薄板构造计算。南门楼样点取自屋面，避开原先误选的竖向全遮挡点。模型只区分典型干燥构造，没有测量金属厚度、实际保温层或屋内设备。不同构造的辐照相近时，表面温度仍可能不同。

## 同一份几何

- [母版台账](../logs/{a['scene']}.json)与[三张网格的记录](assets/surface.json)对应同一源文件，SHA-256 为 `{a['source']}`。
- 从 {model['input_meshes']:,} 个网格导入 {model['triangles']:,} 个三角形，另读 {model['canopies']:,} 个树冠。空气求解、水平测点和外墙采样的各自分辨率见[网格说明](README.md)。某个采样点的材料由网格实际命中的表面确定。
- [参考日](checks/day/run.json)用 {a['wind_steps']:,} 步求出风场，模拟了 {a['wind_s']:.2f} s 的流动。末段取 {a['wind_samples']} 个速度样本求平均，固定这个对流输入后再推进热时钟。风场起伏没有逐秒预报整天。最大相对密度偏离为 {a['max_density_departure']:.4f}，数值报警 {a['alarms']} 次。
- 热模型先重复这一天 {a['thermal_spin_days']} 次，每 {a['solar_block_min']} 分钟更新一次辐照，每 {a['thermal_dt_s']} 秒推进一次墙体。最终午夜温度的均方根差为 {a['rms_midnight_K']:.5f} K，最大差 {a['max_midnight_K']:.5f} K。日能量平衡比较总蓄热与前后表面净交换，误差的均方根为 {a['rms_energy_balance_kWh_m2']:.7f} kWh/m²，最大值为 {a['max_energy_balance_kWh_m2']:.6f} kWh/m²。积分取求解器内部步长，网页每半小时一帧，因此曲线读出的峰值时间只到半小时。
- [浏览器离线数据测试](../logs/solar_browser.json)逐项解码 {source['values']:,} 个温度、热流和辐照读数，并复核日总量。最高打包误差为 {source['maxAbsError']['C']:.2f} K、{source['maxAbsError']['rear_W_m2']:.2f} W/m² 和 {source['maxAbsError']['W_m2']:.1f} W/m²。该值反映编码误差。现场条件和重建几何带来的误差另须实测。

## 控制算例

| 检验 | 预期 | 本机计算 |
|---|---|---|
| 无障碍均匀流 | 速度应保持 | 最大速度向量误差 {float(base[0]):.6g} m/s，重置 {base[2]} 个格点 |
| 钝体绕流 | 固体内静止，尾流可回流 | {bluff[0]} 个固体格点，最大速度 {bluff[1]} m/s，尾迹测点 {bluff[2]} m/s |
| 0.20 m 均质板 | 两端膜系数 10 W/(m²·K)，导热率 1 W/(m·K)，两端 5/25 °C 时通量 {slab[1]} W/m² | {slab[2]} W/m² |
| 构造墙稳态 | 解析通量 {steady[1]} W/m² | {steady[0]} W/m² |
| 竖直面短波 | 背光、遮挡与夜间直射为零 | 迎光 {sun[0][0]} W/m²，背光 {sun[1][0]}，遮挡 {sun[2][0]}。夜间异常 {night[0]} / {night[1]} |
| 太阳年内变化 | 夏季正午太阳更高 | 年中第 {times[1][0]} 天 12 UTC 为 {times[1][1]}°，第 {times[2][0]} 天为 {times[2][1]}° |

### 从三角面读回墙面值

| 系列 | 墙样点 | 发生插值差异 | 未命中 | 反向仍有命中 | 水平仍有命中 |
|---|---:|---:|---:|---:|---:|
{tab}

控制几何用来检验寻址方向。真实场景有窗洞、相邻柱面及很薄的构件，在表面把法线翻转后也可能查到近处另一面。这里保留反向命中数以及温度或辐照相差 0.01 以上的原位插值数。观测台直接读样点号，三维漫游则按位置和方向查询邻域。靠近转角或跨越不同材质时，建议对照样点表。详见[开口验证](../tests/face_review_aperture.md)、[外表面筛选](../tests/face_review.md)和[本次数值日志](../{log.relative_to(D)}）。

## 重现

在 20_London 目录中，用项目的 Python 环境执行。运行 grid 会按选定源场景重写外表几何。若需要保留自行修改的结果，可先复制 climate、observatory 和 logs 目录。只有图表需要更新时只需最后一行。

```sh
PY=../../.venv/bin/python
"$PY" -Bu climate/laboratory.py build
"$PY" -Bu climate/laboratory.py grid --source {a['scene']}
"$PY" -Bu climate/laboratory.py controls compare wind day audit atlas > logs/experiment.log 2>&1
"$PY" -Bu climate/validation.py logs/experiment.log
```

计算在本机 Apple Metal 上执行。基础算例用于检查程序和边界条件，不能代替现场测温或风速标定。开放街口、走廊、树下与复杂屋面的绝对风速对网格尺度较敏感。风只影响外表对流换热。模拟未包含空气温差反馈、空调或雨后蒸发。
"""
 atomic(C/'Validation.md',text)
 print('Day chart',day,'UTC',a['scene'],len(z),'sites',len(z)*49,'samples')
 for key,rows in z.items():
  print(key, f"{amount(key):.3f}",peak(rows,'temp_C')['temp_C'],*[timed(key,k[0])for k in panels])
if __name__=='__main__':report((D/sys.argv[1]).resolve() if len(sys.argv)>1 else L/'cf_numerics11.log')
