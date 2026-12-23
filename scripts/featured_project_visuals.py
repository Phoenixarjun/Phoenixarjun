"""Project-specific, self-contained SVG diagrams for the Titanium Hacker cards.

The artwork is a compact, illustrative projection of the documented architecture,
not a claim about live telemetry or production-scale performance. No external
resources, runtime JavaScript, webfonts, or raster dependencies are required.
"""
from __future__ import annotations
from html import escape
from typing import Callable

W, H = 348, 168
MONO = "'JetBrains Mono', 'DejaVu Sans Mono', Consolas, monospace"
SANS = "'Inter', 'Segoe UI', Arial, sans-serif"


def esc(s: object) -> str:
    return escape(str(s), quote=True)


class Panel:
    def __init__(self, theme: dict, light: bool, prefix: str):
        self.light, self.prefix = light, prefix
        self.a = "#3B6600" if light else theme["accent"]
        self.text = "#11171A" if light else theme["text"]
        self.muted = "#586A73" if light else theme["muted"]
        self.sec = "#42535C" if light else theme["secondary"]
        self.stroke = "#A5B7BE" if light else theme["stroke"]
        self.surface = "#F5F8F9" if light else "#151E22"
        self.inset = "#E5EDF0" if light else "#202C31"
        self.accent_fill = "#DDEBCB" if light else "#24351B"
        self.warm = "#96521C" if light else "#E0AA68"
        self.bg = "#EBF1F4" if light else "#0C1215"
        self.parts: list[str] = []
        self.add(
            f'<defs><marker id="{prefix}-arr" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto"><path d="M0 0 L5 2.5 L0 5 Z" fill="{self.a}"/></marker>'
            f'<marker id="{prefix}-mut" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto"><path d="M0 0 L5 2.5 L0 5 Z" fill="{self.sec}"/></marker>'
            f'<marker id="{prefix}-warm" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto"><path d="M0 0 L5 2.5 L0 5 Z" fill="{self.warm}"/></marker>'
            f'<pattern id="{prefix}-dot" width="10" height="10" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".65" fill="{self.stroke}" opacity=".28"/></pattern></defs>'
        )
        # Inset texture leaves the chamfered shared frame intact.
        self.add(f'<rect x="10" y="9" width="328" height="150" rx="6" fill="url(#{prefix}-dot)" opacity=".55"/>')

    def add(self, s: str): self.parts.append(s)

    def rect(self, x,y,w,h, *, fill=None, stroke=None,r=4,sw=1,opacity=1):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill or self.surface}" stroke="{stroke or self.stroke}" stroke-width="{sw}" opacity="{opacity}"/>')

    def circle(self,x,y,r,fill,stroke="none",sw=1):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def path(self,d, *, color=None,width=1.25,dash=None,arrow=None,opacity=1):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        if arrow: extra += f' marker-end="url(#{self.prefix}-{arrow})"'
        self.add(f'<path d="{d}" fill="none" stroke="{color or self.sec}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity}"{extra}/>')

    def label(self,x,y,s, *, color=None,size=10.5,weight=550,anchor="start",mono=True,spacing=None):
        extra = f' letter-spacing="{spacing}"' if spacing is not None else ""
        self.add(f'<text x="{x}" y="{y}" fill="{color or self.text}" font-family="{MONO if mono else SANS}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{extra}>{esc(s)}</text>')

    def head(self, title, tag):
        self.label(14,21,title,size=11,weight=700,spacing=".35")
        self.circle(334,17,2.3,self.a)
        self.label(326,20,tag,size=9.2,color=self.muted,anchor="end")
        self.path("M14 29 H334",color=self.stroke,width=.9,opacity=.8)

    def node(self,x,y,w,h,top,sub=None,*,active=False):
        self.rect(x,y,w,h,fill=self.accent_fill if active else self.surface,stroke=self.a if active else self.stroke,sw=1.25 if active else 1)
        if sub:
            self.label(x+w/2,y+h/2-1,top,size=11.1,weight=700,color=self.a if active else self.text,anchor="middle")
            self.label(x+w/2,y+h/2+11,sub,size=9.0,weight=450,color=self.muted,anchor="middle")
        else:
            self.label(x+w/2,y+h/2+3.9,top,size=11.2,weight=650,color=self.a if active else self.text,anchor="middle")

    def finish(self,title,description,embedded):
        loc=' x="776" y="24"' if embedded else ""
        bg="" if embedded else f'<rect x=".5" y=".5" width="347" height="167" rx="8" fill="{self.bg}" stroke="{self.stroke}"/>'
        return f'<svg xmlns="http://www.w3.org/2000/svg"{loc} width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><desc>{esc(description)}</desc>{bg}{"".join(self.parts)}</svg>'


