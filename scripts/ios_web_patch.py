#!/usr/bin/env python3
"""iOS-only web patch for Change Tank Tank.
Run AFTER scripts/copy-web-i18n.sh. Never modifies test_v137_m2.html or android/.
All behavior is runtime-gated on Capacitor iOS (Capacitor.getPlatform() === 'ios')
so Android and web remain 100% unaffected.

Features added on iOS:
 1) Restore Purchases ("구매 복원" / "Restore Purchases") button in Shop UI
 2) Shop refund notice wording: "Google Play 정책/policy" -> "App Store 정책/policy" on iOS
 3) vib() routed to Capacitor Haptics.impact() on iOS
 4) Explicit AudioContext.resume() after PLAYAD276/showRewarded finishes on iOS
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WWW = ROOT / "www"

LANG = {
    "index.html": {
        "old_policy": "Google Play 정책",
        "new_policy": "App Store 정책",
        "restore_btn": "구매 복원",
        "msg_restoring": "구매 내역을 확인하고 있어요...",
        "msg_restored": "구매 내역을 복원했어요!",
        "msg_none": "복원할 구매 내역이 없어요.",
        "msg_fail": "복원에 실패했어요. 잠시 후 다시 시도해 주세요.",
    },
    "index_en.html": {
        "old_policy": "Google Play policy",
        "new_policy": "App Store policy",
        "restore_btn": "Restore Purchases",
        "msg_restoring": "Checking purchases...",
        "msg_restored": "Purchases restored!",
        "msg_none": "No previous purchases to restore.",
        "msg_fail": "Restore failed. Please try again later.",
    },
}

IOS_CSS = (
    "<style>"
    ".iosrp{flex:0 0 auto;display:none;justify-content:center;padding:8px 8px 2px}"
    ".iosrp button{font-size:14px;padding:7px 16px;min-height:36px;opacity:.92}"
    "html.ios-no-iap #noads278,html.ios-no-iap .v15lsU,html.ios-no-iap #rp_ios_wrap,html.ios-no-iap .rf1213,html.ios-no-iap #nShop{display:none!important}"
    "</style>"
)


def make_ios_script(L: dict) -> str:
    m_restoring = json.dumps(L["msg_restoring"], ensure_ascii=False)
    m_restored = json.dumps(L["msg_restored"], ensure_ascii=False)
    m_none = json.dumps(L["msg_none"], ensure_ascii=False)
    m_fail = json.dumps(L["msg_fail"], ensure_ascii=False)
    return f"""<script>/* iOS-only bridge enhancements (runtime-gated on platform==='ios') */
