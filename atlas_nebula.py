from pathlib import Path
import math, random, json
from PyQt6.QtCore import Qt, QTimer, QElapsedTimer, QRectF, QPointF
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontDatabase,
    QPainter,
    QPainterPath,
    QLinearGradient,
    QRadialGradient,
    QPixmap,
    QBrush,
)
from PyQt6.QtWidgets import QWidget, QPushButton, QLabel, QCheckBox
from PyQt6.QtWebEngineCore import QWebEngineScript
from settings import read_int


def sharp_pixmap(widget):
    ratio = widget.devicePixelRatioF()
    pix = QPixmap(widget.size() * ratio)
    pix.setDevicePixelRatio(ratio)
    return pix


class Sleep(QWidget):
    def __init__(self):
        super().__init__()
        self.clock = QElapsedTimer()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.bg = None
        self.family = "DejaVu Sans"
        for name in QFontDatabase.families():
            if name.lower().startswith("ziren"):
                self.family = name
                break
        self.setAccessibleName("Sleep Mode. Select the Atlas logo to return.")

    def showEvent(self, event):
        self.clock.start()
        if not getattr(self, "light", False):
            self.timer.start(80)

    def hideEvent(self, event):
        self.timer.stop()
        self.bg = None

    def tick(self):
        self.update(self.width() - 175, 0, 175, 160)

    def resizeEvent(self, event):
        self.bg = None

    def background(self):
        w, h = self.width(), self.height()
        pix = sharp_pixmap(self)
        pix.fill(QColor("#0b0914"))
        p = QPainter(pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        for x, y, r, c in [
            (0.06, 0.94, 0.68, "#342050"),
            (0.93, 0.03, 0.52, "#28204a"),
            (0.65, 0.64, 0.38, "#19112b"),
        ]:
            glow = QRadialGradient(QPointF(x * w, y * h), r * w)
            glow.setColorAt(0, QColor(c))
            glow.setColorAt(1, QColor(16, 9, 34, 0))
            p.fillRect(pix.rect(), QBrush(glow))
        rng = random.Random(307)
        p.setPen(Qt.PenStyle.NoPen)
        for _ in range(w * h // 6400):
            x, y = rng.random() * w, rng.random() * h
            if 0.18 * w < x < 0.82 * w and 0.37 * h < y < 0.63 * h:
                continue
            p.setBrush(QColor(218, 202, 255, rng.randint(35, 155)))
            size = rng.uniform(0.4, 1.15)
            p.drawEllipse(QPointF(x, y), size, size)
        font = QFont(self.family)
        font.setPixelSize(120)
        font.setWeight(QFont.Weight.Black)
        path = QPainterPath()
        path.addText(0, 0, font, "Sleep Mode")
        box = path.boundingRect()
        scale = min(w * 0.68 / box.width(), h * 0.16 / box.height(), 1.38)
        p.save()
        p.translate(w / 2, h * 0.48)
        p.scale(scale, scale)
        p.translate(-box.center())
        tint = QLinearGradient(box.topLeft(), box.bottomLeft())
        tint.setColorAt(0, QColor("#ffffff"))
        tint.setColorAt(1, QColor("#c6adff"))
        p.strokePath(path, self.title_pen())
        p.fillPath(path, QBrush(tint))
        p.restore()
        font = QFont("Sans Serif")
        font.setPixelSize(15)
        p.setFont(font)
        p.setPen(QColor("#b6a7d2"))
        p.drawText(
            QRectF(0, h * 0.48 + scale * box.height() / 2 + 24, w, 30),
            Qt.AlignmentFlag.AlignCenter,
            "Click the Atlas logo to return",
        )
        p.end()
        return pix

    def title_pen(self):
        from PyQt6.QtGui import QPen

        return QPen(QColor("#dacaff"), 3.5 if self.family == "DejaVu Sans" else 1)

    def paintEvent(self, event):
        if self.bg is None or self.bg.devicePixelRatio() != self.devicePixelRatioF():
            self.bg = self.background()
        p = QPainter(self)
        p.drawPixmap(0, 0, self.bg)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = 0 if getattr(self, "light", False) else self.clock.elapsed() / 1000
        p.translate(self.width() - 112, 97 + 4 * math.sin(t * 0.85))
        disc, cut = QPainterPath(), QPainterPath()
        disc.addEllipse(QPointF(0, 0), 21, 21)
        cut.addEllipse(QPointF(9, -7), 19, 19)
        p.fillPath(disc.subtracted(cut), QColor("#e1d5ff"))
        p.setPen(QColor("#c6adff"))
        for i, ch in enumerate("zzz.."):
            f = QFont("DejaVu Sans")
            f.setBold(True)
            f.setPixelSize([13, 17, 21, 16, 16][i])
            p.setFont(f)
            p.drawText(
                QPointF(
                    [15, 26, 40, 55, 62][i] + 2 * math.sin(t + i),
                    [-14, -25, -37, -38, -38][i] + 4 * math.sin(t * 1.1 - i * 0.65),
                ),
                ch,
            )
        p.end()


def style_settings(dialog):
    for item in dialog.findChildren(QCheckBox):
        if item.text().startswith("Hide chats"):
            item.setText("Start Atlas in Sleep Mode")
    for item in dialog.findChildren(QLabel):
        item.setText(
            item.text()
            .replace("v0.2.0", "v0.8.1-beta.1")
            .replace("Personalize your experience", "Nebula  ·  Appearance and privacy")
        )


def apply_nebula(window):
    stack = window.stack
    index = stack.currentIndex()
    old = stack.widget(1)
    stack.insertWidget(1, Sleep())
    stack.setCurrentIndex(index)
    stack.removeWidget(old)
    old.deleteLater()
    bar = window.sidebar
    bar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    bar.setStyleSheet(
        bar.styleSheet()
        + """
        QWidget#sidebar {background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #211832,stop:1 #100c1c);border-right:1px solid #38294c;}
        QPushButton:hover {background:#453063;color:#f1e6ff;}
    """
    )
    for btn in bar.findChildren(QPushButton):
        if btn.toolTip() == "Privacy Mode":
            btn.setText("☾")
            btn.setToolTip("Toggle Sleep Mode")
            btn.setAccessibleName("Toggle Sleep Mode")
    for label in bar.findChildren(QLabel):
        if label.text() == "v0.2.0":
            label.setText("v0.8.1-beta.1")
    css = """
    #app, #app * {
      --panel-background:#171223!important;
      --panel-header-background:#20182f!important;
      --background-default:#151120!important;
      --background-default-hover:#2a203c!important;
      --background-default-active:#392855!important;
      --conversation-panel-background:#100d19!important;
      --incoming-background:#282038!important;
      --outgoing-background:#50357a!important;
      --outgoing-background-deeper:#402962!important;
      --compose-panel-background:#1c1629!important;
      --primary-strong:#f6f1ff!important;
      --primary:#eae1fc!important;
      --secondary:#c3b6d8!important;
      --unread-marker-background:#c7a3ff!important;
      --unread-marker-text:#180f24!important;
      --icon-lighter:#bba9db!important;
    }
    #app #side, #app #pane-side, #app #main {background-color:#151120!important;color:#eee8fa!important}
    #app #main header, #app #main footer, #app #side header {background-color:#20182f!important;color:#eee8fa!important}
    #app #pane-side [role=row]:hover {background-color:#322447!important}
    """
    script = QWebEngineScript()
    script.setName("Atlas Nebula")
    script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentReady)
    script.setWorldId(QWebEngineScript.ScriptWorldId.ApplicationWorld.value)
    script.setSourceCode(
        "(()=>{const s=document.createElement('style');s.textContent="
        + json.dumps(css)
        + ";document.head.appendChild(s)})()"
    )
    window.page.scripts().insert(script)


GLASS_JS = "(()=>{\n const q=(s,n=document)=>n.querySelector(s);\n const mark=(n,k)=>{if(n&&n.dataset.ag!==k){n.dataset.ag=k}};\n const rect=n=>n.getBoundingClientRect();\n const solid=n=>!['transparent','rgba(0, 0, 0, 0)'].includes(getComputedStyle(n).backgroundColor);\n \n function corners(hoverOnly=false){if(document.hidden)return;\n for(const bubble of document.querySelectorAll(hoverOnly?'#main [data-ag=sent]:hover, #main :hover > [data-ag=sent]':'#main [data-ag=sent]')){\n const b=rect(bubble),root=bubble.parentElement;\n if(!root)continue;\n for(const svg of root.querySelectorAll('svg')){\n const a=rect(svg);\n if(a.width>4&&a.width<=12&&a.height>=8&&a.height<=17&&Math.abs(a.left-b.right)<5&&Math.abs(a.top-b.top)<6){\n svg.setAttribute('data-atlas-tail','');\n }\n }\n if(!root.matches(':hover'))continue;\n for(const el of root.querySelectorAll('div,span,button')){\n if(el===bubble||el.contains(bubble)||el.hasAttribute('data-atlas-hover'))continue;\n const a=rect(el);\n if(a.width<14||a.width>95||a.height>60||a.height<10||Math.abs(a.right-b.right)>25||Math.abs(a.top-b.top)>21)continue;\n const st=getComputedStyle(el);\n if(st.backgroundImage.includes('gradient')||el.querySelector('[data-icon*=\"down\"],[data-icon*=\"chevron\"]')&&solid(el)){\n el.setAttribute('data-atlas-hover','purple');\n }\n }\n }\n \n }\n function scan(mask){if(document.hidden)return;\n \n const pane=q('#pane-side');\n if(pane && (mask&1)){\n mark(pane,'list');\n for(const card of pane.querySelectorAll('[role=row],[role=listitem]')){\n mark(card,'card');\n for(const item of card.querySelectorAll('div:not([data-ag])')){\n if(item.offsetWidth>card.offsetWidth*.72&&item.offsetHeight>card.offsetHeight*.65&&solid(item))mark(item,'clear');\n }\n }\n }\n if(!(mask&2))return;\n const main=q('#main');if(!main)return;\n const r=rect(main);\n let wall=null;\n for(const n of document.elementsFromPoint(r.left+r.width*.51,r.top+r.height*.55)){\n if(n===main)break;\n if(!main.contains(n)||n.clientWidth<r.width*.75||n.clientHeight<r.height*.36)continue;\n if(/auto|scroll/.test(getComputedStyle(n).overflowY)){wall=n;break}\n }\n if(!wall)wall=q('[data-ag=wall]',main)||main;\n for(const n of main.querySelectorAll('[data-ag=wall]'))if(n!==wall)n.removeAttribute('data-ag');\n mark(wall,'wall');\n for(const layer of main.querySelectorAll('div:not([data-ag])')){\n if(layer.closest('[data-ag=received],[data-ag=sent],[role=row],footer,header'))continue;\n if(layer.offsetWidth<r.width*.90||layer.offsetHeight<r.height*.5)continue;\n if(layer.closest('header,footer,[role=dialog],[data-ag=received],[data-ag=sent]'))continue;\n if(layer.querySelector('video,img')&&!layer.contains(wall)&&!layer.querySelector('[data-ag=received],[data-ag=sent]'))continue;\n mark(layer,'skyline');\n }\n const bounds=rect(wall);\n const top=q('header',main),bottom=q('footer',main);\n const y0=top?rect(top).bottom:r.top,y1=bottom?rect(bottom).top:r.bottom;\n for(const n of wall.querySelectorAll('div:not([data-ag])')){\n if(n.closest(\"[data-ag=sent],[data-ag=received]\")||n.offsetHeight<26||n.offsetWidth<44)continue;\n const b=rect(n);\n if(b.bottom<y0||b.top>y1||n.closest('header,footer,[role=dialog],[contenteditable=true]'))continue;\n if(b.width>bounds.width*.94&&b.height>bounds.height*.85){\n if(solid(n)||getComputedStyle(n).backgroundImage!=='none')mark(n,'clear');\n continue;\n }\n if(b.width>bounds.width*.89||b.height>bounds.height*.93||!solid(n))continue;\n if(n.closest('[data-ag=received],[data-ag=sent],blockquote,[data-testid=quoted-message]'))continue;\n const left=b.left-bounds.left,right=bounds.right-b.right;\n if(Math.min(left,right)>bounds.width*.24||Math.min(left,right)<-4)continue;\n const style=getComputedStyle(n);\n if(!parseFloat(style.borderTopRightRadius)&&!parseFloat(style.borderBottomLeftRadius)&&!n.querySelector('[dir=auto],time,[data-icon*=check],.selectable-text'))continue;\n const row=n.closest('.message-in,.message-out,[data-id^=\"true_\"],[data-id^=\"false_\"]');\n const out=row?row.matches('.message-out,[data-id^=\"true_\"]'):right<left;\n mark(n,out?'sent':'received');\n }\n }\n let hoverTimer;\n function hover(e){if(settling)return;if(!e.target.closest?.(\"#main\"))return;clearTimeout(hoverTimer);hoverTimer=setTimeout(()=>corners(true),70)}\n document.addEventListener('pointerover',hover,true);\n let timer;\n\n let settling=0,dirty=0;\n function flush(){\n   timer=0;\n   if(document.hidden||settling)return;\n   const mask=dirty;dirty=0;\n   if(mask)scan(mask);\n   if(mask&2)corners();\n }\n function queue(bits){\n   dirty|=bits;\n   if(!document.hidden&&!settling&&!timer)timer=setTimeout(flush,330);\n }\n function schedule(){queue(3)}\n function delayScroll(e){\n   const zone=e.target.closest?.('#main,#pane-side');\n   if(!zone)return;\n   dirty|=zone.id==='main'?2:1;\n   clearTimeout(timer);timer=0;clearTimeout(hoverTimer);clearTimeout(settling);\n   settling=setTimeout(()=>{settling=0;flush()},160);\n }\n const obs=new MutationObserver(records=>{\n   if(document.hidden)return;\n   let bits=0;\n   for(const m of records){\n     const t=m.target;\n     if(t.closest('footer,[contenteditable=true],#main header'))continue;\n     if(t.closest('#pane-side'))bits|=1;\n     else if(t.closest('#main'))bits|=2;\n     else if(!t.closest('nav,header,[role=dialog]'))bits=3;\n     if(bits===3)break;\n   }\n   if(bits)queue(bits);\n });\n obs.observe(document.body,{childList:true,subtree:true});\n document.addEventListener('scroll',delayScroll,true);\n window.addEventListener('resize',schedule);\n document.addEventListener('visibilitychange',schedule);\n const retry=setTimeout(()=>{if(!document.hidden&&!q('#main [data-ag=sent],#main [data-ag=received]'))schedule()},2500);\n window.__agStop=()=>{document.removeEventListener('pointerover',hover,true);clearTimeout(hoverTimer);for(const n of document.querySelectorAll(\"[data-atlas-hover],[data-atlas-tail]\")){n.removeAttribute('data-atlas-hover');n.removeAttribute('data-atlas-tail')}obs.disconnect();clearTimeout(settling);clearInterval(retry);clearTimeout(timer);document.removeEventListener('scroll',delayScroll,true);window.removeEventListener('resize',schedule);document.removeEventListener('visibilitychange',schedule);for(const n of document.querySelectorAll(\"[data-ag]\"))n.removeAttribute('data-ag');delete window.__agStop};\n schedule();\n})();\n"
GLASS_CSS = '#app #main [data-ag=wall],#app #pane-side[data-ag=list] {\n background:linear-gradient(#09051926,#09051940),var(--atlas-photo) center/cover no-repeat!important;\n}\n#app #main [data-ag=wall]::before {background-image:none!important}\n#app #main [data-ag=received],#app #main [data-ag=sent],#app #pane-side [data-ag=card] {\n background:linear-gradient(145deg,#554b738c,#130d24bc)!important;\n backdrop-filter:none!important;\n border-radius:16px!important;\n box-shadow:inset 0 1px 1px #ffffff66,inset 1px 0 #ffffff26,inset -1px -1px #e9daff36,0 3px 9px #08031538!important;\n color:white!important;\n}\n#app #main [data-ag=sent],#app #pane-side [data-ag=card]:hover,#app #pane-side [data-ag=card]:has([aria-selected=true]) {\n background:linear-gradient(145deg,#9868d9ba,#3f226ebd)!important;\n}\n#app #pane-side [data-ag=clear]{background-color:transparent!important}\n#app #main header,#app #main footer {background:#211832!important}\n#app #main[data-ag=wall],#app #main [data-ag=wall],#app #pane-side[data-ag=list] {\n background-image:linear-gradient(#10092324,#09042030),var(--atlas-photo)!important;\n background-size:cover!important;background-position:center!important;\n}\n#app #main [data-ag=clear],#app #pane-side [data-ag=clear]{background:transparent!important}\n#app #main [data-ag=wall]::after,#app #main [data-ag=clear]::before {background-image:none!important}\n#app #main [data-ag=sent] [data-icon^=tail-],#app #main [data-ag=received] [data-icon^=tail-]{opacity:0!important}\n#app #main [data-ag=wall]::before,#app #main [data-ag=wall]::after,\n#app #main [data-asset-chat-background-dark],#app #main [data-asset-chat-background-light],\n#app #main [data-asset-chat-background],#app #main [data-testid=conversation-panel-wallpaper]{\n background-image:none!important;opacity:0!important;\n}\n#app #main [data-ag=received],#app #pane-side [data-ag=card]{\n background:linear-gradient(135deg,rgba(64,55,89,.69),rgba(23,17,43,.77))!important;\n backdrop-filter:none!important;\n}\n#app #main [data-ag=sent]{\n background:linear-gradient(135deg,rgba(128,83,195,.68),rgba(60,32,110,.76))!important;\n backdrop-filter:none!important;\n}\n#app #main [data-ag=sent],#app #main [data-ag=sent] *{\n --outgoing-background:#563688!important;--outgoing-background-deeper:#402466!important;\n --outgoing-background-rgb:86,54,136!important;\n --outgoing-background-deeper-rgb:64,36,102!important;\n}\n#app #main [data-icon*="tail-out"],#app #main [data-icon*="tail-in"],\n#app #main [data-testid*="tail-out"],#app #main [data-testid*="tail-in"],\n#app #main :is([data-ag=sent],[data-ag=received]) > :is(span,div):has(>svg[width="8"][height="13"]),\n#app #main svg[width="8"][height="13"]{visibility:hidden!important;pointer-events:none!important}\n#app #main [data-ag=sent] :is(div,span):has(> [data-icon*="down"]){\n background:linear-gradient(90deg,transparent,#513079 60%)!important;border-radius:12px!important\n}\n#app #main :is([data-ag=sent],.message-out,[data-id^="true_"]) :is([data-icon*="tail"],[data-testid*="tail"],svg[viewBox="0 0 8 13"],svg[viewBox="0 0 9 13"]),\n#app #main :is([data-ag=sent],.message-out) > :is(span,div):has(>svg[viewBox="0 0 8 13"]) {\n opacity:0!important;pointer-events:none!important\n}\n\n#app #main :is(.message-out,[data-id^="true_"],[data-ag=sent]) :is([data-icon*="down"],[data-icon*="chevron"],[data-testid*="down"]) {\n color:white!important;background:transparent!important\n}\n#app #main [data-atlas-hover="purple"],#app #main [data-atlas-hover="purple"]::before,#app #main [data-atlas-hover="purple"]::after {\n background:linear-gradient(90deg,transparent,#563880eb 65%)!important;\n border-radius:0 15px 12px 0!important;box-shadow:none!important\n}\n#app #main [data-atlas-tail]{opacity:0!important;pointer-events:none!important}\nhtml:has(#main),body:has(#main),#app:has(#main),#app :has(#main),\n#app #main,#app #main[data-ag=wall],#app #main [data-ag=wall],\n#app #main [data-ag=skyline],#app #main :has([data-ag=wall]),\n#app #main [data-ag=wall]::before,#app #main [data-ag=wall]::after,\n#app #main [data-ag=skyline]::before,#app #main [data-ag=skyline]::after,\n#app #main::before,#app #main::after {\n background:transparent!important; background-image:none!important;\n}\n#app #main [data-ag=wall],#app #main[data-ag=wall]{background-color:rgba(11,6,27,.14)!important}\n#app #pane-side[data-ag=list]{background:#151024!important}\n'
import base64
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QDialog

_original_apply = apply_nebula
_original_settings = style_settings


def low_power(window):
    return window.prefs.value("lite", False, type=bool)


def chat_skin(window):
    dim = read_int(window.prefs, "dusk/dim", 18, 0, 75) / 100
    rng = random.Random(307)
    layers = [f"linear-gradient(rgba(5,3,14,{dim}),rgba(5,3,14,{dim}))"]
    for _ in range(26):
        x, y = rng.randrange(100), rng.randrange(100)
        layers.append(
            f"radial-gradient(circle at {x}% {y}%,#ded2ff69 0.45px,transparent 1.1px)"
        )
    layers.extend(
        [
            "radial-gradient(ellipse at 6% 94%,#342050,transparent 67%)",
            "radial-gradient(ellipse at 93% 3%,#28204a,transparent 55%)",
        ]
    )
    css = (
        GLASS_CSS
        + "\n#app #main#main {background:#0b0914!important;background-image:"
        + ",".join(layers)
        + "!important;isolation:isolate;}"
    )
    if window.prefs.value("dusk/moon", True, type=bool):
        css += """
#app #main#main::before{content:"";position:absolute;right:42px;top:119px;
width:32px;height:32px;border-radius:50%;pointer-events:none;z-index:-1;
box-shadow:-8px 6px 0 0 #dfd4ff;animation:atlasFloat 5s steps(4) infinite alternate}
@keyframes atlasFloat{0%{transform:translateY(-3px)}25%{transform:translateY(-2.1px)}
50%{transform:translateY(0)}75%{transform:translateY(2.1px)}100%{transform:translateY(3px)}}
@media(prefers-reduced-motion:reduce){#app #main#main::before{animation:none}}
"""
    return css


def glass_mode(window, enabled, live=True):
    enabled = enabled and not low_power(window)
    signature = (
        enabled,
        window.prefs.value("dusk/moon", True, type=bool),
        read_int(window.prefs, "dusk/dim", 18, 0, 75),
    )
    if live and signature == getattr(window, "_skin_cfg", None):
        return
    window._skin_cfg = signature
    stack = window.stack
    stack.setObjectName("AtlasSky")
    if enabled:
        stack.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        stack.setStyleSheet("")
        window.page.setBackgroundColor(QColor("#0b0914"))
    else:
        window.page.setBackgroundColor(QColor("#100d1f"))
        stack.setStyleSheet("")
    scripts = window.page.scripts()
    if hasattr(window, "glass_script"):
        scripts.remove(window.glass_script)
        del window.glass_script
    src = "window.__agStop?.();document.getElementById('atlas-glass')?.remove();"
    if enabled:
        css = chat_skin(window)
        src += (
            "(()=>{const el=document.createElement('style');el.id='atlas-glass';el.textContent="
            + json.dumps(css)
            + ";document.head.appendChild(el)})();"
        )
        src += GLASS_JS
        script = QWebEngineScript()
        script.setName("Atlas glass")
        script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentReady)
        script.setWorldId(QWebEngineScript.ScriptWorldId.ApplicationWorld.value)
        script.setSourceCode(src)
        scripts.insert(script)
        window.glass_script = script
    if live:
        window.page.runJavaScript(
            src, QWebEngineScript.ScriptWorldId.ApplicationWorld.value
        )