def portfolio_svg(theme: dict, is_light: bool=False, embedded: bool=False) -> str:
    d=Panel(theme,is_light,"pf")
    d.head("PORTFOLIO / DELIVERY","WEB + API")
    # Browser wireframe, grounded in the separation of public pages and API work.
    d.rect(14,42,130,110,fill=d.surface,stroke=d.stroke,r=5)
    d.path("M14 62 H144",color=d.stroke,width=1)
    for x in (23,30,37): d.circle(x,52,1.75,d.a if x==23 else d.sec)
    d.rect(45,47,91,10,fill=d.inset,stroke=d.inset,r=2)
    d.label(90.5,54.4,"nareshba.dev",size=8.5,anchor="middle",color=d.muted)
    # Wireframe mini dashboard: visual hero, project rows and editorial cards.
    d.rect(22,70,114,35,fill=d.inset,stroke=d.stroke,r=3,sw=.8)
    d.rect(29,77,27,21,fill=d.surface,stroke=d.stroke,r=2,sw=.7)
    # Stylized dot portrait, deliberately abstract.
    for y,xs in [(80,(39,42,45)),(84,(36,39,42,45,48)),(88,(39,42,45)),(92,(36,39,42,45,48))]:
        for x in xs: d.circle(x,y,1.15,d.a if x==42 else d.sec)
    d.path("M64 79 H125 M64 85 H110 M64 91 H119",color=d.muted,width=1.35,opacity=.8)
    d.path("M64 97 H83",color=d.a,width=2)
    for y in (111,124,137):
        d.rect(22,y,114,9,fill=d.surface,stroke=d.stroke,r=1.8,sw=.65)
        d.circle(27,y+4.5,1.65,d.a)
        d.path(f"M33 {y+4.5} H80 M91 {y+4.5} H128",color=d.sec,width=1.1,opacity=.8)
    # Browser -> frontend, then API -> managed data/inference.
    d.path("M144 89 H166 V56 H180",color=d.a,arrow="arr",width=1.5)
    d.node(183,39,151,33,"NEXT.JS / VERCEL","SSR / ISR",active=True)
    d.path("M258.5 72 V81",color=d.a,arrow="arr",width=1.35)
    d.node(183,84,151,31,"FASTIFY / RENDER","HTTP API")
    d.path("M258.5 115 V124",color=d.sec,arrow="mut")
    d.node(183,127,151,27,"DATA + AI")
    return d.finish("Portfolio delivery architecture","Browser routes to a Next.js frontend on Vercel, which connects to the Fastify API on Render and managed data and AI services.",embedded)


