"""查新主入口。默认脱网回放，可用 --live 在隔离目录重新检索。"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
import json
import math
import re
import statistics as st
import subprocess
import sys
from urllib.parse import quote_plus

import agent
import analyze

HERE = agent.HERE
BRANCHES = [('evidence','topic.json',9,'低光增强'),('efficiency','replay.json',10,'扩散加速'),
            ('targeted','target.json',7,'同模型及邻域')]
PIN = "https://github.com/leoizigong/MR-Illuminate/blob/e3ee5735f61e8e2329c3eab7387a08441137c134/"


def paired(folder=HERE/'samples'):
    pairs = {}
    for split, n, modes in [('v1',15,{'base','pre','projected'}),('v2',100,{'base','projected'})]:
        with (folder/(split+'.csv')).open(encoding='utf8') as f:
            groups=defaultdict(dict)
            for r in csv.DictReader(f):
                name,m=r['name'],r['method']
                if m in groups[name] or m not in modes or r['repeat']!='0':
                    raise ValueError('重复或未知分支')
                if not re.fullmatch('[0-9a-f]{64}',r['sha256']):
                    raise ValueError('缺少有效输出摘要')
                for k in ('peak_MiB','seconds'):
                    r[k]=float(r[k])
                    if not math.isfinite(r[k]) or r[k]<=0:
                        raise ValueError('时间或显存无效')
                if m!='base' and (r['hits'],r['stored'],r['fallbacks'])!=('225','225','0'):
                    raise ValueError('复用条件或计数变化')
                groups[name][m]=r
            if len(groups)!=n or any(set(g)!=modes for g in groups.values()):
                raise ValueError('缺少配对记录')
            pairs.update({(split,name):g for name,g in groups.items()})
    return pairs


def experiment(pairs):
    text=['|划分|对照|张数|与基线哈希一致|平均时间，秒|峰值，MiB|',
          '|---|---|---:|---:|---:|---:|']
    for split,label in [('v1','LOLv1'),('v2','LOLv2-Real'),('','合并')]:
        groups=[v for (s,_),v in pairs.items() if not split or s==split]
        for m in ('base','pre','projected'):
            if not all(m in g for g in groups):
                continue
            same=sum(g[m]['sha256']==g['base']['sha256'] for g in groups)
            sec=st.mean(g[m]['seconds'] for g in groups)
            peak=max(g[m]['peak_MiB'] for g in groups)
            text.append(f'|{label}|{m}|{len(groups)}|{same}|{sec:.4f}|{peak:.2f}|')
    groups=list(pairs.values())
    delta=[g['base']['seconds']-g['projected']['seconds'] for g in groups]
    effect=100*st.mean(delta)/st.mean(g['base']['seconds'] for g in groups)
    mem=lambda m:max(g[m]['peak_MiB'] for g in groups)
    gain=1000*st.mean(g['pre']['seconds']-g['projected']['seconds'] for g in groups if 'pre' in g)
    same=sum(g['projected']['sha256']==g['base']['sha256'] for g in groups)
    matched=all(len({x['sha256'] for x in g.values()})==1 for g in groups)
    result='所有已测分支的解码像素摘要一致。' if matched else '**出现像素摘要差异，撤回等价结论。**'
    text.extend(['',f'{result} projected 与 base 一致 {same}/{len(groups)} 张，快于基线 {sum(x>0 for x in delta)} 张。平均耗时降幅 {effect:.2f}%，配对时间差中位数 {1000*st.median(delta):.2f} ms，峰值已分配显存减少 {mem("base")-mem("projected"):.2f} MiB。',
       '',f'在 LOLv1 上，pre 减去 projected 的平均耗时差仅 {gain:.2f} ms。两者都在读取后释放缓存。缺少只释放而不跳算的对照，不能将全部收益归给投影复用或释放中的某一项。'])
    return '\n'.join(text),matched


def risk(cards):
    for row in cards:
        if len(row)!=7 or not re.fullmatch('[YN?]{4}',row[-1]):
            raise ValueError('技术特征记录格式异常')
    hits=[row[1] for row in cards if row[-1]=='YYYY']
    if hits:
        return '发现覆盖全部四项的来源，暂停创新主张并复核原文。'+'、'.join(hits)
    return '已核对的单一来源中，尚未确认同时公开第 3 节的四个条件的记录。未核实的细节仍可能构成反例。'


def make(root):
    runs=[(name,agent.read(root/name/'search.json')) for name,_,_,_ in BRANCHES]
    records=analyze.rank(runs)
    if not records:
        raise ValueError('没有检索结果，停止生成')
    cards=agent.read(HERE/'sources.json')
    table,ok=experiment(paired())
    lines=['# 低光扩散增强中的自注意力复用','',
           '**研究问题**　MR. Illuminate 在采样阶段重新计算自注意力，随后用反演特征覆盖结果。哪些计算可以安全省略？','',
           '本次将候选贡献限制在单图、冻结权重、完整覆盖情形下的跨阶段复用。'+(risk(cards) if ok and not any(not isinstance(v,int) for _,r in runs for h in r['steps'] for v in h['sources'].values()) else '存在异常，须先核对证据。'),
           '', '[Agent 说明](README.md) · [逐篇筛查矩阵](matrix.csv) · [补查队列](prior_art.md) · [代码与实验报告]('+PIN+'report.md)',
           '', '## 1　检索如何改变了选题','',
           '|检索分支|UTC 日期|轮数|分支内题名|新增题名|来源调用失败|',
           '|---|---|---:|---:|---:|---:|']
    if root==HERE:
        demo=agent.read(HERE/'deepseek-demo/search.json')
        note=(f"**另附模型实验**　[本地 DeepSeek 检索记录](deepseek-demo/review.md)展示 {len(demo['steps'])} 轮真实模型选择及反馈，共保留 {len(demo['docs'])} 条分支内题名。下表的原始三组检索由规则规划器完成，模型实验单独统计。")
        extra=[d for d in demo["docs"] if agent.normalize(d["title"]) not in {agent.normalize(x["title"]) for x in records}]
        choices=[h["decision"]["choice"] for h in demo["steps"]]
        note+=f" 选中编号依次为 {choices}，与规则首选一致。比原始矩阵多出 {len(extra)} 个题名。采集时间与返回数量有差异，无法据此证明模型提升了检索效果。"
        idx=lines.index('## 1　检索如何改变了选题')
        lines[idx:idx]=[note,'']
    seen=set()
    fails=0
    for (folder,run),(_,_,_,name) in zip(runs,BRANCHES):
        keys={agent.normalize(x['title']) for x in run['docs']}
        failure=sum(not isinstance(v,int) for h in run['steps'] for v in h['sources'].values())
        fails+=failure
        lines.append(f"|[{name}]({folder}/review.md) |{run['date'][:10]}|{len(run['steps'])}|{len(keys)}|{len(keys-seen)}|{failure}|")
        seen.update(keys)
    lines+=['',f"合计 {sum(len(r['steps']) for _,r in runs)} 轮，按规范化题名保留 **{len(records)}** 条。arXiv 检查题名和摘要，Crossref 只检查题名。不同标题的预印本与正式稿可能重复。下方 {len(cards)} 项人工核对材料含补充来源，不能与自动检索数相加。",
            '', '检索先从低光恢复出发，再转向扩散模型中的冗余计算。最后以原模型名称补查直接后续工作，并在没有新增题名时切换到图像编辑等邻域。以下为自动识别的阅读线索。','']
    if fails:
        lines+=['**存在失败请求。检索有缺口，需先复查对应轮次。**','']
    for term,axis in [('反演或注入与加速',lambda d:(d['inversion'] or d['injection']) and d['skip']),
                      ('注入与复用候选词',lambda d:d['injection'] and d['reuse']),
                      ('低光与反演',lambda d:d['llie'] and d['inversion'])]:
        group=[r for r in records if axis(r)]
        lines.append(f'- {term}共同命中 {len(group)} 条。'+(f"先核对 [{group[0]['title']}]({group[0]['url']})。" if group else '扩大同义词范围。'))
    lines+=['','排序仅使用题名和已保存的命中词。attention output 可能只是讨论注意力输出，lossless 也可能指蒸馏目标。必须回到方法本身确认谁在读取原始张量。',
            '', '## 2　相关工作与技术选择']
    for group,title,intro in [
        ('低光','从亮度恢复到结构保持','增强质量和加速是两个不同问题。固定作者的亮度调制、种子与轨迹后，才能把时间差定位到注意力实现。'),
        ('注入','从特征注入到完整覆盖','要判断原始输出是否仍被使用。只替换注意力权重、局部掩码或利用两路结果做差时，都可能需要保留原始分支。'),
        ('加速','从近似缓存到精确复用','相似度方法要控制近似误差。这里的机会来自程序本身对返回值的指定，可以用数据依赖判断删除条件。'),
        ('源码','最接近的实现','论文公式描述 Q、K、V 注入。判断可删除计算时，以公开源码中实际写入和读取位置为准。'),
        ('专利','权利要求逐项对照','2026-12-26 通过 Google Patents 人工补查。专利条目不计入题名检索数，以下核对范围限于所列权利要求。')]:
        lines+=['','### '+title,'',intro,'','|来源与核对范围|已有方法|对本项目的约束|','|---|---|---|']
        for kind,name,url,loc,method,diff,_ in cards:
            if kind==group:
                lines.append(f'|[{name}]({url}) · {loc}|{method}|{diff}|')
    lines+=['','### 哪些来源应优先继续查','',
            '下列候选同时命中反演或注入，以及复用或加速。排序由特征组计数和跨组加权决定。已核对标记仅按链接标识匹配，不代表已审阅全部正文。','']
    def source_id(url):
        return re.sub(r'v[0-9]+$','',url) if 'arxiv.org/abs/' in url else url
    reviewed={source_id(c[2]) for c in cards}
    queue=[r for r in records if (r['inversion'] or r['injection']) and (r['reuse'] or r['skip'])]
    for item in queue[:8]:
        status='已附核对记录' if source_id(item['url']) in reviewed else '待读方法与代码'
        lines.append(f"- [{item['title']}]({item['url']}) · {status} · 命中词 {item['words'] or '见题名'}")
    if not queue:
        lines.append('未找到跨组候选，建议用同义词补查。')
    lines+=['','复查检索式　'+' · '.join(f'[{q}](https://patents.google.com/?q={quote_plus(q)})' for q in ['扩散模型 注意力 缓存 复用 特征 跳过 去噪 计算','diffusion attention cache timestep skip computation self attention output projection diffusion models']),
            '',(HERE/'argument.md').read_text(encoding='utf8').strip(),'',
            '## 4　用工作站数据检验主张','',
            'RTX 3090，600×400，单图、半精度，各分支先预热再轮换顺序。base 为同环境作者注入路径，pre 省去注意力但保留投影，projected 直接复用投影后结果。每张图每个分支正式计时一次。Agent 从原始记录按图配对，不重新执行 GPU 推理。',
            '',table,'',
            '共享工作站的单次计时不代表其他设备上的稳定加速率。像素核对只覆盖解码后的 8 位输出，无法推出全部中间浮点状态逐位相同。'
            ' [LOLv1 原始记录]('+PIN+'course/results/v1/run.csv) · [LOLv2-Real 原始记录]('+PIN+'course/results/v2/run.csv)',
            '', '## 5　查新结论与复核条件','',risk(cards) if ok and not fails else '实验或检索存在异常，暂停作出综合判断。','',
            '将“使用缓存”“精确特征替换”或“加速 MR. Illuminate”单独作为贡献都过宽。此次可复核的贡献是给出适用条件、实现并测量该特定组合。现有证据不足以证明全球首创或达到专利授权标准。保存的快照不包含所有专利族、未公开申请或全部论文正文。',
            '', '发现同层同时间步跨阶段直接读取投影输出且一次性释放的早期实现时，应更新 [核对记录](sources.json)，复查公开日期和使用条件。若不同分辨率或精度出现像素差异，应缩小适用范围，并分别测量仅释放、仅跳算和二者组合。','']
    (root/'review.md').write_text('\n'.join(lines),encoding='utf8',newline='\n')
    print('综合综述',root/'review.md',len(records),'条', '摘要一致' if ok else '警告：摘要有差异')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--live',action='store_true')
    mode=p.add_mutually_exclusive_group()
    mode.add_argument("--deepseek",action="store_true",help="使用 DeepSeek 官方 API，需 DEEPSEEK_API_KEY，按量计费")
    mode.add_argument('--api-model',help='本机 Chat Completions 模型名，配合 --live')
    mode.add_argument('--ollama',help='可选本机 Ollama 模型名，配合 --live')
    p.add_argument('--out',type=Path,help='仅用于联网模式，指定新目录')
    args=p.parse_args()
    if (args.out or args.ollama or args.api_model or args.deepseek) and not args.live:
        p.error('联网参数需配合 --live')
    if args.deepseek:
        try:
            agent.planner.ChatPlanner('deepseek-flash',deepseek=True)
        except ValueError as exc:
            p.error(str(exc))
    root=HERE
    if args.live:
        root=(args.out or HERE/'live').resolve()
        root.mkdir(parents=True,exist_ok=False)
        (root/'README.md').write_text('在线重检结果。实验为原始样本，方法对照使用 2026-12-26 已核对材料。',encoding='utf8',newline='\n')
        (root/'sources.json').write_bytes((HERE/'sources.json').read_bytes())
    def run(script,*a):
        subprocess.run([sys.executable,'-B','-X','utf8',HERE/script,*a],check=True)
    for name,config,n,_ in BRANCHES:
        extra=['--live','--rounds',str(n),'--size','12'] if args.live else []
        if args.deepseek:
            extra+=['--deepseek']
        if args.api_model:
            extra+=['--api-model',args.api_model]
        if args.ollama:
            extra+=['--ollama',args.ollama]
        run('agent.py','--config',HERE/config,'--out',root/name,*extra)
    run('analyze.py','--root',root)
    make(root)


if __name__=='__main__':
    main()