def apply_nebula(window):
    _original_apply(window)
    from PyQt6.QtGui import QShortcut, QKeySequence
    from PyQt6.QtWidgets import QMessageBox

    window.glass_check = QShortcut(QKeySequence("Ctrl+Shift+G"), window)

    def check():
        window.page.runJavaScript(
            """['wall','received','sent','card','clear','skyline'].map(k=>k+' '+document.querySelectorAll('[data-ag='+k+']').length).join(', ') + ' / main '+document.querySelectorAll('#main').length+' / blocks '+document.querySelectorAll('#main div').length""",
            lambda counts: QMessageBox.information(
                window, "Glass diagnostics", str(counts)
            ),
        )

    window.glass_check.activated.connect(check)
    glass_mode(window, window.prefs.value("glass", True, type=bool), False)


def style_settings(dialog):
    _original_settings(dialog)
    window = dialog.parentWidget()
    dialog.setFixedHeight(470)
    option = QCheckBox("Nebula wallpaper and glass chats", dialog)
    option.setChecked(window.prefs.value("glass", True, type=bool))
    dialog.layout().insertWidget(6, option)

    def save():
        enabled = option.isChecked()
        if enabled != window.prefs.value("glass", True, type=bool):
            window.prefs.setValue("glass", enabled)
            glass_mode(window, enabled)

    sleep = window.stack.widget(1)
    family = sleep.family
    dialog.setFixedSize(510, 500)
    for widget in dialog.findChildren(QWidget):
        if isinstance(widget, (QPushButton, QLabel, QCheckBox)):
            font = QFont(family)
            font.setWeight(QFont.Weight.Black)
            widget.setFont(font)
            if isinstance(widget, QLabel) and widget.text() == "Atlas Settings":
                widget.setStyleSheet("font-size:30px; color:#e4d6ff; font-weight:900;")
            else:
                widget.setStyleSheet(widget.styleSheet() + "\nfont-weight:900;")
    dialog.accepted.connect(save)


