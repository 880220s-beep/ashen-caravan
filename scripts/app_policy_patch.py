#!/usr/bin/env python3
"""1.0.12+ (영태 OK 2026-12-13): 앱 전용 추가 2가지 — 게임 원본(test_v137_m2.html)은 수정하지 않음. Run AFTER scripts/i18n_build.py.
 1) 설정 화면: "개인정보처리방침" 버튼 -> 외부 브라우저로 privacy.html 열기 (한국어/영어 페이지 각각)
 2) 다이아 상점 맨 아래: "환불 안내" 한 줄 (한국어/영어 페이지 각각)
"""
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
WWW=ROOT/'www'
URL='https://880220s-beep.github.io/ashen-caravan/privacy.html'
HELPER=("<script>/* 개인정보처리방침 열기: 앱은 외부 브라우저(AppBridge.openUrl), 웹은 새 탭 */"
 "window.OPENPP1213=function(){var u='"+URL+"';try{var C=window.Capacitor;if(C&&C.isNativePlatform&&C.isNativePlatform()&&C.Plugins&&C.Plugins.AppBridge&&C.Plugins.AppBridge.openUrl){C.Plugins.AppBridge.openUrl({url:u}).catch(function(){try{window.open(u,'_blank')}catch(e){}});return;}}catch(e){}try{window.open(u,'_blank')}catch(e){}};<"+"/script>")
LANG={
 'index.html':dict(btn="🔒 개인정보처리방침", notice="📢 공지사항", refund="다이아는 사용 시 청약철회가 제한될 수 있어요&nbsp;· 환불은 관련 법령과 Google Play 정책을 따라요&nbsp;· <span style=\"white-space:nowrap\">문의 880220s@gmail.com</span>", q_ko=True),
 'index_en.html':dict(btn="🔒 Privacy Policy", notice="📢 Notice", refund="The right of withdrawal may be limited once diamonds are used&nbsp;· Refunds follow applicable law and Google Play policy&nbsp;· <span style=\"white-space:nowrap\">Contact 880220s@gmail.com</span>", q_ko=False),
}
def one(s,a,b,name):
    assert s.count(a)==1,(name,a[:70],s.count(a)); return s.replace(a,b)
for fn,L in LANG.items():
    p=WWW/fn; s=p.read_text(encoding='utf-8')
    assert 'OPENPP1213' not in s, 'already patched'
    # 1) settings button right under the notice button (same look), + click handler
    a="<button class=\"v15b\" id=\"n239\" style=\"flex:1;font-size:18px\">"+L['notice']+"</button></div>'"
    b=a+"\n   +'<div class=\"r\" style=\"margin-top:10px\"><button class=\"v15b\" id=\"pp1213\" style=\"flex:1;font-size:18px\">"+L['btn']+"</button></div>'"
    s=one(s,a,b,fn+' settings')
    a="   d.querySelector('#s206').onclick=e=>{"
    b="   {const pp=d.querySelector('#pp1213');if(pp)pp.onclick=e=>{e.stopPropagation();OPENPP1213();};}\n"+a
    s=one(s,a,b,fn+' handler')
    # 2) refund line under the shop list (outside the scrolling list, below the 4 rows)
    a="</div></div>'+'<div class=\"v15u\" id=\"noads278\">" # not used
    tail="m.querySelectorAll('[data-pack]')"  # sanity anchor for shop function
    assert tail in s
    import re
    # the shop frame body ends with "...</div></div>').join('')\n +'</div>');" -> add refund line after list close
    pat="</button></div></div>').join('')\n +'</div>');"
    pat_n=s.count(pat)
    assert pat_n==1,(fn,'shop end',pat_n)
    rep="</button></div></div>').join('')\n +'</div>'+'<div class=\"rf1213\">"+L['refund']+"</div>');"
    s=s.replace(pat,rep)
    css="<style>.rf1213{flex:0 0 auto;text-align:center;font:700 12px/1.35 system-ui;color:#A3AEBF;padding:6px 8px 2px;word-break:keep-all;overflow-wrap:anywhere}</style>"
    i=s.index('<script'); s=s[:i]+css+HELPER+s[i:]
    p.write_text(s,encoding='utf-8')
    print('patched',fn)

