#!/usr/bin/env python3
"""1.0.12 (vc16): English version by device language. Run AFTER scripts/copy-web.sh.
 - www/index.html     = Korean game exactly as copy-web.sh made it (= v297 / vc15), plus a tiny
                        language check at the very top: English device (navigator.language "en*")
                        -> location.replace('index_en.html'+query). Korean devices: nothing else changes.
 - www/index_en.html  = same game with the agreed English (i18n/strings_en.json + exact composed patches)
                        + big-banner pulse cap (text never wider than 92% of the screen) + <html lang="en">.
 Test-only: ?lang=en / ?lang=ko on index.html forces a language (remembered for the tab session).
 The original test_v137_m2.html is never edited.
"""
import json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
WWW=ROOT/'www'
STR=json.load(open(ROOT/'i18n'/'strings_en.json',encoding='utf-8'))
def en_of(x): return x['en'].replace("'","’").replace('"','”')
ko=(WWW/'index.html').read_text(encoding='utf-8')
assert 'window.APP276=1' in ko and 'index_en.html' not in ko, 'run scripts/copy-web.sh first'
s=ko
rep={'missing':[],'patches':0,'generic':0}
P=[
("' · 한 판에 한 번","' · Once per run"),
("광고 보고 다이아 +10 · 오늘 남은 💎 '+Math.max(0,100-ad222().dia)+'/100</button>","Watch an ad · +10 diamonds · 💎 '+Math.max(0,100-ad222().dia)+'/100 left today</button>"),
("오늘 남은 💎 ","Left today: 💎 "),
("가진 골드 💰 ","Your gold 💰 "),
("'✔ 클리어 골드 +'+F276(g25)+' 받음'","'✔ Got +'+F276(g25)+' clear gold'"),
("' 진화!'","' evolved!'"),
("'👑 홍염 대심판! 버튼으로 발동 (60초)'","'👑 Crimson Judgment! Tap (60s CD)'"),
("'! 버튼으로 발동 (60초)'","'! Tap (60s CD)'"),
(">💎'+F276(n)+'을 사용할까요?<",">Spend 💎'+F276(n)+'?<"),
("<h2>레벨 '+G.lv+' — 하나 선택</h2>","<h2>Level '+G.lv+' — Pick one</h2>"),
(">🔄 다시 뽑기'",">🔄 Reroll'"),
("🔷 Lv5+변신 → ","🔷 Lv5+ transform → "),
("'맵 '+SAVE.stage+' · '","'Map '+SAVE.stage+' · '"),
("<span>쉬움 ","<span>Easy "),("<span>어려움 ","<span>Hard "),("<span>지옥 ","<span>Hell "),
("🔒 맵 '+n+' · '","🔒 Map '+n+' · '"),
("'차고에서 해금 · 💰'+cost+' 또는 💎'+dc","'Unlock in the Garage · 💰'+cost+' or 💎'+dc"),
("'🔒 아직 잠겨 있어요 · 하단 차고에서 💰'+c[3]+' / 💎'+c[4]+'로 해금'","'🔒 Still locked · Unlock in the Garage below with 💰'+c[3]+' / 💎'+c[4]"),
('color:#aab">맵 \'+MAP','color:#aab">Map \'+MAP'),
("⭐ 클리어 보상 ('+stars+'별)","⭐ Clear reward ('+stars+'★)"),
("' · 공격력·체력 +'","' · Attack & HP +'"),
("<small>공격력·체력 +'+CLP(L)","<small>Attack & HP +'+CLP(L)"),
("<div class=\"hpt\">'+c[1]+' 해금</div>","<div class=\"hpt\">Unlock '+c[1]+'</div>"),
("<div>비용 '+ic+' '+cost+'</div><div>남는 잔액 '+ic+' '+(bal-cost)+'</div>","<div>Cost '+ic+' '+cost+'</div><div>Remaining: '+ic+' '+(bal-cost)+'</div>"),
("'모든 맵의 어려움을 클리어하면 열립니다 ('","'Unlocks when you clear Hard on every map ('"),
("'오늘 이긴 판 적 '+fmt(1500)+'마리 처치'","'Defeat '+fmt(1500)+' enemies in winning runs today'"),
("'이번 주 이긴 판 적 '+fmt(20000)+'마리 처치'","'Defeat '+fmt(20000)+' enemies in winning runs this week'"),
("'누적 적 '+fmt(n)+'마리 처치 (승리 시)'","'Defeat '+fmt(n)+' enemies total (wins only)'"),
("'한 판에 적 '+fmt(n)+'마리'","'Defeat '+fmt(n)+' enemies in one run'"),
("'쉬움 맵 '+(i+1)+' 첫 클리어'","'Clear Map '+(i+1)+' on Easy for the first time'"),
("'별 '+n+'개 모으기'","'Collect '+n+' stars'"),
("'중간보스·보스 '+n+'마리 처치'","'Defeat '+n+' mini-bosses and bosses'"),
("'아무 차 Lv.'+n","'Upgrade any car to Lv.'+n"),
("'차 '+n+'대 Lv.20'","'Upgrade '+n+' cars to Lv.20'"),
("'차 '+n+'대 보유'","'Own '+n+' cars'"),
("cname(c)+'로 첫 승리'","'First win with '+cname(c)"),
("'총 '+n+'번 승리'","'Win '+n+' times total'"),
(">맵 '+SAVE.stage+' / '",">Map '+SAVE.stage+' / '"),
("<small>강화 Lv'+(L+1)+'</small>","<small>Upgrade Lv'+(L+1)+'</small>"),
("(dia?'다이아':'골드')+'로 해금할까요?'","(dia?'Unlock with Diamonds?':'Unlock with Gold?')"),
("<b>다이아 '+fmt(n)+'</b>","<b>'+fmt(n)+' diamonds</b>"),
("💎 '+fmt(+b.dataset.pack)+' 다이아</div>","💎 '+fmt(+b.dataset.pack)+' diamonds</div>"),
("+' · '+S.n+'단계부터</div>'","+' · from stage '+S.n+'</div>'"),
("'최고 도달 '+R.n+'단계'","'Best: stage '+R.n"),
("ask(S.n+'단계부터 이어서 할까요?'","ask('Continue from stage '+S.n+'?'"),
("'중간보스 보물 상자 '","'Mini-boss Treasure Chest '"),
("'맵 '+mOf(n)+(lpOf(n)>1?' · '+lpOf(n)+'바퀴':'')","'Map '+mOf(n)+(lpOf(n)>1?' · Lap '+lpOf(n):'')"),
("'🎉 맵 '+n+'칸 첫 클리어 💰+'+g","'🎉 First clear on Map '+n+' 💰+'+g"),
("'+(n-1)+'개</b>","'+(n-1)+'</b>"),
("💰 보스 골드 (오늘 '+D.g+'/600)","💰 Boss gold (today '+D.g+'/600)"),
("'📺 광고 보고 골드 +25% (💰+'+g25+')'","'📺 Watch an ad · gold +25% (💰+'+g25+')'"),
("'✔ 보스 골드 +'+F276(g)+' 받음'","'✔ Got +'+F276(g)+' boss gold'"),
("튜토리얼 건너뛰기","Skip tutorial"),
]