MID_JS = "(cfg=>{\n window.__atlasMidStop?.();\n const style=document.createElement('style');\n style.textContent=`#app #pane-side :is([role=row],[role=listitem],[data-ag=card]) :is(span,div,bdi):not([data-icon]),\n#app #main :is(header,footer,[role=row],.message-in,.message-out,.selectable-text,[dir=auto],[contenteditable=true]) :is(span,div,bdi):not([data-icon]),\n#app #main :is(.selectable-text,[dir=auto],footer [contenteditable=true]){\n font-family:\"Inter\",\"Noto Sans Arabic\",\"Ubuntu\",\"DejaVu Sans\",sans-serif!important;\n}\n#app #pane-side :is([role=row],[role=listitem],[data-ag=card]) :is(span,div,bdi):not([data-icon]){\n font-weight:400!important;\n}\n#app #pane-side :is([role=row],[role=listitem],[data-ag=card]) span[title][dir],\n#app #pane-side :is([role=row],[role=listitem],[data-ag=card]) span[title][dir] span,\n#app #main header span[title][dir]{font-weight:600!important;letter-spacing:normal!important}\n#app #main :is(pre,code,pre span,code span){font-family:monospace!important}\n#app #pane-side [data-iris-typing],#app #pane-side [data-iris-typing] *,\n#app #main header [data-iris-typing],#app #pane-side [data-testid*=\"typing\"]{\n color:#d8baff!important;-webkit-text-fill-color:#d8baff!important;\n}\n#app #main [data-iris-new]:not([data-ag]){\n background:linear-gradient(135deg,rgba(128,83,195,.68),rgba(60,32,110,.76))!important;\n border-radius:16px!important;transition:none!important;\n}\n#app #main [data-iris-new]:not([data-ag]) [data-icon*=\"tail\"]{opacity:0!important}\n#app :is(#side,[data-am-panel],[data-am-search]) :is(input,[role=textbox],[contenteditable=true]){\n caret-color:#c69bff!important;\n}\n#app :is(#side,[data-am-panel],[data-am-search]) :is(div,label):focus-within:not(:has(#pane-side)):has([role=textbox],input,[contenteditable=true]),\n#app [data-am-search]:focus-within{\n border-color:#b492ff!important;outline-color:#b492ff!important;box-shadow:none!important;\n}\n#app [data-am-search]:focus-within{box-shadow:inset 0 0 0 2px #b492ff!important;border-radius:22px!important}\n\n #app #main [data-am-time]{background:#634198!important;color:white!important}\n #app #main footer :is([data-am-send],button:has([data-icon*=\"send\"]),[role=button]:has([data-icon*=\"send\"])){\n background:#ac80ff!important;color:#200d3c!important;border-radius:50%!important;box-shadow:none!important}\n #app #main footer [data-am-send] :is(svg,span,path){color:#200d3c!important}\n #app #main footer [data-am-send] path:not([fill=\"none\"]){fill:currentColor!important}\n #app #main footer [data-am-send]:hover{background:#c7a9ff!important}\n #app [data-am-panel]{background:#170f29!important}\n #app [data-am-search]{background:#302044!important}\n #app [data-am-brand]{position:relative!important;min-width:90px!important;min-height:34px!important;color:transparent!important}\n #app [data-am-brand]>*{visibility:hidden!important}\n #app [data-am-brand]::after{content:\"Atlas\";position:absolute;inset:0;display:flex;align-items:center;color:#f2ebff!important;font:900 28px/1 ${JSON.stringify(cfg.family)},sans-serif!important;letter-spacing:-1px;pointer-events:none;-webkit-text-stroke:.55px}\n #app [data-am-badge]{background:#bd96ff!important;color:#190c2d!important}\n #app [data-am-badge] *{color:#190c2d!important}\n #app [data-am-ink]{color:#c8a2ff!important}\n #app [data-am-dot]{fill:#bc92ff!important}\n #app [data-am-blur]{filter:blur(1.2px)!important}\n ${cfg.mask?'#app #pane-side :is([role=row],[role=listitem]):not(:hover) :is(img,span[dir],span[title]){filter:blur(5px)!important}':''}\n ${cfg.hide?'#app [data-am-badge]:not([data-am-plus]),#app [data-am-dot]{visibility:hidden!important}':''}\n \n#app #main footer :is([data-am-send],button[aria-label=\"Send\" i],[role=button][aria-label=\"Send\" i],button:has([data-icon*=\"send\" i]),[role=button]:has([data-icon*=\"send\" i])) {\n background:#b394ff!important;color:#210f38!important;border-color:transparent!important;border-radius:50%!important;box-shadow:none!important;transition:none!important\n}\n#app #main footer [data-am-send]:hover{background:#cdb9ff!important}\n#app #main footer [data-am-send] :is(div,span,svg),#app #main footer [data-am-send]::before,#app #main footer [data-am-send]::after {\n background:transparent!important;box-shadow:none!important;color:#210f38!important\n}\n#app #main footer [data-am-send] svg path:not([fill=\"none\"]){fill:#210f38!important}\n`;\n document.head.append(style);\n const add=(n,k)=>{if(!n.hasAttribute('data-am-'+k))n.setAttribute('data-am-'+k,'')};\n function green(c){\n const a=c.match(/[\\d.]+/g)?.map(Number);\n return a&&a[1]>a[0]*1.25&&a[1]>a[2]*1.14&&a[1]>45;\n }\n \n let composer, sendFrame=0;\n function paintSend(){\n   sendFrame=0;\n   if(!composer?.isConnected)return;\n   for(const btn of composer.querySelectorAll('button,[role=button]')){\n     if(btn.matches('[aria-label=\"Send\" i],[aria-label=\"إرسال\"]')||btn.querySelector('[data-icon*=\"send\" i]'))add(btn,'send');\n     else if(btn.querySelector('[data-icon*=\"mic\"],[data-icon*=\"voice\"]'))btn.removeAttribute('data-am-send');\n     else if(green(getComputedStyle(btn).backgroundColor))add(btn,'send');\n   }\n }\n function queueSend(){if(!document.hidden&&!sendFrame)sendFrame=requestAnimationFrame(paintSend)}\n const sendObserver=new MutationObserver(queueSend);\n function bindSend(){\n   const next=document.querySelector('#main footer');\n   if(next===composer)return;\n   sendObserver.disconnect();composer=next;\n   if(composer){\n     sendObserver.observe(composer,{childList:true,subtree:true,attributes:true,attributeFilter:['class','data-icon','aria-label','style']});\n     queueSend();\n   }\n }\n document.addEventListener('input',bindSend,true);\n bindSend();\n\n function scan(mask){bindSend();if(document.hidden)return;\n const main=document.querySelector('#main');\n if(main && (mask&2)){\n for(const el of main.querySelectorAll('footer button,footer [role=button],footer div,footer span')){\n const r=el.getBoundingClientRect();\n if(r.width>=28&&r.width<=68&&Math.abs(r.width-r.height)<8&&\n (el.querySelector('[data-icon*=\"send\"]')||green(getComputedStyle(el).backgroundColor)))add(el,'send');\n }\n for(const icon of main.querySelectorAll('[data-icon*=\"check\"],[data-icon*=\"msg-time\"],[data-testid*=\"msg-check\"],[data-testid=\"msg-meta\"],time')){\n let n=icon;\n for(let i=0;i<9&&n&&n!==main;i++,n=n.parentElement){\n if(n.offsetWidth>175||n.offsetHeight>48)break;\n if(n.offsetWidth>=32&&n.offsetHeight>=10&&green(getComputedStyle(n).backgroundColor))add(n,'time');\n }\n }\n }\n if(!(mask&1))return;\n const pane=document.querySelector('#pane-side');if(!pane)return;\n const p=pane.getBoundingClientRect();\n if(!p.width)return;\n // Sample only the area above the chat list and the navigation rail.\n const candidates=new Set();\n for(const x of [p.left+12,p.left+p.width*.45,p.right-35,Math.max(1,p.left-28)]){\n for(let y=Math.max(0,p.top-152);y<p.top;y+=17){\n for(const n of document.elementsFromPoint(x,y)){\n if(!n.closest('#app')||n.closest('#main,#pane-side,[role=dialog],[role=menu]'))continue;\n const r=n.getBoundingClientRect();\n if(r.right<=p.right+5&&r.width>35&&r.height>=20&&r.height<=innerHeight+2)candidates.add(n);\n }\n }\n }\n const roots=new Set([pane]);\n for(const n of candidates){\n const r=n.getBoundingClientRect();\n if(r.bottom<=p.top+6&&r.width>p.width*.65&&r.height<185||r.right<=p.left+3&&r.width>=45&&r.height>180){\n roots.add(n);\n if(r.width>p.width*.65&&r.width<p.width*.97&&r.height<52&&n.querySelector('input,[contenteditable=true],[role=textbox]'))add(n,'search');\n else if(!n.matches('button,[role=button],svg,input'))add(n,'panel');\n }\n if(r.width>=p.width*.96&&r.height>180&&r.left>=p.left-4)add(n,'panel');\n }\n document.querySelectorAll('#side header,#app header:not(#main header),#app nav').forEach(n=>{if(n.getBoundingClientRect().right<=p.right+5)roots.add(n)});\n const seen=new Set();\n for(const root of roots){\n if(root!==pane && root.parentElement && [...roots].some(p=>p!==root&&p.contains(root)))continue;\n for(const n of [root,...root.querySelectorAll('span,div,button,svg,circle,h1,h2,header')]){\n if(seen.has(n))continue;seen.add(n);\n if(n.closest('#main,[role=dialog],[role=menu]'))continue;\n const r=n.getBoundingClientRect();\n if(!r.width||!r.height||r.bottom<0||r.top>innerHeight||r.right>p.right+6)continue;\n const above=r.bottom<=p.top+5&&r.left>=p.left-3;\n if(above&&r.left<p.left+65&&r.width<185&&r.width>55&&r.height<=54&&!n.closest('[data-am-brand]')){\n if(n.matches('svg')&&r.width>72&&n.parentElement.childElementCount===1)add(n.parentElement,'brand');\n else if(!n.matches('svg')&&n.textContent.trim()==='WhatsApp'&&!n.querySelector('button,[role=button]'))add(n,'brand');\n }\n if(r.width>95||r.height>55||n.closest('[data-am-brand]'))continue;\n const s=getComputedStyle(n);\n if(n.matches('circle,svg')&&green(s.fill))add(n,'dot');\n if(green(s.backgroundColor)){\n if(above)add(n,'plus');\n add(n,'badge');\n }else if(green(s.color)&&!n.closest('[data-am-badge]'))add(n,'ink');\n }\n }\n }\n let timer,blurTimer,blurred;\n let resting=0;\n\n let dirty=0;\n function flush(){\n   timer=0;\n   if(document.hidden||resting)return;\n   const mask=dirty;dirty=0;\n   if(mask)scan(mask);\n }\n function queue(bits){\n   dirty|=bits;\n   if(!timer&&!resting&&!document.hidden)timer=setTimeout(flush,cfg.light?850:450);\n }\n function defer(){dirty|=2;clearTimeout(resting);resting=setTimeout(()=>{resting=0;flush()},180)}\n function schedule(){queue(3)}\n function clear(){blurred?.removeAttribute('data-am-blur');blurred=null}\n function scroll(e){\n if(e.target.closest?.('#main')){\n clearTimeout(timer);timer=0;defer();return;\n }\n if(!cfg.motion||!e.target.closest?.('#pane-side'))return;\n if(e.target!==blurred){clear();blurred=e.target;add(blurred,'blur')}\n clearTimeout(blurTimer);blurTimer=setTimeout(clear,85);\n }\n  const pending=new Set();\n let frame=0;\n function tint(){\n   frame=0;\n   const nodes=new Set();\n   for(const root of pending){\n     if(!root.isConnected)continue;\n     let n=root;\n     for(let i=0;i<6&&n&&n.id!=='main'&&n.id!=='pane-side';i++,n=n.parentElement)nodes.add(n);\n     if(root.childElementCount&&root.id!=='main'&&root.id!=='pane-side'){\n       const it=document.createTreeWalker(root,NodeFilter.SHOW_ELEMENT);\n       for(let i=0;i<110;i++){const child=it.nextNode();if(!child)break;nodes.add(child)}\n     }\n   }\n   pending.clear();\n   const updates=[];\n   for(const n of nodes){\n     if(!n.matches('span,div,bdi')||n.matches('[data-icon],[data-am-badge],[data-ag=sent],[data-ag=received]'))continue;\n     if(n.closest('#pane-side,#main header')){\n       if(n.childElementCount<4&&!n.closest('[data-am-badge]')&&green(getComputedStyle(n).color))updates.push([n,'data-iris-typing']);\n     }else if(n.closest('#main')&&!n.closest('header,footer,[role=dialog]')){\n       const c=getComputedStyle(n).backgroundColor;\n       if(green(c)&&n.offsetHeight>=16&&n.offsetWidth>=28)updates.push([n,'data-iris-new']);\n     }\n   }\n   for(const [n,a] of updates)n.setAttribute(a,'');\n }\n function early(records){\n   if(document.hidden)return;\n   let dirtyBits=0;\n   for(const rec of records){\n     if(rec.type!==\"childList\")continue;\n     const element=rec.target;\n     if(element.closest(\"footer,[contenteditable=true]\"))continue;\n     if(element.closest(\"#main\"))dirtyBits|=2;\n     else if(element.closest(\"#pane-side,#side,nav,header\"))dirtyBits|=1;\n     else dirtyBits=3;\n     if(dirtyBits===3)break;\n   }\n   if(dirtyBits)queue(dirtyBits);\n   if(document.hidden)return;\n   for(const record of records){\n     if(pending.size>=48)break;\n     const t=record.target.nodeType===1?record.target:record.target.parentElement;\n     if(!t?.closest('#main,#pane-side')||t.closest('footer,[contenteditable=true]'))continue;\n     if(record.type==='attributes'&&!t.closest('#pane-side,#main header'))continue;\n     if(!record.addedNodes.length)pending.add(t);\n     for(const n of record.addedNodes){\n       if(pending.size>=48)break;\n       pending.add(n.nodeType===1?n:t);\n     }\n   }\n   if(pending.size&&!frame)frame=requestAnimationFrame(tint);\n }\nconst observer=new MutationObserver(early);\n observer.observe(document.body,{childList:true,subtree:true,characterData:true});\n document.addEventListener('scroll',scroll,true);window.addEventListener('resize',schedule);\n document.addEventListener('visibilitychange',schedule);\n window.__atlasMidStop=()=>{\n sendObserver.disconnect();cancelAnimationFrame(sendFrame);document.removeEventListener('input',bindSend,true);\n observer.disconnect();cancelAnimationFrame(frame);pending.clear();\n for(const a of ['data-iris-new','data-iris-typing'])document.querySelectorAll('['+a+']').forEach(n=>n.removeAttribute(a));clearTimeout(resting);clearTimeout(timer);clearTimeout(blurTimer);clear();style.remove();\n document.removeEventListener('scroll',scroll,true);window.removeEventListener('resize',schedule);document.removeEventListener('visibilitychange',schedule);\n for(const k of ['time','send','brand','panel','search','plus','badge','ink','dot'])document.querySelectorAll('[data-am-'+k+']').forEach(n=>n.removeAttribute('data-am-'+k));\n };\n schedule();\n})\n"