# 1.0.14 v299 (영태 승인 2026-12-13): 앱 켤 때 구매 목록 조회가 성공(purchases 배열)했는데 광고 제거(noads, 구매완료/결제대기)가 없으면
# 환불된 것으로 보고 SAVE.noads=0. 조회 실패·거절·배열 아님은 그대로 둠 (Java queryPurchases 가 실패 시 reject).
_OLD299="queryPurchases().then(r=>GRANT276(r&&r.purchases)).catch(()=>{});"
_NEW299="queryPurchases().then(r=>{const L=r&&r.purchases;GRANT276(L);if(!Array.isArray(L))return;/* v299 (영태 승인): 환불로 광고 제거가 없어졌으면 광고 다시 켬 */if(!L.some(p=>p&&(p.state===1||p.state===2)&&(p.products||[]).includes(NOADS_ID276))&&SAVE.noads){SAVE.noads=0;saveS();}}).catch(()=>{});"
for _fn in ('index.html','index_en.html'):
    _p=WWW/_fn; _s=_p.read_text(encoding='utf-8')
    if _NEW299 in _s: continue
    assert _s.count(_OLD299)==1,(_fn,'v299 anchor',_s.count(_OLD299))
    _p.write_text(_s.replace(_OLD299,_NEW299),encoding='utf-8'); print('patched v299',_fn)