for old,new in P:
    if s.count(old)==0: rep['missing'].append(old[:60]); continue
    s=s.replace(old,new); rep['patches']+=1
seen={}
for x in STR:
    if '{' not in x['ko']: seen.setdefault(x['ko'],en_of(x))
for k in sorted(seen,key=len,reverse=True):
    if k in s: s=s.replace(k,seen[k]); rep['generic']+=1
    else: rep['missing'].append('G:'+k)
# big-banner pulse cap (English only; Korean file untouched)
OLD="cx.textAlign='center';cx.lineWidth=6;cx.strokeStyle='#3b2a08';cx.fillStyle='#ffe27a';{const by=BAN.small?140:H*.28;"
assert s.count(OLD)==1
s=s.replace(OLD,"if(BAN.big&&!BAN.small){const _w=cx.measureText(BAN.s).width+6,_l=W*.92;if(_w>_l){const _p=parseFloat(/(\\d+)px/.exec(cx.font)[1]);cx.font='900 '+Math.max(10,Math.floor(_p*_l/_w))+'px system-ui';}}"+OLD)
# r7 (영태 OK 2026-12-13): English tutorial toast -> two lines (same words, line break only), English page only
OLD_T="const tx=G.t<5?'👆 Drag the screen to move':G.t<10?'🔫 Attacks are automatic':'💎 Collect gems to level up';cx.save();cx.textAlign='center';cx.font='900 19px system-ui';cx.lineWidth=5;cx.strokeStyle='#000';cx.fillStyle='#fff';cx.strokeText(tx,W/2,H*.72);cx.fillText(tx,W/2,H*.72);cx.restore();"
assert s.count(OLD_T)==1, 'tutorial toast line not found'
NEW_T="const tl=G.t<5?['👆 Drag the screen','to move']:G.t<10?['🔫 Attacks are','automatic']:['💎 Collect gems','to level up'];cx.save();cx.textAlign='center';cx.font='900 19px system-ui';cx.lineWidth=5;cx.strokeStyle='#000';cx.fillStyle='#fff';cx.strokeText(tl[0],W/2,H*.72-12);cx.fillText(tl[0],W/2,H*.72-12);cx.strokeText(tl[1],W/2,H*.72+12);cx.fillText(tl[1],W/2,H*.72+12);cx.restore();"
s=s.replace(OLD_T,NEW_T)
n=s.count('<!doctype html><html>')
if n==1: s=s.replace('<!doctype html><html>','<!doctype html><html lang="en">')
rep['html_lang_set']=n
def strip_comments(t):
    t=re.sub(r'/\*[\s\S]*?\*/','',t); t=re.sub(r'(?m)(^|[^:\'"`\\])//[^\n]*',r'\1',t); t=re.sub(r'<!--[\s\S]*?-->','',t); return t
