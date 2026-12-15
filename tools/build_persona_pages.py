#!/usr/bin/env python3
"""Собирает лендинги persona test /a, /b, /c (ORA-docs #6) из tools/persona_content.py.

Запуск из корня репозитория:  python3 tools/build_persona_pages.py
Результат: a.html, b.html, c.html (Vercel cleanUrls отдаёт их по /a, /b, /c).
Подробности — DEPLOY.md, раздел «Лендинги persona test /a, /b, /c».
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from persona_content import COMMON, PAGES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDMARK = open(os.path.join(os.path.dirname(__file__), "ora_artha_wordmark.svgsym"), encoding="utf-8").read().strip()

SUPABASE_URL = "https://nguokzrehrfnjagfmgyy.supabase.co/rest/v1"
SUPABASE_KEY = "sb_publishable_f5uR06TS3g0GDhdkthrw3A_nGiSiarw"  # publishable key: только INSERT по RLS
APP_ID = "6782858604"
ORA_PT = "129070480"

e = html.escape


def both(ru, en, tag="span", cls=""):
    """Один и тот же элемент на двух языках; лишний прячет CSS по html[lang]."""
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-l="ru">{ru}</{tag}><{tag}{c} data-l="en">{en}</{tag}>'


def t(key, tag="span", cls=""):
    return both(e(COMMON["ru"][key]), e(COMMON["en"][key]), tag, cls)


def p(page, key, tag="span", cls=""):
    return both(e(PAGES[page]["ru"][key]), e(PAGES[page]["en"][key]), tag, cls)


def cards(items, numbered):
    out = []
    for i, (title, text) in enumerate(items, 1):
        num = f'<span class="card__num">{i}</span>' if numbered else '<span class="card__dot" aria-hidden="true"></span>'
        out.append(f'<li class="card">{num}<div><strong>{e(title)}</strong> {e(text)}</div></li>')
    return "\n".join(out)


def dialog(lines, lang):
    you = e(COMMON[lang]["you"])
    out = []
    for who, text in lines:
        if who == "o":
            out.append(f'<div class="msg msg--ora"><img src="/ora-icon.png" alt="" class="msg__avatar" width="28" height="28" /><div class="msg__bubble"><span class="msg__who">ORA</span>{e(text)}</div></div>')
        else:
            out.append(f'<div class="msg msg--user"><div class="msg__bubble"><span class="msg__who">{you}</span>{e(text)}</div></div>')
    return "\n".join(out)


def section_both(page, key, ru_fn, en_fn, cls=""):
    return (f'<div data-l="ru" class="{cls}">{ru_fn(PAGES[page]["ru"][key])}</div>'
            f'<div data-l="en" class="{cls}">{en_fn(PAGES[page]["en"][key])}</div>')


CSS = r"""
:root{--bg-base:#0B1520;--bg-canvas:#0F1E2E;--bg-card:#162538;--bg-elevated:#1E3048;--bg-input:#131F2D;
--gold-300:#EAC885;--gold-400:#D9AE6A;--gold-500:#C8994E;--text-primary:#F0EDE8;--text-secondary:#8FA3B8;--text-muted:#566A7A;
--border-subtle:rgba(255,255,255,.06);--border-default:rgba(255,255,255,.10);--border-active:rgba(200,153,78,.40);
--font:'Inter','SF Pro Display','Segoe UI',system-ui,sans-serif}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
/* версия по data-ol, а не по lang: автоперевод браузера меняет lang и иначе переключал бы страницу на другой текст */
html:not([data-ol="en"]) [data-l="en"],html[data-ol="en"] [data-l="ru"]{display:none!important}
html.lang-pending body{visibility:hidden}
body{font-family:var(--font);background:var(--bg-canvas);color:var(--text-primary);line-height:1.6;-webkit-font-smoothing:antialiased;font-size:17px}
a{color:var(--gold-300)}
.container{max-width:720px;margin:0 auto;padding:0 20px}
.nav{position:sticky;top:0;z-index:10;background:rgba(15,30,46,.92);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--border-subtle)}
.nav__inner{display:flex;align-items:center;justify-content:space-between;height:60px}
.nav__logo{display:flex;align-items:center;gap:10px;color:var(--text-primary)}
.nav__logo img{width:32px;height:32px;border-radius:8px}
.nav__wordmark{height:22px;width:calc(22px*1140/649);fill:currentColor}
.lang-switch{display:flex;border:1px solid var(--border-default);border-radius:999px;overflow:hidden}
.lang-switch button{background:none;border:0;color:var(--text-secondary);font:500 13px var(--font);padding:6px 12px;cursor:pointer}
.lang-switch button[aria-pressed="true"]{background:rgba(200,153,78,.15);color:var(--gold-300)}
.hero{padding:56px 0 40px;text-align:center;background:radial-gradient(ellipse at top,rgba(200,153,78,.10) 0%,transparent 60%)}
.eyebrow{display:inline-block;font-size:12px;font-weight:500;letter-spacing:.08em;text-transform:uppercase;color:var(--gold-300);background:rgba(200,153,78,.10);border:1px solid rgba(200,153,78,.25);border-radius:999px;padding:5px 14px;margin-bottom:20px}
h1{font-size:clamp(30px,6vw,44px);font-weight:300;line-height:1.18;letter-spacing:-.02em;margin-bottom:18px}
.sub{color:var(--text-secondary);font-size:18px;max-width:600px;margin:0 auto 28px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:56px;padding:0 28px;border-radius:14px;font:600 17px var(--font);text-decoration:none;cursor:pointer;border:0;
background:linear-gradient(180deg,#EAC885 0%,#C8994E 100%);color:#0F1E2E;box-shadow:0 0 0 1px rgba(234,200,133,.5),0 8px 28px rgba(200,153,78,.28);transition:transform .1s ease-out,filter .1s}
.btn:hover{filter:brightness(1.06)}.btn:active{transform:scale(.98)}
.btn svg{width:20px;height:20px;fill:currentColor}
.btn:disabled{opacity:.6;cursor:default}
.under{margin-top:10px;font-size:14px;color:var(--text-muted)}
section{padding:36px 0}
h2{font-size:clamp(22px,4vw,28px);font-weight:400;letter-spacing:-.01em;margin-bottom:20px}
.cards{list-style:none;display:grid;gap:12px}
.card{display:flex;gap:14px;align-items:flex-start;background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:16px;padding:18px 18px}
.card strong{font-weight:600;color:var(--text-primary)}
.card div{color:var(--text-secondary)}
.card__num{flex:none;width:28px;height:28px;border-radius:50%;border:1px solid var(--border-active);color:var(--gold-300);display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:600}
.card__dot{flex:none;width:8px;height:8px;margin-top:10px;border-radius:50%;background:var(--gold-500)}
.lead{color:var(--text-secondary)}
.trust{border-left:2px solid var(--gold-500);padding:4px 0 4px 16px;color:var(--text-secondary);font-style:italic}
.chat{background:var(--bg-base);border:1px solid var(--border-subtle);border-radius:20px;padding:18px 14px;display:grid;gap:12px}
.chat__label{font-size:13px;color:var(--text-muted);margin-bottom:12px}
.msg{display:flex;gap:8px;align-items:flex-end}
.msg--user{justify-content:flex-end}
.msg__avatar{width:28px;height:28px;border-radius:8px;flex:none}
.msg__bubble{max-width:82%;padding:10px 14px;border-radius:16px;font-size:15px;line-height:1.5}
.msg--ora .msg__bubble{background:var(--bg-elevated);border-bottom-left-radius:4px}
.msg--user .msg__bubble{background:rgba(200,153,78,.16);border:1px solid rgba(200,153,78,.22);border-bottom-right-radius:4px}
.msg__who{display:block;font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--gold-300);margin-bottom:2px}
.msg--user .msg__who{color:var(--text-muted)}
.note{font-size:14px;color:var(--text-secondary);background:var(--bg-card);border:1px solid var(--border-default);border-radius:12px;padding:14px 16px}
.price{background:var(--bg-card);border:1px solid var(--border-active);border-radius:20px;padding:28px 22px;text-align:center;
background-image:radial-gradient(ellipse at top,rgba(200,153,78,.10) 0%,transparent 60%)}
.price h2{margin-bottom:12px}
.price p{color:var(--text-secondary);margin-bottom:10px}
.price .btn{margin-top:10px}
.price .under{margin-top:14px}
.form{margin-top:8px;display:grid;gap:14px;text-align:left;max-width:460px;margin-left:auto;margin-right:auto}
.form input[type=email]{width:100%;min-height:52px;padding:0 16px;border-radius:12px;border:1px solid var(--border-default);background:var(--bg-input);color:var(--text-primary);font:400 16px var(--font)}
.form input[type=email]:focus{outline:none;border-color:var(--border-active)}
.consent{display:flex;gap:10px;align-items:flex-start;font-size:14px;color:var(--text-secondary);line-height:1.5;cursor:pointer}
.consent input{flex:none;width:20px;height:20px;margin-top:1px;accent-color:#C8994E}
.form .btn{width:100%}
.form__msg{display:none;font-size:15px;padding:12px 14px;border-radius:12px}
.form__ok{background:rgba(120,190,140,.12);border:1px solid rgba(120,190,140,.35);color:#cfe9d6}
.form__err{background:rgba(220,110,110,.10);border:1px solid rgba(220,110,110,.35);color:#f0c9c9}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.disclaimer{font-size:13px;color:var(--text-muted);line-height:1.6}
footer{border-top:1px solid var(--border-subtle);padding:24px 0 40px;font-size:13px;color:var(--text-muted)}
footer .container{display:flex;flex-wrap:wrap;gap:8px 18px;justify-content:space-between}
footer a{color:var(--text-secondary);text-decoration:none}
footer a:hover{color:var(--gold-300)}
@media (max-width:560px){body{font-size:16px}.hero{padding:40px 0 28px}.btn{width:100%;padding:0 16px;font-size:16px}.sub{font-size:17px}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""

HEAD_LANG_JS = r"""(function(){var l=null;try{var p=new URLSearchParams(location.search).get('lang');if(p==='en'||p==='ru')l=p;
if(!l){try{l=localStorage.getItem('ora_lang')}catch(e){}}
if(l!=='en'&&l!=='ru'){var ls=(navigator.languages&&navigator.languages.length)?navigator.languages:[navigator.language||'ru'];
l=ls.some(function(x){return /^(ru|uk|be|kk)\b/i.test(x)})?'ru':'en'}}catch(e){l='ru'}
window.ORA_LANG=l;document.documentElement.lang=l;document.documentElement.setAttribute('data-ol',l);})();"""

APPLE_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.37 12.6c-.02-2.3 1.88-3.4 1.96-3.46-1.07-1.56-2.73-1.78-3.32-1.8-1.41-.14-2.76.83-3.48.83-.72 0-1.82-.81-3-.79-1.54.02-2.96.9-3.76 2.28-1.6 2.78-.41 6.9 1.15 9.15.76 1.1 1.67 2.34 2.86 2.3 1.15-.05 1.58-.74 2.97-.74 1.38 0 1.78.74 2.99.72 1.24-.02 2.02-1.12 2.77-2.23.87-1.28 1.23-2.52 1.25-2.58-.03-.01-2.4-.92-2.42-3.66zM14.1 5.86c.63-.77 1.06-1.83.94-2.89-.91.04-2.01.61-2.66 1.37-.58.67-1.1 1.76-.96 2.79 1.01.08 2.05-.52 2.68-1.27z"/></svg>'


def page_js(page):
    cfg = {
        "page": page, "sb": SUPABASE_URL, "key": SUPABASE_KEY, "appId": APP_ID, "pt": ORA_PT,
        "titles": {l: PAGES[page][l]["title"] for l in ("ru", "en")},
        "descs": {l: PAGES[page][l]["description"] for l in ("ru", "en")},
        "consent": COMMON["en"]["form_consent"],
        "sending": COMMON["en"]["form_sending"],
    }
    return "var ORA_CFG=" + json.dumps(cfg, ensure_ascii=False) + ";\n" + r"""
(function(){
  var C=ORA_CFG,q=new URLSearchParams(location.search),H=document.documentElement;
  function lang(){return H.getAttribute('data-ol')==='en'?'en':'ru'}
  function clean(v,n){return (v||'').toLowerCase().replace(/[^a-z0-9_-]/g,'').slice(0,n)}
  // Метка ячейки: ?s=<метка> (например meta-ru-a-es) или utm_source; запоминается на визит.
  var ct=clean(q.get('s')||q.get('utm_source'),30);
  try{if(ct)sessionStorage.setItem('ora_ct',ct);else ct=sessionStorage.getItem('ora_ct')||''}catch(e){}
  var tz='';try{tz=(Intl.DateTimeFormat().resolvedOptions().timeZone||'').replace(/[^A-Za-z0-9_\/+-]/g,'').slice(0,40)}catch(e){}
  // Свои заходы не считаются: один раз открыть www.ora-app.io/?me=1 (общий флаг с главной).
  var me=false;try{var m=q.get('me');if(m==='1')localStorage.setItem('ora_me','1');if(m==='0')localStorage.removeItem('ora_me');me=localStorage.getItem('ora_me')==='1'}catch(e){}
  var bot=!!navigator.webdriver||/bot|crawl|spider|slurp|preview|headless|lighthouse|pagespeed|facebookexternalhit|telegrambot|curl|wget|python|node-fetch|vercel/i.test(navigator.userAgent||'');
  var ua=navigator.userAgent||'';
  var browser=bot?'bot':/Instagram/i.test(ua)?'instagram':/FBAN|FBAV|FB_IAB|FBIOS/i.test(ua)?'facebook':/Barcelona|Threads/i.test(ua)?'threads':
    /Telegram/i.test(ua)?'telegram':/LinkedInApp/i.test(ua)?'linkedin':/VKClient|vkontakte/i.test(ua)?'vk':/WhatsApp/i.test(ua)?'whatsapp':
    /SamsungBrowser/i.test(ua)?'samsung':/Edg\//i.test(ua)?'edge':/Firefox|FxiOS/i.test(ua)?'firefox':/Chrome|CriOS/i.test(ua)?'chrome':/Safari/i.test(ua)?'safari':'other';
  // Событие в public.landing_events (без IP и cookies); каждое — не чаще раза за сессию вкладки на страницу.
  function track(ev,extra){
    if(me||bot||document.prerendering)return;
    var k='ora_'+ev+'_'+C.page;try{if(sessionStorage.getItem(k)==='1')return;sessionStorage.setItem(k,'1')}catch(e){}
    var ref='';try{ref=new URL(document.referrer).hostname.replace(/^www\./,'').slice(0,40)}catch(e){}
    if(ref===location.hostname.replace(/^www\./,''))ref='';
    var body={event:ev,page:C.page,ct:ct||null,lang:lang(),device:innerWidth<=720?'mobile':'desktop'};
    if(ev==='visit'){body.ref=ref||null;body.browser=browser;body.tz=tz||null}
    try{fetch(C.sb+'/landing_events',{method:'POST',keepalive:true,headers:{apikey:C.key,'Content-Type':'application/json',Prefer:'return=minimal'},body:JSON.stringify(body)}).catch(function(){})}catch(e){}
  }
  track('visit');

  // Ссылки App Store → ссылка кампании: ct = метка ячейки, а без метки lp-<страница> (установки по портрету видны всегда).
  var url='https://apps.apple.com/app/apple-store/id'+C.appId+'?pt='+C.pt+'&ct='+encodeURIComponent(ct||('lp-'+C.page))+'&mt=8';
  document.querySelectorAll('a[data-appstore]').forEach(function(a){a.href=url;a.addEventListener('click',function(){track('appstore_click')})});

  // Язык: переключатель RU/EN без перезагрузки.
  function applyLang(l){
    H.lang=l;H.setAttribute('data-ol',l);try{localStorage.setItem('ora_lang',l)}catch(e){}
    document.title=C.titles[l];var d=document.querySelector('meta[name=description]');if(d)d.content=C.descs[l];
    document.querySelectorAll('.lang-switch button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.lang===l))});
    try{var u=new URL(location.href);u.searchParams.set('lang',l);history.replaceState(null,'',u)}catch(e){}
  }
  document.querySelectorAll('.lang-switch button').forEach(function(b){b.addEventListener('click',function(){applyLang(b.dataset.lang)})});
  applyLang(lang());

  // Waitlist (только EN): email → public.waitlist (RLS: только INSERT), счётчик → landing_events (waitlist_signup, без email).
  var f=document.getElementById('waitlistForm');if(!f)return;
  var btn=document.getElementById('waitlistBtn'),ok=document.getElementById('waitlistOk'),err=document.getElementById('waitlistErr');
  f.addEventListener('submit',function(ev){
    ev.preventDefault();err.style.display='none';
    if(f.elements.company.value){f.style.display='none';ok.style.display='block';return}
    var email=f.elements.email.value.trim();
    if(!f.elements.consent.checked||!email)return;
    var label=btn.textContent;btn.disabled=true;btn.textContent=C.sending;
    fetch(C.sb+'/waitlist',{method:'POST',headers:{apikey:C.key,'Content-Type':'application/json',Prefer:'return=minimal'},
      body:JSON.stringify({email:email,page:C.page,lang:lang(),ct:ct||null,tz:tz||null,consent:true,consent_text:C.consent})})
    .then(function(r){
      if(r.status===201){track('waitlist_signup');return true}
      if(r.status===409)return true; // этот email уже в списке — для человека это успех, второй раз не считаем
      throw new Error('status '+r.status);
    })
    .then(function(){f.style.display='none';ok.style.display='block';ok.focus&&ok.focus()})
    .catch(function(){btn.disabled=false;btn.textContent=label;err.style.display='block'});
  });
  document.querySelectorAll('a[href="#waitlist"]').forEach(function(a){a.addEventListener('click',function(){setTimeout(function(){var i=document.getElementById('waitlistEmail');if(i)i.focus({preventScroll:true})},450)})});
})();
"""


def build(page):
    P = PAGES[page]
    ru, en = P["ru"], P["en"]
    privacy_ru = f'<a href="{COMMON["ru"]["privacy_href"]}">{e(COMMON["ru"]["privacy"])}</a>'
    privacy_en = f'<a href="{COMMON["en"]["privacy_href"]}">{e(COMMON["en"]["privacy"])}</a>'
    consent_en = e(COMMON["en"]["form_consent"]).replace("See the privacy policy.", f'See the <a href="/privacy?lang=en#waitlist-en" target="_blank" rel="noopener">privacy policy</a>.')

    hero_cta = (
        f'<div data-l="ru"><a class="btn" data-appstore href="https://apps.apple.com/app/id{APP_ID}">{APPLE_SVG}{e(COMMON["ru"]["hero_btn"])}</a>'
        f'<p class="under">{e(COMMON["ru"]["hero_under"])}</p></div>'
        f'<div data-l="en"><a class="btn" href="#waitlist">{e(COMMON["en"]["hero_btn"])}</a>'
        f'<p class="under">{e(COMMON["en"]["hero_under"])}</p></div>'
    )

    extra = []
    if "why" in ru:
        extra.append(f'<section><div class="container"><h2>{t("why_title")}</h2>{p(page, "why", "p", "lead")}</div></section>')
    if "trust" in ru:
        extra.append(f'<section><div class="container">{p(page, "trust", "p", "trust")}</div></section>')

    note = ""
    if "extra_note" in ru:
        note = f'<section><div class="container">{p(page, "extra_note", "p", "note")}</div></section>'

    price = f"""
<section id="price"><div class="container">
  <div class="price" data-l="ru">
    <h2>{e(COMMON["ru"]["price_title"])}</h2>
    <p>{e(COMMON["ru"]["price_text"])}</p>
    <p>{e(COMMON["ru"]["price_platform"])}</p>
    <a class="btn" data-appstore href="https://apps.apple.com/app/id{APP_ID}">{APPLE_SVG}{e(COMMON["ru"]["price_btn"])}</a>
    <p class="under">{e(COMMON["ru"]["price_premium"])}</p>
  </div>
  <div class="price" data-l="en">
    <h2>{e(COMMON["en"]["price_title"])}</h2>
    <p>{e(COMMON["en"]["price_text"])}</p>
    <p>{e(COMMON["en"]["price_platform"])}</p>
    <a class="btn" href="#waitlist">{e(COMMON["en"]["price_btn"])}</a>
  </div>
</div></section>
<section id="waitlist" data-l="en" style="scroll-margin-top:72px"><div class="container">
  <div class="price">
    <h2>{e(COMMON["en"]["form_title"])}</h2>
    <p>{e(COMMON["en"]["form_text"])}</p>
    <form class="form" id="waitlistForm">
      <label class="hp" aria-hidden="true">Company <input type="text" name="company" tabindex="-1" autocomplete="off" /></label>
      <input type="email" id="waitlistEmail" name="email" required autocomplete="email" inputmode="email" placeholder="{e(COMMON["en"]["form_email"])}" aria-label="{e(COMMON["en"]["form_email"])}" />
      <label class="consent"><input type="checkbox" name="consent" required /><span>{consent_en}</span></label>
      <button class="btn" id="waitlistBtn" type="submit">{e(COMMON["en"]["form_btn"])}</button>
      <p class="under" style="text-align:center;margin-top:0">{e(COMMON["en"]["form_note"])}</p>
    </form>
    <p class="form__msg form__ok" id="waitlistOk" tabindex="-1" role="status">{e(COMMON["en"]["form_ok"])}</p>
    <p class="form__msg form__err" id="waitlistErr" role="alert">{e(COMMON["en"]["form_err"])}</p>
  </div>
</div></section>"""

    return f"""<!DOCTYPE html>
<html lang="ru" data-ol="ru">
<head>
<meta charset="UTF-8" />
<!-- СГЕНЕРИРОВАНО tools/build_persona_pages.py из tools/persona_content.py — правьте там, не здесь. -->
<script>{HEAD_LANG_JS}</script>
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta name="robots" content="noindex, follow" />
<title>{e(ru["title"])}</title>
<meta name="description" content="{e(ru["description"])}" />
<meta property="og:title" content="{e(ru["title"])}" />
<meta property="og:description" content="{e(ru["description"])}" />
<meta property="og:url" content="https://www.ora-app.io/{page}" />
<meta name="apple-itunes-app" content="app-id={APP_ID}" />
<link rel="canonical" href="https://www.ora-app.io/{page}" />
<link rel="icon" type="image/png" href="/ora-icon.png" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet" />
<style>{CSS}</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">{WORDMARK}</svg>
<nav class="nav"><div class="container nav__inner">
  <span class="nav__logo"><img src="/ora-icon.png" alt="ORA" width="32" height="32" /><svg class="nav__wordmark" role="img" aria-label="ORA ARTHA"><use href="#ora-artha-wordmark"/></svg></span>
  <div class="lang-switch" role="group" aria-label="Язык / Language"><button type="button" data-lang="ru" aria-pressed="true">RU</button><button type="button" data-lang="en" aria-pressed="false">EN</button></div>
</div></nav>

<header class="hero"><div class="container">
  {p(page, "eyebrow", "div", "eyebrow")}
  {p(page, "h1", "h1")}
  {p(page, "sub", "p", "sub")}
  {hero_cta}
</div></header>

<section><div class="container">
  <h2>{t("pains_title")}</h2>
  {section_both(page, "pains", lambda x: '<ol class="cards">' + cards(x, True) + '</ol>', lambda x: '<ol class="cards">' + cards(x, True) + '</ol>')}
</div></section>

<section><div class="container">
  <h2>{t("helps_title")}</h2>
  {section_both(page, "helps", lambda x: '<ul class="cards">' + cards(x, False) + '</ul>', lambda x: '<ul class="cards">' + cards(x, False) + '</ul>')}
</div></section>

{"".join(extra)}

<section><div class="container">
  <h2>{t("dialog_title")}</h2>
  {t("dialog_label", "p", "chat__label")}
  <div class="chat" data-l="ru">{dialog(ru["dialog"], "ru")}</div>
  <div class="chat" data-l="en">{dialog(en["dialog"], "en")}</div>
</div></section>

{note}
{price}

<section><div class="container">
  <p class="disclaimer" data-l="ru">{e(COMMON["ru"]["disclaimer"])} → {privacy_ru}</p>
  <p class="disclaimer" data-l="en">{e(COMMON["en"]["disclaimer"])} → {privacy_en}</p>
</div></section>

<footer><div class="container">
  <span>© 2026 ORA ARTHA</span>
  <span>
    <a data-l="ru" href="{COMMON["ru"]["privacy_href"]}">{e(COMMON["ru"]["privacy"])}</a><a data-l="en" href="{COMMON["en"]["privacy_href"]}">{e(COMMON["en"]["privacy"])}</a>
    &nbsp;·&nbsp;
    <a data-l="ru" href="{COMMON["ru"]["terms_href"]}">{e(COMMON["ru"]["terms"])}</a><a data-l="en" href="{COMMON["en"]["terms_href"]}">{e(COMMON["en"]["terms"])}</a>
    &nbsp;·&nbsp; <a href="mailto:hello@ora-app.io">hello@ora-app.io</a>
  </span>
</div></footer>

<script>{page_js(page)}</script>
</body>
</html>
"""


if __name__ == "__main__":
    for pg in PAGES:
        out = os.path.join(ROOT, f"{pg}.html")
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(build(pg))
        print("wrote", out, os.path.getsize(out), "bytes")