# v300 카드 직접 고르기 (영태 승인 2026-12-13, 셋 합의 스펙 /workspace/specs/card_pick/spec.md):
# 무료 다시 뽑기 3번은 그대로. 유료 무작위 다시 뽑기(4~8번째 💎10·20·40·40·40) 없앰.
# 무료를 다 쓰면 🔄 자리에 "카드 직접 고르기" (💎40 고정, 한 판 2번, 한 레벨업 1번). 유료 흐름에 무작위 없음.
_L300={
 'index.html':dict(btn='카드 직접 고르기',left='남은 ',used='다 썼어요',none='고를 카드가 없어요',title='카드 직접 고르기',sub='원하는 카드를 눌러요',back='돌아가기',now='지금 무료',
   q="'💎'+PK_PRICE+'을 내고 이 카드를 받을까요?'",note='이번 판에만 적용돼요',no='아니오',yes="'예 (💎'+PK_PRICE+')'",short='다이아가 부족해요',have="'(보유 💎'+F276(SAVE.dia||0)+' / 필요 💎'+PK_PRICE+')'",ok='확인',
   sec=dict(evo='무기 진화',wu='무기 강화',nw='새 무기',eq='장비',st='능력치',sk='스킬')),
 'index_en.html':dict(btn='Pick a Card',left='Left ',used='Used up',none='No cards to pick',title='Pick a Card',sub='Tap the card you want',back='Back',now='Free now',
   q="'Spend 💎'+PK_PRICE+' for this card?'",note='This run only',no='No',yes="'Yes (💎'+PK_PRICE+')'",short='Not enough diamonds',have="'(You have 💎'+F276(SAVE.dia||0)+' / Need 💎'+PK_PRICE+')'",ok='OK',
   sec=dict(evo='Weapon Evolution',wu='Weapon Upgrade',nw='New Weapon',eq='Gear',st='Stats',sk='Skill')),
}
_CSS300=("<style>"
 "#pkb{width:min(250px,86vw);height:64px;margin-top:8px;border-radius:16px;border:3px solid #0F6A99;background:linear-gradient(#4FD1FF,#1FA5E0);color:#06222f;font:900 20px system-ui;box-shadow:0 5px 0 #0F6A99;line-height:1.1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:0 8px;cursor:pointer}"
 "#pkb small{font:800 14px system-ui;display:block}#pkb[disabled]{filter:grayscale(1);opacity:.6;cursor:default}"
 ".pk{position:fixed;inset:0;z-index:2147483600;display:flex;flex-direction:column;background:rgba(10,20,30,.95);box-sizing:border-box;padding:calc(env(safe-area-inset-top,0px) + 14px) 12px calc(env(safe-area-inset-bottom,0px) + 12px)}"
 ".pk .hd{display:flex;align-items:center;justify-content:space-between;gap:8px;flex:0 0 auto}.pk .hd h2{margin:0;color:#fff;font-size:20px;text-shadow:0 2px 0 #000}.pk .hd .dia{white-space:nowrap}"
 ".pk .sub{color:#FFC93C;font:800 14px system-ui;margin:4px 0 8px;line-height:1.3;flex:0 0 auto}"
 ".pk .ls{flex:1 1 0;min-height:0;overflow-y:auto;overflow-x:hidden;-webkit-overflow-scrolling:touch;touch-action:pan-y;overscroll-behavior:contain;display:flex;flex-direction:column;gap:6px;padding-bottom:18px;-webkit-mask-image:linear-gradient(#000 92%,transparent);mask-image:linear-gradient(#000 92%,transparent)}"
 ".pk .sec{color:#C8D2E0;font:800 12px system-ui;margin:4px 2px 0;flex:0 0 auto}"
 ".pk .ls .card{width:auto;max-width:none;min-width:0;min-height:0;flex-direction:row;align-items:center;text-align:left;gap:10px;padding:6px 8px;border-radius:12px;box-shadow:0 3px 0 rgba(0,0,0,.35);flex:0 0 auto;overflow:visible}"
 ".pk .ls .card .ty{display:none}.pk .ls .card .ic{flex:0 0 40px;width:40px;height:40px;border-radius:10px;font-size:22px}.pk .ls .card .ic svg{width:28px;height:28px}"
 ".pk .ls .card .tx{align-items:flex-start;display:block;min-width:0;flex:1}.pk .ls .card b{font-size:15px;display:inline}.pk .ls .card .st{display:inline;font-size:11px;margin-left:2px}"
 ".pk .ls .card i{font-size:12px;margin-top:1px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.pk .ls .card .ev{display:none}"
 ".pk .ls .card.now{opacity:.85;filter:grayscale(.9) brightness(.92);cursor:default}"
 ".pk .ls .card .tg{margin-left:auto;flex:0 0 auto;font:900 11px system-ui;color:#fff;background:#3A4658;border-radius:8px;padding:2px 6px;white-space:nowrap}"
 ".pk .ft{flex:0 0 auto;margin-top:8px}.pk .ft .v15b{width:100%;min-height:50px;font-size:18px}"
 "#cfm2{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.55);z-index:2147483601}"
 "#cfm2 .cb{background:#fff8e6;border:3px solid #c99a2e;border-radius:16px;padding:16px 16px 18px;text-align:center;font:900 20px system-ui;color:#3b2a08;width:min(320px,88vw);box-sizing:border-box}"
 "#cfm2 .cb .t{font-size:20px;line-height:1.3}"
 "#cfm2 .cb .pv{display:flex;align-items:center;gap:10px;text-align:left;margin:12px 0 4px;padding:8px;border-radius:12px;font-weight:700;width:auto;max-width:none;min-width:0;min-height:0;box-shadow:none;cursor:default;overflow:visible;flex-direction:row}"
 "#cfm2 .cb .pv .ic{flex:0 0 44px;width:44px;height:44px;border-radius:10px;background:#3b2a08;display:flex;align-items:center;justify-content:center;font-size:24px}#cfm2 .cb .pv .ic svg{width:28px;height:28px}"
 "#cfm2 .cb .pv b{font-size:16px;color:#3b2a08;display:block}#cfm2 .cb .pv i{font-style:normal;font-size:12.5px;color:#5a4a2a;display:block;line-height:1.25;font-weight:700}"
 "#cfm2 .cb .nt{font:700 13px system-ui;color:#6b5a30;margin-top:6px}#cfm2 .cb .bt{display:flex;gap:12px;margin-top:14px;justify-content:center}"
 "#cfm2 .cb .bt button{flex:1;max-width:130px;height:52px;border-radius:12px;font:900 19px system-ui;color:#fff;border:3px solid #222;background:#666}"
 "#cfm2 .cb .bt button.y{border-color:#3d2490;background:linear-gradient(#b99bff,#7b5cff)}#cfm2 .cb .warn{color:#b3261e;font:900 17px system-ui;margin-top:8px}"
 "</style>")