_mid_apply = apply_nebula
_mid_settings = style_settings
_OPTIONS = [
    ("motion", "Soft blur in the chat list only"),
    ("mask", "Blur chat names and previews until hover"),
    ("hide", "Focus mode • hide unread badges"),
    ("sleepAway", "Sleep when switching to another app"),
]


def midnight(window, live=False):
    cfg = {k: window.prefs.value("mid/" + k, False, type=bool) for k, _ in _OPTIONS}
    cfg["family"] = window.stack.widget(1).family
    light = low_power(window)
    if light:
        cfg["motion"] = False
    cfg["light"] = light
    if live and getattr(window, "_mid_cfg", None) == cfg:
        return
    window._mid_cfg = cfg
    src = MID_JS.strip() + "(" + json.dumps(cfg) + ");"
    scripts = window.page.scripts()
    if hasattr(window, "midScript"):
        scripts.remove(window.midScript)
    script = QWebEngineScript()
    script.setName("Atlas Midnight")
    script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentReady)
    world = QWebEngineScript.ScriptWorldId.ApplicationWorld.value
    script.setWorldId(world)
    script.setSourceCode(src)
    window.midScript = script
    scripts.insert(script)
    if live:
        window.page.runJavaScript(src, world)


def apply_nebula(window):
    from PyQt6.QtGui import QShortcut, QKeySequence

    _mid_apply(window)
    window.stack.widget(1).light = low_power(window)
    midnight(window)
    window.sleepKey = QShortcut(QKeySequence("Ctrl+Shift+Space"), window)
    window.sleepKey.activated.connect(window.toggle_privacy)


