"""Readable audit from all 171 IDs, with the prior state intact."""
import json
from catalogue import ROOT,G
def audit():
    r=json.loads((G/'register.json').read_text());slots=r['records']
    words=['# UCL 22 · 设施管理行与三维外观对照\n',
           '前卷状态保持原样。先列原未定与候选，再列提供了新外观的街区体量，最后保留其余记录。名称只作识别，带 A、B、C 的链接是卡级证据强度。点击编号可回到交互图集查看相关条目和前卷链接。\n',
           '[建筑卡](index.html) · [证据等级](README.md) · [原登记](../00_Project_Management/LONDON_REGISTRY.md) · [参考文献键](sources/references.tsv)\n']
    assigned=[]
    for label,select in [
        ('候选待核',lambda v:v['state']=='候选待核'),('未建立对应',lambda v:v['state']=='未建立对应'),
        ('原街区体量有新卡',lambda v:v.get('entry')and v['state']=='街区体量'),
        ('沿用前卷',lambda v:v['status']=='沿用前卷')]:
        items={i:v for i,v in slots.items()if select(v)}
        words.extend(['## '+label+' · '+str(len(items))+' 行\n','|原 ID|原登记简题|原状态|本卷结果|依据及边界|','|---|---|---|---|---|'])
        for i,v in items.items():
            assigned.append(i);k=v.get('entry');e=r['entries'].get(k,{})
            name=v['title'].replace('|',' / ')
            link=v['status']
            if i=='A107':link='[专题补建 · 1–4 Malet Place](../20_London/fronts/Malet.md)'
            if i=='A114':link='[专题补建 · 74 Huntley Street](../20_London/fronts/index.html)'
            if k:link='['+e['grade']+' · '+e['en']+'](index.html#'+k+')'
            note=e.get('note',v.get('explanation',v.get('note',''))).replace('|',' / ')
            if i in ('A004','A034'):
                link='[专题补建 · Gordon Square](../20_London/fronts/Gordon.md)'
                note=('21 号后的 L 形建筑按位置和校图复原外壳。' if i=='A004'else'18 与 19 号后增建 Hut 34 组合外壳，静思室在内的边界仍未确定。')
                note+='[对应依据](../20_London/research/Square/Trace.md)。'
            keys=' '.join(e.get('refs',v.get('refs',[])))
            words.append(f"|[{i}](index.html#{i})|{name}|{v['state']}|{link}|{note} {keys}|")
        words.append('')
    assert len(assigned)==len(set(assigned))==171
    (ROOT/'Crosswalk.md').write_text('\n'.join(words)+'\n',encoding='utf-8')
if __name__=='__main__':audit()