_JS300=r'''
/* v300 카드 직접 고르기 (영태 승인): 💎40 고정 · 한 판 2번 · 한 레벨업 1번 · 목록은 고정 순서(무작위 없음) */
const PK_PRICE=40,PK_MAX=2;
function pkGrp300(c){return c.evo?0:(c.cc||c.rb)?2:c.w?(WP[c.k]?1:3):c.p?4:c.st?5:c.s?6:7;}
function pkList300(){const L=pool289(),o=[];for(let g=0;g<8;g++)for(const c of L)if(pkGrp300(c)===g)o.push(c);return o;}
function pkEsc300(t){return String(t).replace(/[&<>"]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]));}
function PK300B(el){const r=rrInfo();if(r.free>0)return;const b=document.getElementById('rrb');if(!b)return;const used=G.pk300||0,left=Math.max(0,PK_MAX-used),none=rrLeft289()<1,off=left<=0||none;
 const nb=document.createElement('button');nb.id='pkb';if(off)nb.disabled=true;
 nb.innerHTML=off?'§BTN§<small>'+(left<=0?'§USED§':'§NONE§')+'</small>':'§BTN§<small>💎'+PK_PRICE+' · §LEFT§'+left+'/'+PK_MAX+'</small>';
 b.replaceWith(nb);if(!off)nb.onclick=()=>{if(performance.now()-(G._cd276||0)<400)return;pkOpen300();};}
function pkClose300(){const p=document.getElementById('pk300');if(p)p.remove();const c=document.getElementById('cfm2');if(c)c.remove();G._cd276=performance.now();}
function pkOpen300(){if(!choices||(G.pk300||0)>=PK_MAX)return;G.paused=true;const now=new Set(choices.map(cid289)),L=pkList300();if(!L.some(c=>!now.has(cid289(c))))return;
 const SEC=['§S0§','§S1§','§S1§','§S3§','§S4§','§S5§','§S6§',''];let h='',lg=-1,lt=null;
 L.forEach((c,i)=>{const g=pkGrp300(c),t=SEC[g];if(t!==lt){h+='<div class="sec">'+t+'</div>';lt=t;}let x=CARDH300(c,i);
  if(now.has(cid289(c))){x=x.replace('class="card ','class="card now ');x=x.replace(/<\/div>\s*$/,'<span class="tg">§NOW§</span></div>');}h+=x;});
 const left=PK_MAX-(G.pk300||0);const p=document.createElement('div');p.className='pk';p.id='pk300';
 p.innerHTML='<div class="hd"><h2>§TITLE§</h2><div class="dia">💎 '+F276(SAVE.dia||0)+'</div></div><div class="sub">§SUB§ · 💎'+PK_PRICE+' · §LEFT§'+left+'/'+PK_MAX+'</div><div class="ls">'+h+'</div><div class="ft"><button class="v15b g" id="pkback">§BACK§</button></div>';
 document.body.appendChild(p);p.querySelector('#pkback').onclick=e=>{e.stopPropagation();pkClose300();};
 p.querySelectorAll('.ls .card').forEach(d=>{if(d.classList.contains('now'))return;d.onclick=e=>{e.stopPropagation();pkAsk300(L[+d.dataset.i]);};});}
function pkAsk300(c){if(!c||document.getElementById('cfm2'))return;const t=document.createElement('div');t.innerHTML=CARDH300(c,0);const cd=t.firstElementChild;
 const ty=(cd.className.match(/t-[a-z]+/)||['t-nw'])[0],ic=cd.querySelector('.ic'),nm=cd.querySelector('b'),ds=cd.querySelector('i');
 const pv='<div class="pv card '+ty+'"><div class="ic">'+(ic?ic.innerHTML:'')+'</div><div><b>'+(nm?nm.innerHTML:'')+'</b><i>'+(ds?ds.innerHTML:'')+'</i></div></div>';
 const ok=(SAVE.dia||0)>=PK_PRICE;const d=document.createElement('div');d.id='cfm2';
 d.innerHTML=ok?'<div class="cb"><div class="t">'+§Q§+'</div>'+pv+'<div class="nt">§NOTE§</div><div class="bt"><button id="pkn">§NO§</button><button class="y" id="pky">'+§YES§+'</button></div></div>'
  :'<div class="cb"><div class="t">§TITLE§</div>'+pv+'<div class="warn">§SHORT§<br><span style="white-space:nowrap">'+§HAVE§+'</span></div><div class="bt"><button class="y" id="pkn" style="max-width:160px">§OK§</button></div></div>';
 document.body.appendChild(d);d.onclick=e=>e.stopPropagation();d.querySelector('#pkn').onclick=e=>{e.stopPropagation();d.remove();};
 const y=d.querySelector('#pky');if(y){let busy=0;y.onclick=e=>{e.stopPropagation();if(busy)return;busy=1;if(!choices||(G.pk300||0)>=PK_MAX||(SAVE.dia||0)<PK_PRICE){d.remove();return;}
  SAVE.dia-=PK_PRICE;saveS();G.pk300=(G.pk300||0)+1;pkClose300();const el=document.getElementById('cards');el.style.display='none';G.paused=false;applyChoice(c);};}}
'''
_S300="'<div class=\"row\">'+choices.map((c,i)=>{"
_E300="}).join('')+'</div><button id=\"rrb\""
for _fn,_T in _L300.items():
    _p=WWW/_fn; _s=_p.read_text(encoding='utf-8')
    if 'function CARDH300(' in _s: continue
    assert _s.count(_S300)==1,(_fn,'v300 cards start',_s.count(_S300))
    _a=_s.index(_S300); _b=_s.index(_E300,_a); assert _b>_a
    _body=_s[_a+len(_S300):_b]
    _s=_s[:_a]+"'<div class=\"row\">'+choices.map(CARDH300"+_s[_b+1:]
    _js=_JS300
    _rep={'BTN':_T['btn'],'LEFT':_T['left'],'USED':_T['used'],'NONE':_T['none'],'TITLE':_T['title'],'SUB':_T['sub'],'BACK':_T['back'],'NOW':_T['now'],
          'Q':_T['q'],'NOTE':_T['note'],'NO':_T['no'],'YES':_T['yes'],'SHORT':_T['short'],'HAVE':_T['have'],'OK':_T['ok'],
          'S0':_T['sec']['evo'],'S1':_T['sec']['wu'],'S3':_T['sec']['nw'],'S4':_T['sec']['eq'],'S5':_T['sec']['st'],'S6':_T['sec']['sk']}
    for _k,_v in _rep.items(): _js=_js.replace('§'+_k+'§',_v)
    assert '§' not in _js
    _fdef="function CARDH300(c,i){"+_body+"}\n"+_js+"\n"
    _r="function renderCards(){"; assert _s.count(_r)==1; _s=_s.replace(_r,_fdef+_r)
    _o="RR_COST=[10,20,40,40,40]"; assert _s.count(_o)==1; _s=_s.replace(_o,"RR_COST=[]/* v300: 유료 무작위 다시 뽑기 없앰 */")
    _o="document.getElementById('rrb').onclick=()=>doReroll();"; assert _s.count(_o)==1; _s=_s.replace(_o,_o+"PK300B(el);")
    _i=_s.index('<script'); _s=_s[:_i]+_CSS300+_s[_i:]
    _p.write_text(_s,encoding='utf-8'); print('patched v300',_fn)