def style_settings(dialog):
    from PyQt6.QtWidgets import QTabWidget, QVBoxLayout

    _mid_settings(dialog)
    window = dialog.parentWidget()
    layout = dialog.layout()
    tabs = QTabWidget()
    tabs.setStyleSheet(
        "QTabWidget::pane{border:0} QTabBar::tab{background:#251a38;color:#ded1ff;padding:10px 19px;border-radius:7px} QTabBar::tab:selected{background:#7142b3;color:white}"
    )
    general = QWidget()
    basic = QVBoxLayout(general)
    basic.setSpacing(14)
    while layout.count() > 5:
        item = layout.takeAt(2)
        if item.widget() is not None:
            basic.addWidget(item.widget())
        else:
            basic.addItem(item)
    lite = QCheckBox("Low Resource Mode")
    lite.setToolTip(
        "Pause the nebula wallpaper, glass effects, scroll blur and moon animation."
    )
    lite.setChecked(low_power(window))
    basic.insertWidget(0, lite)
    tabs.addTab(general, "General")
    extra = QWidget()
    options = QVBoxLayout(extra)
    checks = {}
    for key, label in _OPTIONS:
        box = QCheckBox(label)
        box.setChecked(window.prefs.value("mid/" + key, False, type=bool))
        options.addWidget(box)
        checks[key] = box
    options.addWidget(QLabel("Ctrl + Shift + Space   •   Toggle Sleep Mode"))
    tabs.addTab(extra, "Motion and Privacy Settings")
    layout.insertWidget(2, tabs, 1)
    dialog.setFixedSize(590, 540)
    for w in [tabs.tabBar(), *extra.findChildren(QWidget)]:
        f = QFont(window.stack.widget(1).family)
        f.setWeight(QFont.Weight.Black)
        w.setFont(f)
    glass_box = next(
        (b for b in general.findChildren(QCheckBox) if "Nebula wallpaper" in b.text()),
        None,
    )

    def preview(light):
        checks["motion"].setEnabled(not light)
        if glass_box is not None:
            glass_box.setEnabled(not light)

    lite.toggled.connect(preview)
    preview(lite.isChecked())

    def save_mid():
        light = lite.isChecked()
        if low_power(window) != light:
            window.prefs.setValue("lite", light)
            sleep = window.stack.widget(1)
            sleep.light = light
            if light:
                sleep.timer.stop()
            elif sleep.isVisible():
                sleep.clock.start()
                sleep.timer.start(80)
            sleep.update()
            glass_mode(window, window.prefs.value("glass", True, type=bool), True)
        for key, box in checks.items():
            window.prefs.setValue("mid/" + key, box.isChecked())
        midnight(window, True)

    dialog.accepted.connect(save_mid)