def vigilant_svg(theme: dict, is_light: bool=False, embedded: bool=False) -> str:
    d=Panel(theme,is_light,"vg")
    d.head("TENANT MODEL ROUTING","ML / MLOPS")
    # Transaction features feed a router; specialized ONNX models are selected by tenant.
    d.rect(14,53,65,63,fill=d.surface,r=4)
    d.label(46.5,65,"FEATURES",size=9.8,weight=700,anchor="middle")
    # Feature vector glyph: tiny bars make the source different from a generic node.
    for i,h in enumerate([10,19,13,24,16,8,20]):
        d.rect(22+i*6.9,96-h,3.3,h,fill=d.a if i in (1,3,6) else d.sec,stroke="none",r=.8)
    d.path("M21 98 H72",color=d.stroke,width=.7)
    d.label(46.5,109,"TX DATA",size=8.5,color=d.muted,anchor="middle")
    d.path("M79 84 H94",color=d.a,arrow="arr",width=1.5)
    d.node(97,66,67,37,"ROUTER","TENANT",active=True)
    # Branch arrows stop before model boxes.
    d.path("M164 84.5 H173 V56 H184",color=d.sec,arrow="mut")
    d.path("M164 84.5 H173 V108 H184",color=d.sec,arrow="mut")
    d.node(187,39,77,36,"CC","ONNX",active=True)
    d.node(187,90,77,36,"IEEE-CIS","ONNX",active=True)
    d.path("M264 57 H274 V84.5 H281",color=d.a,arrow="arr")
    d.path("M264 108 H274 V84.5",color=d.a)
    d.rect(284,65,50,40,fill=d.accent_fill,stroke=d.a,sw=1.2)
    d.label(309,79,"RISK",size=10.7,weight=700,anchor="middle",color=d.a)
    d.path("M294 93 l5 -5 5 3 5 -8 5 5 6 -4 5 1",color=d.a,width=1.25)
    # The cold-path investigator feedback and model drift cycle is a return loop.
    d.path("M309 105 V145 H130.5 V106",color=d.warm,width=1.2,dash="4 3",arrow="warm")
    d.rect(153,132,143,18,fill=d.bg,stroke="none",r=3)
    d.label(224.5,144,"FEEDBACK / DRIFT",size=10.1,color=d.warm,anchor="middle",weight=650)
    return d.finish("VIGILANT risk model routing","Transaction features go to a tenant-based model router selecting a credit-card or IEEE-CIS ONNX specialist. Risk decisions feed the feedback and drift-monitoring cycle.",embedded)


def orchestrix_svg(theme: dict, is_light: bool=False, embedded: bool=False) -> str:
    d=Panel(theme,is_light,"ox")
    d.head("ORDER / ORCHESTRATED SAGA","EVENT BUS")
    # Top transport chain; bottom shows the sequential distributed transaction.
    d.node(14,40,69,31,"ORDER")
    d.path("M83 55.5 H96",color=d.sec,arrow="mut")
    d.node(99,40,105,31,"REDPANDA","KAFKA")
    d.path("M204 55.5 H219",color=d.a,arrow="arr")
    d.node(222,40,112,31,"SAGA","ORCHESTRATOR",active=True)
    d.path("M278 71 V82 H60 V91",color=d.a,arrow="arr",width=1.35)
    d.node(14,94,92,31,"INVENTORY","RESERVE")
    d.path("M106 109.5 H122",color=d.a,arrow="arr",width=1.35)
    d.node(125,94,92,31,"PAYMENT","PROCESS")
    d.path("M217 109.5 H233",color=d.a,arrow="arr",width=1.35)
    d.node(236,94,98,31,"COMPLETED",active=True)
    # Failure compensation from payment to inventory release.
    d.path("M171 125 V139 H60 V128",color=d.warm,width=1.35,dash="4 3",arrow="warm")
    d.label(171,154,"COMPENSATE ON FAILURE",size=10.4,color=d.warm,anchor="middle",weight=650)
    return d.finish("Orchestrix distributed order saga","Order events travel through Redpanda to the centralized saga orchestrator, which coordinates inventory reservation and payment, completing on success and compensating on failure.",embedded)


VISUALS: dict[str, Callable] = {
    "portfolio": portfolio_svg,
    "vigilant": vigilant_svg,
    "orchestrix": orchestrix_svg,
}
VISUAL_FILENAMES = {
    "portfolio": "portfolio-delivery",
    "vigilant": "vigilant-model-routing",
    "orchestrix": "orchestrix-order-saga",
}


def project_visual(slug: str, theme: dict, *, is_light: bool=False, embedded: bool=False) -> str:
    return VISUALS[slug](theme, is_light=is_light, embedded=embedded)