window.IS_IOS_APP=function(){{try{{var C=window.Capacitor;return !!(C&&C.isNativePlatform&&C.isNativePlatform()&&C.getPlatform&&C.getPlatform()==='ios');}}catch(e){{return false;}}}};
window.IOSTOAST=function(t){{try{{var old=document.getElementById('iost26');if(old)old.remove();var e=document.createElement('div');e.id='iost26';e.textContent=t;e.style.cssText='position:fixed;left:50%;bottom:calc(140px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:100004;background:rgba(20,28,36,.94);color:#fff;font:800 15px system-ui;padding:10px 16px;border-radius:12px;border:2px solid #FFC83D;width:max-content;max-width:86vw;text-align:center;pointer-events:none;transition:opacity .3s';document.body.appendChild(e);setTimeout(function(){{e.style.opacity='0';}},1700);setTimeout(function(){{e.remove();}},2050);}}catch(_){{}}}};
window.IOSRESUMEAUDIO=function(){{var go=function(){{try{{if(typeof ac==='function')ac();if(typeof AC!=='undefined'&&AC&&AC.state!=='running'&&AC.state!=='closed'){{var p=AC.resume();if(p&&p.catch)p.catch(function(){{}});}}if(typeof acU==='function')acU();}}catch(_){{}}}};go();setTimeout(go,160);}};
window.IOSRESTORE=function(btn){{if(!window.IS_IOS_APP())return;var AB=window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.AppBridge;if(!AB||!AB.restorePurchases){{window.IOSTOAST({m_fail});return;}}if(btn){{if(btn.disabled)return;btn.disabled=true;}}window.IOSTOAST({m_restoring});AB.restorePurchases().then(function(r){{if(btn)btn.disabled=false;var list=(r&&r.purchases)||[];if(typeof GRANT276==='function')GRANT276(list);var restored=(r&&r.restored)||[];if(restored.length>0||list.length>0){{window.IOSTOAST({m_restored});try{{if(typeof TAB!=='undefined'&&TAB==='up'&&typeof upg==='function')upg();}}catch(_){{}}}}else{{window.IOSTOAST({m_none});}}}}).catch(function(){{if(btn)btn.disabled=false;window.IOSTOAST({m_fail});}});}};
window.addEventListener('DOMContentLoaded',function(){{
  if(!window.IS_IOS_APP())return;
  document.documentElement.classList.add('ios-no-iap');
  var hideShopNav=function(){{try{{document.querySelectorAll('button').forEach(function(b){{var t=(b.textContent||'').trim();if(t==='🏪상점'||t==='상점'||t.indexOf('🏪')>=0||(b.dataset&&b.dataset.t==='up')||/^Shop$/i.test(t)){{b.style.display='none';}}}});}}catch(_){{}}}};
  hideShopNav();
  try{{new MutationObserver(hideShopNav).observe(document.body,{{childList:true,subtree:true}});}}catch(_){{}}
  if(typeof window.vib==='function'){{
    var _origVib=window.vib;
    window.vib=function(ms,th){{
      try{{
        var H=window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.Haptics;
        if(H&&H.impact){{
          var now=performance.now();
          if(now-(window.__hvT||0)<150)return;
          window.__hvT=now;
          var st=(ms>=90)?'HEAVY':((ms>=50)?'MEDIUM':'LIGHT');
          H.impact({{style:st}}).catch(function(){{}});
          return;
        }}
      }}catch(_){{}}
      return _origVib.apply(this,arguments);
    }};
  }}
  if(typeof window.PLAYAD276==='function'&&!window.PLAYAD276.__iosAudioWrapped){{
    var _origPlayAd=window.PLAYAD276;
    window.PLAYAD276=function(ok,no){{
      return _origPlayAd(
        function(){{window.IOSRESUMEAUDIO();if(ok)ok();}},
        function(){{window.IOSRESUMEAUDIO();if(no)no();}}
      );
    }};
    window.PLAYAD276.__iosAudioWrapped=true;
  }}
}});
</script>"""


def patch_file(fn: str, L: dict) -> None:
    p = WWW / fn
    s = p.read_text(encoding="utf-8")
    if "window.IS_IOS_APP=" in s:
        print("already patched:", fn)
        return

    # 1) Inject CSS + helper script before first <script
    idx = s.index("<script")
    s = s[:idx] + IOS_CSS + make_ios_script(L) + s[idx:]

    # 2) Swap Google Play policy wording to App Store policy at runtime on iOS
    old_pol = L["old_policy"]
    pol_count = s.count(old_pol)
    assert pol_count == 1, f"{fn}: expected 1 '{old_pol}', found {pol_count}"
    s = s.replace(
        old_pol,
        "'+(window.IS_IOS_APP&&window.IS_IOS_APP()?'" + L["new_policy"] + "':'" + old_pol + "')+'",
        1,
    )

    # 3) Add Restore Purchases button right before the .rf1213 refund line in the shop modal
    anchor = "+'<div class=\"rf1213\">"
    anc_count = s.count(anchor)
    assert anc_count == 1, f"{fn}: expected 1 rf1213 anchor, found {anc_count}"
    restore_html = (
        "+'<div class=\"iosrp\" id=\"rp_ios_wrap\" style=\"display:none\">"
        "<button class=\"v15b\" id=\"rp_ios_btn\" onclick=\"window.IOSRESTORE&&window.IOSRESTORE(this)\">"
        + L["restore_btn"]
        + "</button></div>'"
        + anchor
    )
    s = s.replace(anchor, restore_html, 1)

    p.write_text(s, encoding="utf-8")
    print("iOS-patched:", fn)


def main() -> None:
    for fn, L in LANG.items():
        patch_file(fn, L)


if __name__ == "__main__":
    main()