from PyQt6.QtCore import QVariantAnimation, QEasingCurve, QPropertyAnimation
from PyQt6.QtWidgets import (
    QTabWidget,
    QSlider,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QVBoxLayout,
)
from PyQt6.QtGui import QPen


class NightSky(QWidget):
    def __init__(self, dialog):
        super().__init__(dialog)
        self.setGeometry(dialog.rect())
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.lower()
        self.pix = None if hasattr(self, "launch") else self.stars()
        self.time = QElapsedTimer()
        self.time.start()
        self.pulse = QTimer(self)
        self.pulse.timeout.connect(lambda: self.update(self.width() - 152, 0, 152, 108))

    def stars(self):
        w, h = self.width(), self.height()
        pix = sharp_pixmap(self)
        pix.fill(QColor("#0b0914"))
        p = QPainter(pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        for x, y, r, c in [
            (0.06, 0.94, 0.68, "#342050"),
            (0.93, 0.03, 0.52, "#28204a"),
            (0.65, 0.64, 0.38, "#19112b"),
        ]:
            glow = QRadialGradient(QPointF(x * w, y * h), r * w)
            glow.setColorAt(0, QColor(c))
            glow.setColorAt(1, QColor(16, 9, 34, 0))
            p.fillRect(pix.rect(), QBrush(glow))
        rng = random.Random(307)
        p.setPen(Qt.PenStyle.NoPen)
        for _ in range(w * h // 6400):
            x, y = rng.random() * w, rng.random() * h
            if 0.18 * w < x < 0.82 * w and 0.37 * h < y < 0.63 * h:
                continue
            p.setBrush(QColor(218, 202, 255, rng.randint(35, 155)))
            size = rng.uniform(0.4, 1.15)
            p.drawEllipse(QPointF(x, y), size, size)

        p.end()
        return pix

    def paintEvent(self, e):
        p = QPainter(self)
        p.drawPixmap(0, 0, self.pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = self.time.elapsed() / 1000 if self.pulse.isActive() else 0
        p.translate(self.width() - 76, 56 + 3 * math.sin(t * 1.4))
        disc, cut = QPainterPath(), QPainterPath()
        disc.addEllipse(QPointF(), 20, 20)
        cut.addEllipse(QPointF(8, -7), 18, 18)
        p.fillPath(disc.subtracted(cut), QColor("#e2d4ff"))
        for i, (x, y) in enumerate([(-40, -10), (20, -18), (32, 13)]):
            s = 3.8 + 1.4 * math.sin(2 * t + i * 2)
            star = QPainterPath()
            for j in range(8):
                r = s if j % 2 == 0 else s * 0.3
                px = x + math.cos(j * math.pi / 4) * r
                py = y + math.sin(j * math.pi / 4) * r
                (star.lineTo if j else star.moveTo)(px, py)
            p.fillPath(star, QColor("#bf9aff"))
        p.end()


class OrbitSwitch(QCheckBox):
    def __init__(self, base, light):
        super().__init__(base.text())
        self.light = light
        self.setChecked(base.isChecked())
        self.setEnabled(base.isEnabled())
        self.setToolTip(base.toolTip())
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(44)
        self.value = float(self.isChecked())
        self.anim = QVariantAnimation(self)
        self.anim.setDuration(190)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anim.valueChanged.connect(self.slide)
        self.toggled.connect(base.setChecked)
        self.toggled.connect(self.animate)

    def slide(self, x):
        self.value = x
        self.update()

    def animate(self, on):
        self.anim.stop()
        if self.light.isChecked():
            self.slide(float(on))
            return
        self.anim.setStartValue(self.value)
        self.anim.setEndValue(float(on))
        self.anim.start()

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.isEnabled():
            p.setOpacity(0.44)
        w = self.width()
        p.setPen(QPen(QColor("#c9acff" if self.hasFocus() else "#45355f"), 1))
        p.setBrush(QColor("#362653" if self.underMouse() else "#211931"))
        p.drawRoundedRect(QRectF(1, 1, w - 2, 42), 13, 13)
        p.setPen(QColor("#f4efff"))
        f = self.font()
        f.setPixelSize(14)
        f.setWeight(QFont.Weight.Black)
        p.setFont(f)
        p.drawText(
            QRectF(15, 0, w - 85, 44),
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
            self.text(),
        )
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#a076fa" if self.isChecked() else "#514660"))
        p.drawRoundedRect(QRectF(w - 58, 10, 43, 24), 12, 12)
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(QPointF(w - 46 + 19 * self.value, 22), 9, 9)
        p.end()


_previous_style = style_settings


def style_settings(dialog):
    _previous_style(dialog)
    family = dialog.parentWidget().stack.widget(1).family
    dialog.setFixedSize(612, 574)
    dialog.sky = NightSky(dialog)
    dialog.sky.show()
    dialog.sky.lower()
    tabs = dialog.findChild(QTabWidget)
    general, privacy = tabs.widget(0), tabs.widget(1)
    originals = dialog.findChildren(QCheckBox)
    light = next(c for c in originals if c.text() == "Low Resource Mode")
    heading = dialog.layout().itemAt(0).widget()
    heading.setStyleSheet(
        "font-size:35px;font-weight:900;color:#eee4ff;background:transparent"
    )
    dialog.layout().itemAt(1).widget().hide()
    dialog.layout().setSpacing(12)
    dialog.layout().setContentsMargins(28, 25, 28, 22)
    font = QFont(family)
    font.setWeight(QFont.Weight.Black)
    tabs.setStyleSheet("""
    QTabWidget::pane {border:none;background:transparent}
    QTabBar::tab {padding:10px 16px;color:#c9bbdf;background:#211833;border-radius:12px;font-weight:900;font-size:14px;margin-right:6px}
    QTabBar::tab:selected {background:#7145b9;color:white}
    QTabBar::tab:hover:!selected {background:#3b2859}
    """)
    tabs.tabBar().setFont(font)
    save = dialog.findChild(QPushButton)
    save.setStyleSheet("""
    QPushButton {color:#180d29;font-size:16px;font-weight:900;border:none;border-radius:14px;padding:13px;
    background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #ad8aff,stop:1 #dec3ff)}
    QPushButton:hover {background:#e2d1ff}
    QPushButton:pressed {background:#a281ee}
    """)
    save.setFont(font)
    save.setCursor(Qt.CursorShape.PointingHandCursor)
    switches = []
    for page in (general, privacy):
        layout = page.layout()
        layout.setContentsMargins(0, 14, 0, 0)
        layout.setSpacing(7)
        items = []
        while layout.count():
            item = layout.takeAt(0)
            if item.widget() is not None:
                items.append(item.widget())
        items.sort(
            key=lambda x: (
                0
                if isinstance(x, QLabel) and x.text().startswith("Zoom")
                else 1
                if isinstance(x, QSlider)
                else 2
            )
        )
        for widget in items:
            if isinstance(widget, QCheckBox):
                widget.hide()
                switch = OrbitSwitch(widget, light)
                switch.setFont(font)
                layout.addWidget(switch)
                switches.append((widget, switch))
            else:
                widget.setFont(font)
                if isinstance(widget, QSlider):
                    widget.setFixedHeight(27)
                else:
                    widget.setStyleSheet("color:#d9c5ff;font-weight:900;font-size:14px")
                layout.addWidget(widget)
        layout.addStretch()
    effect = QGraphicsOpacityEffect(tabs)
    tabs.setGraphicsEffect(effect)
    effect.setOpacity(1)
    fade = QPropertyAnimation(effect, b"opacity", dialog)
    fade.setDuration(210)
    fade.setStartValue(0.45)
    fade.setEndValue(1.0)
    dialog.fade = fade

    def change(*args):
        fade.stop()
        if not light.isChecked():
            fade.start()
        else:
            effect.setOpacity(1)

    def sync(*args):
        for base, button in switches:
            button.setEnabled(base.isEnabled())
        if light.isChecked():
            fade.stop()
            effect.setOpacity(1)
            dialog.sky.pulse.stop()
        else:
            dialog.sky.pulse.start(80)
        dialog.sky.update()

    light.toggled.connect(sync)
    tabs.currentChanged.connect(change)
    sync()
    change()


from PyQt6.QtCore import QObject, QEvent
from PyQt6.QtWidgets import QApplication, QComboBox


class DuskSky(NightSky):
    def __init__(self, host, window, launch):
        self.launch = launch
        self.window_ref = window
        super().__init__(host)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, not launch)
        self.progress = 0
        self.refresh()

    def refresh(self):
        w = self.window_ref
        self.dim = read_int(w.prefs, "dusk/dim", 18, 0, 75)
        self.moon = w.prefs.value("dusk/moon", True, type=bool)
        self.pulse.stop()
        if (
            w.isActiveWindow()
            and self.moon
            and not low_power(w)
            and self.isVisible()
            and not w.isMinimized()
        ):
            self.pulse.start(83)
        self.update()

    def fit(self):
        self.setGeometry(self.parentWidget().rect())
        self.pix = None
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        if (
            self.pix is None
            or self.pix.size() != self.size() * self.devicePixelRatioF()
            or self.pix.devicePixelRatio() != self.devicePixelRatioF()
        ):
            self.pix = self.stars()
        p.drawPixmap(0, 0, self.pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.launch:
            p.fillRect(self.rect(), QColor(5, 3, 14, int(self.dim * 2.55)))
        if self.moon:
            p.save()
            if not self.launch:
                p.translate(0, 96)
            t = self.time.elapsed() / 1000 if self.pulse.isActive() else 0
            p.translate(self.width() - 76, 56 + 3 * math.sin(t * 1.4))
            disc, cut = QPainterPath(), QPainterPath()
            disc.addEllipse(QPointF(), 20, 20)
            cut.addEllipse(QPointF(8, -7), 18, 18)
            p.fillPath(disc.subtracted(cut), QColor("#e2d4ff"))
            for i, (x, y) in enumerate([(-40, -10), (20, -18), (32, 13)]):
                s = 3.8 + 1.4 * math.sin(2 * t + i * 2)
                star = QPainterPath()
                for j in range(8):
                    r = s if j % 2 == 0 else s * 0.3
                    px = x + math.cos(j * math.pi / 4) * r
                    py = y + math.sin(j * math.pi / 4) * r
                    (star.lineTo if j else star.moveTo)(px, py)
                p.fillPath(star, QColor("#bf9aff"))

            p.restore()
        if self.launch:
            p.setPen(Qt.PenStyle.NoPen)
            f = QFont(self.window_ref.stack.widget(1).family)
            f.setWeight(QFont.Weight.Black)
            f.setPixelSize(min(90, int(self.width() * 0.145)))
            path = QPainterPath()
            path.addText(0, 0, f, "Atlas")
            center = path.boundingRect().center()
            path.translate(
                self.width() / 2 - center.x(), self.height() / 2 - 30 - center.y()
            )
            gradient = QLinearGradient(
                path.boundingRect().topLeft(), path.boundingRect().bottomLeft()
            )
            gradient.setColorAt(0, QColor("#ffffff"))
            gradient.setColorAt(1, QColor("#c4a7ff"))
            p.fillPath(path, QBrush(gradient))
            x = self.width() / 2 - 140
            y = self.height() / 2 + 48
            p.setBrush(QColor("#372949"))
            p.drawRoundedRect(QRectF(x, y, 280, 7), 3.5, 3.5)
            p.setBrush(QColor("#b68aff"))
            p.drawRoundedRect(QRectF(x, y, max(7, 2.8 * self.progress), 7), 3.5, 3.5)
            f.setPixelSize(13)
            p.setFont(f)
            p.setPen(QColor("#cbbde5"))
            p.drawText(
                QRectF(0, y + 16, self.width(), 30),
                Qt.AlignmentFlag.AlignCenter,
                "Connecting   ·   Click to skip",
            )
        p.end()

    def mousePressEvent(self, event):
        if self.launch:
            self.window_ref.dusk.finish()


class Dusk(QObject):
    def __init__(self, w):
        super().__init__(w)
        self.w = w
        self.done = False
        self.splash = DuskSky(w.stack, w, True)
        self.splash.raise_()
        self.activity = QElapsedTimer()
        self.activity.start()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check_idle)
        self.poll = QTimer(self)
        self.poll.timeout.connect(self.probe)
        self.pending = False
        self.limit = QTimer(self)
        self.limit.setSingleShot(True)
        self.limit.timeout.connect(self.finish)
        self.limit.start(20000)
        self.poll.start(400)
        self.generation = 0
        w.browser.loadStarted.connect(self.begin_load)
        w.browser.loadProgress.connect(self.progress)
        w.browser.loadFinished.connect(self.loaded)
        w.stack.currentChanged.connect(self.switched)
        QApplication.instance().applicationStateChanged.connect(self.away)
        self.watching = None
        self.sync()

    def switched(self, index):
        self.activity.restart()
        self.sync()

    def away(self, state):
        if state != Qt.ApplicationState.ApplicationActive and self.w.prefs.value(
            "mid/sleepAway", False, type=bool
        ):
            self.w.stack.setCurrentIndex(1)

    def begin_load(self):
        self.generation += 1
        self.done = False
        self.pending = False
        self.poll.stop()
        self.limit.start(20000)
        self.splash.progress = 0
        self.splash.time.restart()
        self.sync()
        self.splash.update()

    def progress(self, n):
        if not self.done:
            self.splash.progress = int(n * 0.9)
            self.splash.update()

    def loaded(self, ok):
        if self.done:
            return
        if not ok:
            self.finish()
            return
        self.poll.start(400)
        self.probe()

    def probe(self):
        if self.pending or self.done:
            return
        self.pending = True
        generation = self.generation

        def result(ok):
            if generation != self.generation or self.done:
                return
            self.pending = False
            if ok and not self.done:
                self.finish()

        self.w.page.runJavaScript(
            "!!document.querySelector('#pane-side,#main,[data-ref] canvas,canvas[aria-label],input[type=tel]')",
            result,
        )

    def finish(self):
        self.done = True
        self.limit.stop()
        self.poll.stop()
        self.splash.hide()
        self.splash.pulse.stop()
        self.sync()

    def sync(self, *args):
        w = self.w
        active = w.stack.currentIndex() == 0
        light = low_power(w)
        self.splash.setVisible(active and not self.done)
        if not self.done:
            self.splash.raise_()
        if not self.splash.isVisible():
            self.splash.pix = None
        if not self.done:
            self.splash.refresh()
        self.minutes = read_int(w.prefs, "dusk/idle", 0, 0, 30)
        self.timer.stop()
        monitor = bool(self.minutes and active)
        if monitor != self.watching:
            app = QApplication.instance()
            if self.watching is True:
                app.removeEventFilter(self)
            if self.watching is False:
                w.removeEventFilter(self)
                w.stack.removeEventFilter(self)
            if monitor:
                app.installEventFilter(self)
            else:
                w.installEventFilter(self)
                w.stack.installEventFilter(self)
            self.watching = monitor
        if monitor:
            self.timer.start(5000)

    def check_idle(self):
        if self.minutes and self.activity.elapsed() >= self.minutes * 60000:
            self.w.stack.setCurrentIndex(1)

    def eventFilter(self, obj, event):
        kind = event.type()
        if obj is self.w.stack and kind == QEvent.Type.Resize:
            self.splash.fit()
        if obj is self.w and kind in (
            QEvent.Type.WindowActivate,
            QEvent.Type.WindowDeactivate,
        ):
            if not self.done:
                QTimer.singleShot(0, self.splash.refresh)
        if obj is self.w and kind in (QEvent.Type.Show, QEvent.Type.WindowStateChange):
            QTimer.singleShot(0, self.sync)
        if self.watching and kind in (
            QEvent.Type.KeyPress,
            QEvent.Type.MouseButtonPress,
            QEvent.Type.Wheel,
            QEvent.Type.MouseMove,
            QEvent.Type.TouchBegin,
        ):
            if getattr(self, "minutes", 0):
                self.activity.restart()
        return False


_dusk_apply = apply_nebula
_dusk_style = style_settings


def apply_nebula(window):
    _dusk_apply(window)
    window.dusk = Dusk(window)


def style_settings(dialog):
    _dusk_style(dialog)
    dialog.finished.connect(lambda *_: dialog.sky.pulse.stop())
    dialog.finished.connect(dialog.deleteLater)
    w = dialog.parentWidget()
    tabs = dialog.findChild(QTabWidget)
    page = QWidget()
    layout = QVBoxLayout(page)
    lite = next(
        c for c in dialog.findChildren(OrbitSwitch) if c.text() == "Low Resource Mode"
    )
    base = QCheckBox("Crescent moon on launch and in chats", page)
    base.hide()
    base.setChecked(w.prefs.value("dusk/moon", True, type=bool))
    moon = OrbitSwitch(base, lite)
    layout.addWidget(moon)
    dim = QSlider(Qt.Orientation.Horizontal)
    dim.setRange(0, 75)
    dim.setValue(read_int(w.prefs, "dusk/dim", 18, 0, 75))
    label = QLabel()

    def describe(value):
        label.setText(f"Chat wallpaper dimming   {value}%")

    describe(dim.value())
    dim.valueChanged.connect(describe)
    layout.addWidget(label)
    layout.addWidget(dim)
    layout.addWidget(QLabel("Sleep after inactivity in Atlas"))
    idle = QComboBox()
    for n in (0, 1, 3, 5, 10, 15, 30):
        idle.addItem(
            "Off" if not n else str(n) + (" minute" if n == 1 else " minutes"), n
        )
    idle.setCurrentIndex(max(0, idle.findData(read_int(w.prefs, "dusk/idle", 0, 0, 30))))
    idle.setStyleSheet(
        "QComboBox{padding:9px;background:#35274f;color:white;border-radius:9px} QAbstractItemView{background:#25193e;color:white;selection-background-color:#744bbd}"
    )
    layout.addWidget(idle)
    layout.addWidget(QLabel("Sleep Mode hides chats without locking your account."))
    for item in page.findChildren(QWidget):
        item.setFont(tabs.tabBar().font())
    tabs.addTab(page, "Night sky")
    tabs.tabBar().setStyleSheet("QTabBar::tab{padding:10px 10px;font-size:13px}")

    def save():
        w.prefs.setValue("dusk/moon", moon.isChecked())
        w.prefs.setValue("dusk/dim", dim.value())
        w.prefs.setValue("dusk/idle", idle.currentData())
        if not low_power(w) and w.prefs.value("glass", True, type=bool):
            glass_mode(w, True, True)
        w.dusk.activity.restart()
        w.dusk.sync()

    dialog.accepted.connect(save)