# v302 일시정지 화면 가운데로 (영태 승인 2026-12-13, "응" — 일시정지 글자 + 계속하기 + 홈으로 묶음을 화면 세로 가운데로):
# 묶음(글자 위 ~ 홈으로 버튼 아래)의 가운데가 화면 가운데보다 약 79~80px 아래였음 → 글자와 두 버튼을 똑같이 80px 위로.
# 간격·크기·색·글자 그대로. 버튼 위치는 contBtn()/homeBtn()을 같이 쓰므로 누르는 자리도 같이 옮겨짐. 한국어/영어 둘 다.
_UP302=80
for _fn,_t302 in (('index.html','일시정지'),('index_en.html','Paused')):
    _p=WWW/_fn; _s=_p.read_text(encoding='utf-8')
    if 'v302 (영태 승인): 일시정지 묶음' in _s: continue
    _pairs=[("function contBtn(){return{x:W/2,y:H/2+95,w:170,h:52};}",
             "function contBtn(){return{x:W/2,y:H/2+95-%d,w:170,h:52};}/* v302 (영태 승인): 일시정지 묶음 %dpx 위로 */"%(_UP302,_UP302)),
            ("function homeBtn(){return{x:W/2,y:H/2+95+52+12,w:170,h:52};}",
             "function homeBtn(){return{x:W/2,y:H/2+95+52+12-%d,w:170,h:52};}"%_UP302),
            ("cx.fillText('%s',W/2,H/2);"%_t302,
             "cx.fillText('%s',W/2,H/2-%d);/* v302 (영태 승인): 일시정지 묶음 %dpx 위로 */"%(_t302,_UP302,_UP302))]
    for _a,_b in _pairs:
        assert _s.count(_a)==1,(_fn,'v302 anchor',_a,_s.count(_a)); _s=_s.replace(_a,_b)
    _p.write_text(_s,encoding='utf-8'); print('patched v302',_fn)