rest=[m.group(0)[:50] for l in strip_comments(s).split('\n') if re.search('[가-힣]',l) for m in re.finditer(r'[^\x00-\x7f]*[가-힣][^\n]{0,40}',l)]
rep['remaining_korean']=rest
(WWW/'index_en.html').write_text(s,encoding='utf-8')
# language check, first thing in the Korean page
LOADER=("<script>(function(){try{var q=new URLSearchParams(location.search),l=q.get('lang');"
 "if(l==='en'||l==='ko'){try{sessionStorage.setItem('lang1012',l)}catch(e){}q.delete('lang');}"
 "else{try{l=sessionStorage.getItem('lang1012')}catch(e){l=null}}"
 "if(l!=='en'&&l!=='ko'){var n=(navigator.languages&&navigator.languages[0])||navigator.language||'';l=/^en/i.test(n)?'en':'ko';}"
 "if(l==='en'){var r=q.toString();location.replace('index_en.html'+(r?'?'+r:'')+location.hash);document.write('<plaintext style=\"display:none\">');}"
 "else if(new URLSearchParams(location.search).has('lang')){var r2=q.toString();history.replaceState(null,'',location.pathname+(r2?'?'+r2:'')+location.hash);}"
 "}catch(e){}})();</script>")
i=ko.index('<script>window.APP276=1;</script>')
(WWW/'index.html').write_text(ko[:i]+LOADER+ko[i:],encoding='utf-8')
json.dump(rep,open(ROOT/'i18n'/'build_report.json','w'),ensure_ascii=False,indent=1)
print('EN: patches',rep['patches'],'generic',rep['generic'],'missing',rep['missing'],'remaining korean',len(rest),'html lang',n)
