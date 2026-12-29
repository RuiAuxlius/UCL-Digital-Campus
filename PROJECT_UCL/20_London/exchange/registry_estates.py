"""Locators for the public UCL Estates area management and library directories.
Line references in the working table belong to our reading notes only. The 
distributed AFM keys use sequential row order, not internal UCL building codes.
No staff contacts, photos, private records, or floor plan data are collected.
"""
AREA='https://www.ucl.ac.uk/estates/our-services/area-facilities-management'
OWNER='https://www.ucl.ac.uk/estates/about-ucl-estates/our-buildings/ucl-buildings-register'
LIB='https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/ucl-libraries'
MAP='https://maps.ucl.ac.uk/downloads/'
SWC='https://www.sainsburywellcome.org/web/content/contact-us'
POLICY='https://www.ucl.ac.uk/library/about-us/policies/library-regulations'
# = linked research/access.json keys; + exterior or approach batch plus map IDs;
# # generic city shell; ? map candidate only; - no stable dedicated match.
# Truncated area codes at Gospel Oak and Here East retained as published.
MANAGED="""
107|WC1N1NN|阿伯丁公寓·Kenton 20|#1394960086
108|WC1N3AZ|亚历山德拉楼·女王广场17–19|+27445198 B20:8
110|WC1E6BT|安德鲁·赫胥黎楼|=huxley
112|WC1E6BT|戈登广场21号后·消声室|-
114|NW19HZ|Ann Stephenson 宿舍·Camden 109|-
115|WC1H0PY|31–34 戈登广场·人类学与考古|=archaeology
117|WC1E6AT|Arthur Tattersall 宿舍·119–131|+48161698 B17:0
118|W1T4QB|阿斯特宿舍·Charlotte 99|=astor
122|WC1H0DS|Bedford Way 26号|+868884091 B09:17-19
124|SS118YW|Belnor·Wickford|-
126|WC1H0EG|边沁楼·Endsleigh 4–8|=laws
128|N29EX|Bernard Johnson·Fortis Green 78|-
129|WC1E6BT|伯纳德·卡茨楼|=garden-room
131|WC1N1LG|Bernard 40号|-
133|WC1H9BT|Bidborough 办公楼·38–50|#368973625
135|NR257AA|Blakeney 海岸旧救生站|-
137|WC1H0AH|剧院·Gordon 15|=theatre,studio,bloomsbury-cafe
139|NW19HZ|Camden 109·平房|-
143|N1C4PF|Camley 103C|-
145|WC1H0BX|Campbell 宿舍东楼·Taviton 5–10|#40253193
146|WC1H0BW|Campbell 宿舍西楼·Taviton 20–24|+40253192 B23:0
147|E145AB|金丝雀码头·加拿大广场1号38与50层|-
149|WC1H9EN|Cartwright 花园·Garden Halls|-
151|RM107FN|达格纳姆·CAVE|-
153|WC1E6BT|中央BSU|-
155|WC1H0NN|中央楼·Upper Woburn 14|=bartlett-library
157|WC1E6BT|查德威克楼|=chadwick
159|WC1N1PF|钱德勒楼·Wakefield 2|#132165777
161|BN411DR|Portslade·Chapel巷1–2|-
163|W1W7EJ|Charles Bell·Riding House 67–73|#40836227
165|WC1E6HX|Chenies 马厩街86–98|+748992329 B18:23
167|WC1H0AJ|克里斯托弗·英戈尔德楼|=chemistry
169|EN63NY|克莱尔厅·Blanche 5|-
171|WC1E6BT|高尔街·静思室|-
173|W1P8BT|考陶尔德楼·Riding House 91|#40836223
175|WC1E6BT|十字楼|=cruciform,cruciform-hub
180|WC1E6BT|达尔文楼|=darwin
182|NW19HZ|Denys Holland 宿舍·Camden 109|-
183|WC1E6BT|DMS沃森楼|=science,science-grid
185|WC1H0AR|戈登广场14号·原Dr Williams馆|=williams
187|WC1H0AX|德雷顿楼·Gordon 30|=economics
192|WC1X8EE|耳科研究所·Gray’s Inn 332|-
194|WC1X8EE|耳科研究所·Gray’s Inn 334–336|-
196|WC1X9JY|耳科研究所·Wicklow 75|-
198|WC1E6BT|埃及学相关用房|-
200|WC1H0EH|Endsleigh Gardens 9–11|?1050325492
202|WC1H0DH|Endsleigh 街14号|-
204|WC1E7JE|工程楼前座|=roberts,engineering-cafe
206|NW12AE|Euston 路169号|#107005572
208|NW12DA|Euston 路222号|+95023723 B17:27
214|WC1E6BT|福斯特庭院|=foster
216|WC1X0HD|Frances Gardner 宿舍·Wren|?136629911
217|WC1E6BT|主门两门房|=front-lodge
222|SW1V1HU|Goldsmid 宿舍·Wilton 广场|-
223|WC1H0PP|戈登楼·广场29号|=gordon-house
225|WC1H0PY|戈登广场31–34与Taviton 14|=archaeology,arch-library
227|WC1H0AG|戈登广场16–18|+557825744,557825743,557825742 B21:17-19
229|WC1H0AW|戈登广场19–21|+557825741,557825740,557825739 B21:20-22
231|WC1H0AG|戈登广场22–26|+557825738,557825737,557825736,557825735 B21:23-26
233|WC1H0PD|戈登广场36–38|+557814835,557814834,557814833 B21:27-29
235|WC1H0PJ|戈登广场48号|+557814844 B21:33
237|WC1H0PN|戈登广场49–51|=americas
239|WC1H0QB|Gordon 街22号|=bartlett
241|WC1H0AY|Gordon 街25号|=union,phineas,gordons,maths
243|NW5|Gospel Oak 仓储|-
245|WC1E6BN|Gower Place 3号|+847530475 B11:2
247|WC1E6BN|Gower Place 23号|-
249|WC1E6AA|高尔街66–72|+42155126 B17:2
251|WC1E6AA|高尔街91号|+131667333 B17:17
253|WC1E6AP|高尔街115–117|+48161698 B17:0
254|WC1E6BP|高尔街134–136·刘易斯楼|=lewis,huntley,mullys,george-farha
260|NW12NU|Hampstead 路62–64|-
262|WC1E6HX|哈特所·Chenies 马厩街51–67|+1392117018,748992328 B18:22
264|WC1E6BT|亨利·莫利楼|+224890376 B16:80
266|E202S|Here East·独立场址|-
268|WC1V6LJ|High Holborn 90号|#102258945
273|W1T5BD|伊恩·贝克宿舍|=ramsay-community
274|NW19HZ|Ifor Evans 宿舍·Camden 109|-
275|CM83YQ|考古所·Eastways 27|-
277|WC1N1PJ|神经学·Wakefield 1|-
279|WC1N3BG|神经学·女王广场12|+28226924 B20:8
281|WC1N3RX|神经学·女王广场23|=queen
283|WC1N3BG|神经学·女王广场33|#804688239
285|WC1N3AR|神经学·女王广场7|+800170200 B20:8
287|WC1N3AR|神经学·女王广场8–11|+125297704 B20:8
289|WC1N3RX|神经学·女王广场22号楼|+800172165 B20:9
291|EC1V9EL|眼科·Ashton楼|-
293|EC1V9EH|眼科·Cayton 17–25|-
295|EC1V9EL|眼科·Bath街讲堂|-
297|EC1V9EL|眼科·Bath街6A|-
299|EC1V9EL|眼科·Bath街6B|-
301|EC1V9EJ|眼科·Wolfson楼|-
303|HA74LP|骨科与肌骨科学·Stanmore|-
305|WC1H0AL|教育学院·Bedford Way 20|=ioe,newsam,ioe-cafe,ioe-concourse,institute-bar
307|WC1N3QS|教育学院·Emerald 23–29|-
309|WC1H0NU|教育学院·戈登广场55–59|#51517611
311|WC1H0NS|教育学院·Woburn 广场10|+557814890 B21:42
313|WC1H0NS|教育学院·Woburn 广场11|+557814886 B21:43
315|WC1H0NS|教育学院·Woburn 广场15|+557814881 B21:47
321|WC1X9EN|James Lighthill 宿舍与门房|#99166486
322|WC1H0DP|John Adams 宿舍·Endsleigh 15–23|-
323|WC1H9BL|John Dodgson 宿舍·Bidborough 24–36|#368973626
324|WC1E6AA|John Tovell 宿舍·高尔街89、93–97|+131667333 B17:17
329|WC1E6BT|凯瑟琳·朗斯代尔楼|=klb,earth
336|WC1X0HD|Langton Close 宿舍|#136629917,329182078
337|WC1H0AH|伦敦纳米中心·Gordon 17–19|+50059831 B16:2
342|WC1E7JG|Malet Place 1–4|-
344|WC1E6BT|Malet Place 工程楼|=making
346|W1T7DN|枫树楼·Tottenham Court 149|#750589882
348|E202AE|斯特拉特福德·马什盖特|=marshgate,east-library,marshgate-food
349|NW19HZ|Max Rayne 宿舍·Camden 109|-
350|WC1E6BT|梅达沃楼|=medawar
352|WC1E6BT|医学研究委员会楼|+875290551 B16:84
354|WC1E6AU|医学院·Huntley 74|-
356|WC1E6BT|医学与解剖楼|=medical,anatomy
358|NW72QS|Mill Hill·三座天文台|-
360|WC1B5BP|Montague街10–11|-
362|EC1V2PD|Moorfields 眼科医院·City路|-
364|WC1E6AU|Mortimer 市场中心|-
366|RH56NT|萨里·空间科学实验室|-
372|WC1E6BT|高尔街·南北临时宿舍|-
374|NW19HZ|Neil Sharp·Camden 109|-
375|N79GU|Caledonian 路465·New Hall|-
376|WC1E6BT|西北翼·原皮尔逊楼|=pearson,geography
382|E202AF|斯特拉特福德·普尔街1号|=ops,ops-halls,ops-cinema
383|WC1N3JD|Ormond楼·Boswell 26–27|-
389|WC1E6DD|保罗·奥戈尔曼楼|=ogorman
391|RM107FN|达格纳姆·PEARL|-
393|NW32PP|汉普斯特德·PEARS楼|-
395|WC1E6BT|物理楼|=physics,physics-labs
397|NW12NJ|Prankerd楼·North Gower 195|#116815549
401|W1P5GB|拉姆齐宿舍|=ramsay,ramsay-food
402|WC1E6JJ|雷恩所·大学街5号|+248989218 B19:39
404|WC1E7JE|罗伯茨楼|=roberts
406|WC1E6DE|洛克菲勒楼及锅炉房|=rockefeller
408|WC1E6HX|罗杰·威廉姆斯楼|+748992327 B18:22
410|NW32PF|皇家自由医院|-
412|W1S4BS|皇家研究院·Albemarle街的部分房间|-
414|WC1H9EZ|鲁宾楼·Tavistock 广场29–30|#51517614
416|WC1B5EH|罗素广场楼·10–12|-
418|OX110QX|哈韦尔·卢瑟福实验室|-
423|W1T4JG|赛恩斯伯里韦尔科姆中心|=swc
425|NW13HZ|Schafer 宿舍·Drummond|#87071672
426|WC1N1AX|药学院·Brunswick 广场|=pharmacy
428|WC1E7HU|伦敦大学议事楼|+-11948662 B08:11-29
430|WC1E6JA|Shropshire楼·Capper 2–20|#218592867
432|WC1E6BT|北翼·斯莱德美术学院|=slade
434|WC1H0AB|Woburn 广场·斯莱德|?1107194844
436|E154LJ|Solar楼·Romford路|-
438|WC1E6BT|南庭临时学习中心|=south-quad
440|WC1E6BT|南翼|=south,graduate,art
442|WC1H0BW|东欧学院·Taviton 16|=ssees
444|WC1H0AE|学生中心|=student-centre,bentham-case,student-support
449|WC1H9JP|Tavistock楼·广场13号|-
451|WC1H9EZ|Tavistock 广场31、34、35|?1361142036,1361142037,1361142039
453|WC1H0BT|Taviton 2–4|#40253196,40253197,40253198
455|WC1E7HB|Torrington Place 1–19|=mullard
457|WC1E7HG|Torrington Place 33–35|+591527747,591527748,591527749 B16:3-5
459|W1T4TJ|Tottenham Court 路90|#148588630
461|W1T7PH|Tottenham Court 路188|=tcr
463|N195UN|Tufnell Park·国家研究中心|-
468|OX110QX|哈韦尔·晶体生长实验室|-
470|WC1N3LH|儿童健康·Camelia Botnar楼|?34019128
472|WC1N1EH|儿童健康·Guilford 30主楼及翼楼|=ich
474|WC1N2AD|儿童健康·Wolfson中心|#32882967
479|N195NF|Whittington医院主楼与Highgate翼|-
481|WC1X9HL|Wicklow 街44号|-
483|WC1X9JY|Wicklow 街77号|-
485|WC1E6BT|威尔金斯楼与露台|=wilkins,main-library,jbr,refectory,terrace
487|EC2A2BB|Wilson 街69号|-
493|WC1N1DZ|扎耶德研究中心|#81405890
"""
NOTES={
 107:'大楼背景体量不能定位校方租用单元。',
 115:'仅考古学院选区。不可扩展为整栋人类学办公区。',
 117:'门牌范围与115–117同属一段连续的立面。',
 122:'教育学院关联外壳，不等于为26号单独做了可入房间。',
 129:'仅花园厅与周边。场馆另有 Wilkins South Cloisters 的活动地址。',
 135:'诺福克郡野外地点，超出两幅校园场景。',
 146:'Campbell楼体在B23，另有B14的临街铺装。未做宿舍内部。',
 165:'仅对应部分临街陈列，不能逐户确认。',
 171:'管理页只提供高尔街。学生中心另有静思室场景，无法据此认定同址。',
 185:'历史复原，不能据旧名判断当前馆舍运营。',
 194:'管理页名称与地址字段门牌不一致，未自动并入332号。',
 198:'仅院系名称无法确认和 Petrie 展厅是同一房间。',
 225:'31–34 的考古学院可入。14 Taviton 的内部未核，和人类学/考古行共用一处楼体。',
 231:'选区为22至25号。26号只保留底图线索，不把整排计为可入。',
 237:'50和51有局部室内。49仅临街，见B21的第34号集合。',
 241:'学联和数学系分层。E28 与物理楼另有出入口。',
 249:'66–72 号西立面与 Malet Street 宿舍分开。',
 251:'只查到整排建筑，不以单门牌定位。',
 253:'本模型合并表现115–131号的街面。',
 262:'仅外观，门牌51、67附近的对应有推断。',
 266:'Here East 独立于 Marshgate 和 One Pool Street。未建专门地址。',
 273:'Ramsay与Ian Baker共用研究项，后者只选公共室内片段。',
 281:'对齐23号。机构表和图书馆目录中的邮编末段不一致，不由邮编推断不同建筑。',
 291:'眼科联合馆涉及同一街段，未据此将院区楼栋合并。',
 342:'B16 中名为 Malet Place houses 的三组实际按 Torrington Place 33–35 号建模，未当作此处的独立证据。',
 348:'图书馆服务使用 Sidings Street，设施页作 Siding Street。按建筑名关联。',
 356:'两座教学空间合见一行，分别保留位置。',
 406:'Grant 馆有可达路径。未复原整楼及附属机房。',
 423:'机构联系页与OSM标注25 Howland Street，管理页显示5号。取机构公布的25号。',
 428:'校区环境建筑，未用整个伦敦大学的议事楼证明UCL的使用面积。',
 444:'按建筑名和27–28号核对，图书馆与设施页的邮编存在差异。',
 457:'门牌按旧登记和地图。04_Scripts/central.py 为三个轮廓建了临街立面，集合沿用了 Malet Place 的名称。',
 470:'相近命名只作为候选，不认作已核实的整栋楼。',
 472:'只对齐30号和图书馆可达片段，未完成所有附翼。',
 485:'包含若干互相嵌套的建筑和活动空间。'
}
# Library services page has 17 headings including the Student Centre and
# Special Collections. It is a separate service list, not a building count.
LIBRARIES="""
巴特利特建筑图书馆 bartlett-library 155
十字楼学习中心 cruciform-hub 175
儿童健康研究所图书馆 ich 472
考古学院图书馆 arch-library 225
教育学院图书馆 newsam 305
眼科联合图书馆 - 291
语言与言语科学图书馆 - 159
主图书馆 main-library 485
女王广场图书馆 queen 281
皇家自由医院医学图书馆 - 410
药学院图书馆 pharmacy 426
斯拉夫与东欧研究学院图书馆 ssees 442
科学图书馆 science 183
特藏服务·多址 - 0
学生中心 student-centre 444
东校区图书馆 east-library 348
惠廷顿医疗图书馆 - 479
"""
# The earlier coverage file is evidence of 31 named targets. Inherited status,
# camera numbers and hashes no longer apply to the current release.
PREVIOUS={
 'B01':'quad wilkins main-library','B02':'jbr','B03':'garden-room','B04':'cruciform cruciform-hub',
 'B05':'student-centre','B06':'science','B07':'arch-library','B08':'ioe newsam','B09':'petrie','B10':'rockefeller',
 'B11':'theatre','E01':'marshgate','E02':'ops','P01':'physics','P02':'klb','P03':'roberts',
 'P04':'slade','P05':'bartlett','P06':'bartlett-library','P07':'ssees','P08':'pharmacy','P10':'queen','P11':'ich'
}