# v303 환불 다시 확인 (영태 승인 2026-12-13, "지금 업데이트 해봐"): v299 환불 확인을 함수(REFUNDCHK303)로 만들어 앱 켤 때 + 게임으로 돌아올 때(visibilitychange) + 상점(광고 제거 줄)이 열릴 때 부른다.
# 하는 일은 v299 와 똑같음(구매 목록 조회 성공 + noads 없음 + SAVE.noads 켜짐 -> 0으로, 저장, 상점이 열려 있으면 다시 그림). 조회 실패는 아무것도 안 바꾸고 3초 뒤 최대 2번 더 시도. 5초 안에 다시 부르면 무시.
# 방금 구매하는 중/직후(10초)에는 끄지 않음(구매 직후 목록이 아직 안 바뀐 때 산 사람의 광고 제거가 풀리지 않게). 앱(NAT276) 안에서만 동작.
_OLD303="if(NAT276()){try{Capacitor.Plugins.AppBridge."+_NEW299+"}catch(e){}}"
_NEW303=r"""/* v303 (영태 승인): 환불 다시 확인 */
function REFUNDCHK303(retry){if(!NAT276())return;const now=Date.now();if(!retry){if(window.RC303B||now-(window.RC303T||0)<5000)return;window.RC303T=now;}window.RC303B=1;const t0=now;let AB;try{AB=Capacitor.Plugins.AppBridge;}catch(e){}if(!AB){window.RC303B=0;return;}const again=()=>{const n=(retry||0)+1;if(n<=2)setTimeout(()=>{REFUNDCHK303(n);},3000);else window.RC303B=0;};try{AB.queryPurchases().then(r=>{const L=r&&r.purchases;if(!Array.isArray(L)){again();return;}window.RC303B=0;GRANT276(L);if(window.BUYING303||Date.now()-(window.BUYT303||0)<10000||t0<(window.BUYT303||0))return;if(!L.some(p=>p&&(p.state===1||p.state===2)&&(p.products||[]).includes(NOADS_ID276))&&SAVE.noads){SAVE.noads=0;saveS();try{if(document.getElementById('noads278')&&window.V115&&V115.render)V115.render();}catch(e){}}}).catch(()=>{again();});}catch(e){again();}}
window.REFUNDCHK303=REFUNDCHK303;
const _BUY303=BUY276;BUY276=function(pid,done){const ok=_BUY303.call(this,pid,function(x){window.BUYING303=0;window.BUYT303=Date.now();if(done)done(x);});if(ok){window.BUYING303=1;window.BUYT303=Date.now();}return ok;};/* 구매 중에는 환불 확인이 광고 제거를 끄지 않음 */
if(NAT276()){try{REFUNDCHK303();document.addEventListener('visibilitychange',()=>{if(!document.hidden)REFUNDCHK303();});new MutationObserver(ms=>{for(const m of ms)for(const n of m.addedNodes){if(n.nodeType===1&&(n.id==='noads278'||(n.querySelector&&n.querySelector('#noads278')))){REFUNDCHK303();return;}}}).observe(document.body,{childList:true,subtree:true});}catch(e){}}"""
for _fn in ('index.html','index_en.html'):
    _p=WWW/_fn; _s=_p.read_text(encoding='utf-8')
    if 'v303 (영태 승인): 환불 다시 확인' in _s: continue
    assert _s.count(_OLD303)==1,(_fn,'v303 anchor',_s.count(_OLD303))
    _p.write_text(_s.replace(_OLD303,_NEW303),encoding='utf-8'); print('patched v303',_fn)
