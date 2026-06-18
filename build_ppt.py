# -*- coding: utf-8 -*-
"""G-Barter · Exchange Ecosystem (쩐득롱 / Member 3) 발표 PPT 생성기
A7M 팀 보고서 스타일 + 이미지/장식 강화 버전
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

# ---------- palette ----------
NAVY = RGBColor(0x0B, 0x1A, 0x33)     # base bg
NAVY2 = RGBColor(0x0F, 0x27, 0x47)
PANEL = RGBColor(0x13, 0x24, 0x42)
PANEL2 = RGBColor(0x18, 0x2D, 0x52)
BLUE = RGBColor(0x25, 0x63, 0xEB)
ACCENT = RGBColor(0x38, 0xBD, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0xAE, 0xC2, 0xE0)
SOFT = RGBColor(0xCF, 0xE0, 0xFF)
GOOD = RGBColor(0x34, 0xD3, 0x99)
WARN = RGBColor(0xF5, 0xB7, 0x42)
PURPLE = RGBColor(0xA7, 0x8B, 0xFA)
LINE = RGBColor(0x2A, 0x3E, 0x60)
CODEBG = RGBColor(0x09, 0x12, 0x24)

FONT = "Malgun Gothic"
MONO = "Consolas"

TOTAL = 12

ASSETS = r"C:\Users\TRAN DUC LONG\.cursor\projects\d-Gachon-Finder\assets"
HERO = os.path.join(ASSETS, "ppt_hero_exchange.png")
STUDENTS = os.path.join(ASSETS, "ppt_cycle_students.png")
DECOR = os.path.join(ASSETS, "ppt_graph_decor.png")

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


# ---------- low level helpers ----------
def _no_shadow(shp):
    shp.shadow.inherit = False


def slide(bg=NAVY):
    s = prs.slides.add_slide(BLANK)
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, SH)
    r.fill.solid(); r.fill.fore_color.rgb = bg
    r.line.fill.background(); _no_shadow(r)
    s.shapes._spTree.remove(r._element)
    s.shapes._spTree.insert(2, r._element)
    return s


def box(s, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    shp = s.shapes.add_shape(shape, x, y, w, h)
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line; shp.line.width = Pt(lw)
    _no_shadow(shp)
    return shp


def grad(s, x, y, w, h, c1, c2, angle=45, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    shp = s.shapes.add_shape(shape, x, y, w, h)
    shp.line.fill.background(); _no_shadow(shp)
    sp = shp.fill._xPr
    for tag in ("a:noFill", "a:solidFill", "a:gradFill", "a:blipFill", "a:pattFill", "a:grpFill"):
        e = sp.find(qn(tag))
        if e is not None:
            sp.remove(e)
    g = sp.makeelement(qn("a:gradFill"), {})
    lst = g.makeelement(qn("a:gsLst"), {})
    for pos, col in ((0, c1), (100000, c2)):
        gs = g.makeelement(qn("a:gs"), {"pos": str(pos)})
        clr = g.makeelement(qn("a:srgbClr"), {"val": "%02X%02X%02X" % (col[0], col[1], col[2])})
        gs.append(clr); lst.append(gs)
    g.append(lst)
    lin = g.makeelement(qn("a:lin"), {"ang": str(angle * 60000), "scaled": "1"})
    g.append(lin)
    sp.insert(0, g)
    return shp


def txt(s, x, y, w, h, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
        sa=6, ls=1.0):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = Pt(3); tf.margin_right = Pt(3)
    tf.margin_top = Pt(1); tf.margin_bottom = Pt(1)
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(sa); p.line_spacing = ls
        for (t, sz, col, bold, fnt) in para:
            r = p.add_run(); r.text = t
            r.font.size = Pt(sz); r.font.color.rgb = col
            r.font.bold = bold; r.font.name = fnt
    return tb


def R(t, sz=15, col=MUTED, bold=False, fnt=FONT):
    return (t, sz, col, bold, fnt)


def pic(s, path, x, y, w=None, h=None):
    return s.shapes.add_picture(path, x, y, width=w, height=h)


# ---------- composite helpers ----------
def page_deco(s, n):
    # top accent bar
    grad(s, 0, 0, SW, Inches(0.12), (0x38, 0xBD, 0xF8), (0x25, 0x63, 0xEB),
         angle=0, shape=MSO_SHAPE.RECTANGLE)
    # footer
    txt(s, Inches(0.7), Inches(7.04), Inches(6), Inches(0.36),
        [[R("Gachon Campus Finder Pro", 9.5, MUTED, True),
          R("   ·   Exchange Ecosystem · 쩐득롱", 9.5, MUTED)]])
    txt(s, Inches(9.3), Inches(7.04), Inches(3.3), Inches(0.36),
        [[R(f"{n} of {TOTAL}", 9.5, ACCENT, True)]], align=PP_ALIGN.RIGHT)


def section_head(s, kicker, title):
    txt(s, Inches(0.7), Inches(0.5), Inches(12), Inches(0.4),
        [[R(kicker, 12.5, ACCENT, True)]])
    txt(s, Inches(0.7), Inches(0.86), Inches(12), Inches(0.75),
        [[R(title, 30, WHITE, True)]])
    box(s, Inches(0.72), Inches(1.62), Inches(0.85), Inches(0.06), fill=ACCENT,
        shape=MSO_SHAPE.RECTANGLE)


def card(s, x, y, w, h, fill=PANEL, line=LINE, lw=1.0, accent=None):
    c = box(s, x, y, w, h, fill=fill, line=line, lw=lw)
    if accent:
        box(s, x, y, Inches(0.07), h, fill=accent, shape=MSO_SHAPE.RECTANGLE)
    return c


def chip(s, x, y, t, col=ACCENT):
    w = Inches(0.135 * len(t) + 0.55)
    box(s, x, y, w, Inches(0.36), fill=PANEL2, line=col, lw=0.75)
    txt(s, x, y, w, Inches(0.36), [[R(t, 11, col, True)]],
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    return w


# =================================================================
# SLIDE 1 — TITLE
# =================================================================
s = slide(NAVY2)
grad(s, 0, 0, Inches(7.6), SH, (0x0F, 0x27, 0x47), (0x0B, 0x1A, 0x33),
     angle=90, shape=MSO_SHAPE.RECTANGLE)
pic(s, HERO, Inches(7.35), Inches(1.85), w=Inches(5.5))
txt(s, Inches(0.85), Inches(0.95), Inches(7), Inches(0.5),
    [[R("TEAM A7M  ·  EXCHANGE ECOSYSTEM", 14, ACCENT, True)]])
txt(s, Inches(0.8), Inches(1.7), Inches(7), Inches(2.2),
    [[R("G-Barter", 64, WHITE, True)],
     [R("자동 교재 교환 시스템", 34, SOFT, True)]], ls=1.0)
txt(s, Inches(0.85), Inches(4.25), Inches(6.6), Inches(1.0),
    [[R("그래프 기반 다자간 교재 교환 매칭 엔진 — 보유·필요 교재를 등록하면 "
        "DFS로 폐쇄형 교환 사이클을 찾고 KMP로 거래소를 검색합니다.",
        15, MUTED, False)]], ls=1.25)
# tag chips
cx = Inches(0.85)
for t in ["DFS 사이클", "KMP 검색", "유향 그래프", "MySQL"]:
    cx += chip(s, cx, Inches(5.45), t) + Inches(0.18)
txt(s, Inches(0.85), Inches(6.25), Inches(7), Inches(0.5),
    [[R("발표자: ", 14, MUTED), R("쩐득롱 (202339835)", 14, WHITE, True),
      R("   ·   modules/book_exchange.py", 13, MUTED, False, MONO)]])
page_deco(s, 1)

# =================================================================
# SLIDE 2 — 프로토타입 개요
# =================================================================
s = slide()
section_head(s, "PROTOTYPE OVERVIEW", "프로토타입 개요")
txt(s, Inches(0.7), Inches(1.85), Inches(7.0), Inches(1.5),
    [[R("G-Barter는 가천대 IT학과 학생들의 ", 15, MUTED),
      R("중고 교재 교환", 15, WHITE, True),
      R("을 자동화하는 모듈입니다. 학생이 보유·필요 교재를 등록하면, "
        "시스템이 교재 교환 관계를 ", 15, MUTED),
      R("유향 그래프", 15, ACCENT, True),
      R("로 모델링하고 여러 명이 참여하는 ", 15, MUTED),
      R("폐쇄형 교환 사이클", 15, WHITE, True),
      R("을 자동으로 찾아 연결합니다.", 15, MUTED)]], ls=1.35)
pic(s, STUDENTS, Inches(8.05), Inches(1.95), w=Inches(4.6))
# 4 icon cards
items = [("📚", "등록", "보유·필요 교재 CRUD"), ("🔍", "검색", "KMP 문자열 매칭"),
         ("🔁", "매칭", "DFS 사이클 탐지"), ("🤝", "연결", "교환 연락망 생성")]
ix = Inches(0.7); iw = Inches(1.72)
for ic, tl, ds in items:
    card(s, ix, Inches(4.6), iw, Inches(1.95), accent=ACCENT)
    txt(s, ix, Inches(4.78), iw, Inches(0.6), [[R(ic, 26, WHITE, True)]], align=PP_ALIGN.CENTER)
    txt(s, ix, Inches(5.5), iw, Inches(0.4), [[R(tl, 16, WHITE, True)]], align=PP_ALIGN.CENTER)
    txt(s, ix + Inches(0.1), Inches(5.95), iw - Inches(0.2), Inches(0.5),
        [[R(ds, 11.5, MUTED)]], align=PP_ALIGN.CENTER, ls=1.1)
    ix += iw + Inches(0.16)
page_deco(s, 2)

# =================================================================
# SLIDE 3 — What / Who / When / Why
# =================================================================
s = slide()
section_head(s, "PROTOTYPE DESCRIPTION", "프로토타입 설명: What · Who · When · Why")
quad = [
    ("What — 무엇인가", "Python·Streamlit·MySQL 기반 교재 교환 매칭 시스템. "
     "교환 관계를 그래프로 표현하고 다자간 교환 경로를 탐색합니다.", ACCENT),
    ("Who — 대상 사용자", "가천대 IT학과 재학생. 전공 교재를 저렴하게 구하거나 "
     "안 쓰는 교재를 교환하려는 학생이 주 타깃입니다.", BLUE),
    ("When — 사용 시점", "개강 직전 교재 준비 기간, 학기 종료 후 교재 정리 시점, "
     "중고 교재가 필요할 때 활용됩니다.", GOOD),
    ("Why — 필요성", "1:1 거래만으로는 수요·공급이 맞지 않음. 사이클 매칭으로 "
     "중복 구매·자원 낭비를 줄이고 거래 성사율을 높입니다.", WARN),
]
qx0 = Inches(0.7); qy0 = Inches(2.0); qw = Inches(5.95); qh = Inches(2.35)
for i, (tl, bd, col) in enumerate(quad):
    x = qx0 if i % 2 == 0 else qx0 + qw + Inches(0.18)
    y = qy0 if i < 2 else qy0 + qh + Inches(0.2)
    card(s, x, y, qw, qh, accent=col)
    txt(s, x + Inches(0.3), y + Inches(0.25), qw - Inches(0.6), Inches(0.5),
        [[R(tl, 19, WHITE, True)]])
    txt(s, x + Inches(0.3), y + Inches(0.85), qw - Inches(0.6), Inches(1.4),
        [[R(bd, 14.5, MUTED)]], ls=1.3)
page_deco(s, 3)

# =================================================================
# SLIDE 4 — 업무 분장 (friend content kept verbatim)
# =================================================================
s = slide()
section_head(s, "ROLES & MODULES", "업무 분장 및 담당 모듈")
txt(s, Inches(0.7), Inches(1.8), Inches(12), Inches(0.5),
    [[R("세 명의 팀원이 각자의 전문 영역을 담당하며, 핵심 알고리즘과 자료구조를 "
        "직접 구현하여 시스템 전 영역을 커버합니다.", 13.5, MUTED)]])
cols = ["이름", "역할", "담당 모듈", "자료구조", "알고리즘"]
cw = [Inches(1.55), Inches(2.5), Inches(2.95), Inches(2.5), Inches(2.45)]
rows = [
    ("레광도안", "팀장 · Backend & Algorithm", "navigation.py (내비게이션)",
     "그래프(인접 리스트), 최소 힙", "다익스트라, A*", False),
    ("아담임란", "개발자 · Resource Management", "booking.py (강의실 예약)",
     "해시 테이블, 이진 탐색 트리", "퀵 정렬, 이진 탐색", False),
    ("쩐득롱", "개발자 · Exchange Ecosystem", "book_exchange.py (중고 장터)",
     "그래프, 연결 리스트", "DFS, KMP 문자열 매칭", True),
]
tx0 = Inches(0.7); ty = Inches(2.35)
# header
cx = tx0
for j, c in enumerate(cols):
    box(s, cx, ty, cw[j], Inches(0.55), fill=BLUE, line=NAVY, lw=1)
    txt(s, cx, ty, cw[j], Inches(0.55), [[R(c, 13.5, WHITE, True)]],
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    cx += cw[j]
ry = ty + Inches(0.55)
rh = Inches(1.18)
for (nm, role, mod, ds, alg, hl) in rows:
    cx = tx0
    fill = PANEL2 if hl else PANEL
    vals = [nm, role, mod, ds, alg]
    for j, v in enumerate(vals):
        box(s, cx, ry, cw[j], rh, fill=fill, line=(ACCENT if hl else LINE),
            lw=1.5 if hl else 0.75)
        is_name = (j == 0)
        col = WHITE if is_name else MUTED
        fnt = MONO if j == 2 else FONT
        sz = 14 if is_name else 12.5
        txt(s, cx + Inches(0.12), ry, cw[j] - Inches(0.24), rh,
            [[R(v, sz, ACCENT if (hl and is_name) else col, is_name, fnt)]],
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, ls=1.1)
        cx += cw[j]
    ry += rh
txt(s, tx0, ry + Inches(0.08), Inches(12), Inches(0.4),
    [[R("★ 본 발표는 ", 12.5, WARN, True), R("쩐득롱 — Exchange Ecosystem", 12.5, ACCENT, True),
      R(" 모듈을 중심으로 진행됩니다.", 12.5, MUTED)]])
page_deco(s, 4)

# =================================================================
# SLIDE 5 — 입력 데이터 구조
# =================================================================
s = slide()
section_head(s, "INPUT DATA", "입력 데이터 구조")
txt(s, Inches(0.7), Inches(1.85), Inches(6.3), Inches(1.3),
    [[R("교재 교환 데이터는 ", 14.5, MUTED), R("MySQL", 14.5, WHITE, True),
      R(" 관계형 DB에 3개 테이블로 정규화되어 저장됩니다. 학생·교재·희망 교재가 "
        "외래키로 연결되어 그래프 노드·간선 구성의 기반이 됩니다.", 14.5, MUTED)]], ls=1.35)
tbls = [
    ("students", "학생 계정 — 학번(PK), 이름, 비밀번호, 연락처, 역할"),
    ("books", "보유 교재 — 소유 학생(FK), 교재명"),
    ("wishlist", "필요 교재 — 요청 학생(FK), 희망 교재명"),
]
ty = Inches(3.2)
for nm, ds in tbls:
    card(s, Inches(0.7), ty, Inches(6.3), Inches(0.95), accent=ACCENT)
    txt(s, Inches(0.95), ty, Inches(2.0), Inches(0.95),
        [[R(nm, 16, ACCENT, True, MONO)]], anchor=MSO_ANCHOR.MIDDLE)
    txt(s, Inches(2.7), ty, Inches(4.2), Inches(0.95),
        [[R(ds, 12.5, MUTED)]], anchor=MSO_ANCHOR.MIDDLE, ls=1.1)
    ty += Inches(1.08)
# schema code block
box(s, Inches(7.25), Inches(1.85), Inches(5.4), Inches(4.55), fill=CODEBG, line=ACCENT, lw=1)
box(s, Inches(7.25), Inches(1.85), Inches(0.08), Inches(4.55), fill=ACCENT, shape=MSO_SHAPE.RECTANGLE)
code = [
    ("# 교환 관계 = 그래프 데이터", RGBColor(0x6B, 0x7F, 0xA3)),
    ("students  (student_id PK, username,", SOFT),
    ("           password, contact_info)", SOFT),
    ("books     (id PK, student_id FK,", SOFT),
    ("           book_name)        # 노드", GOOD),
    ("wishlist  (id PK, student_id FK,", SOFT),
    ("           wanted_book_name) # 간선", GOOD),
    ("", SOFT),
    ("# 간선 규칙", RGBColor(0x6B, 0x7F, 0xA3)),
    ("A.book_name == B.wanted_book_name", RGBColor(0xFF, 0x9A, 0xA2)),
    ("        ⇒  A → B 방향 간선", ACCENT),
]
txt(s, Inches(7.55), Inches(2.05), Inches(5.0), Inches(4.2),
    [[R(t, 13, c, False, MONO)] for t, c in code], ls=1.22, sa=2)
txt(s, Inches(0.7), Inches(6.55), Inches(12), Inches(0.4),
    [[R("출처: 가천대 IT학과 전공 교재명 + 시연용 Mock 학생 10명 + 관리자 1명 seed 데이터",
        12, MUTED)]])
page_deco(s, 5)

# =================================================================
# SLIDE 6 — 사용된 자료구조 & 알고리즘
# =================================================================
s = slide()
section_head(s, "DATA STRUCTURES & ALGORITHMS", "사용된 자료구조 & 알고리즘")
da = [
    ("1", "유향 그래프 (Directed Graph)", "DS",
     "특징: 교환은 한 방향 → DiGraph로 표현, 노드=학생·교재 / 간선=보유==필요",
     "구현 위치: book_exchange.py → find_barter_cycles()"),
    ("2", "MySQL 관계형 DB", "DS",
     "특징: rerun에도 데이터 영구 보존, students·books·wishlist 정규화",
     "구현 위치: db_helper.py → init_database()"),
    ("3", "DFS 사이클 탐지", "ALGO",
     "특징: 그래프 깊이 우선 탐색으로 폐쇄형 다자간 교환 경로 완전 탐색",
     "구현 위치: nx.simple_cycles(G) (DFS 기반)"),
    ("4", "KMP 문자열 매칭", "ALGO",
     "특징: LPS 배열 기반 O(n+m) 부분 문자열 검색, 거래소 교재명 고속 매칭",
     "구현 위치: book_exchange.py → kmp_contains()"),
    ("5", "Greedy 최단 사이클 선택", "ALGO",
     "특징: 여러 사이클 중 길이가 가장 짧은 사이클 우선 선택 → 참여 인원 최소화",
     "구현 위치: book_exchange.py → find_user_cycles()"),
]
cy = Inches(1.85)
for i, (num, title, kind, feat, loc) in enumerate(da):
    h = Inches(0.86)
    col = ACCENT if kind == "ALGO" else PURPLE
    card(s, Inches(0.7), cy, Inches(11.95), h, accent=col)
    # number badge
    box(s, Inches(0.92), cy + Inches(0.18), Inches(0.5), Inches(0.5), fill=col)
    txt(s, Inches(0.92), cy + Inches(0.18), Inches(0.5), Inches(0.5),
        [[R(num, 18, NAVY, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, Inches(1.65), cy + Inches(0.1), Inches(4.2), Inches(0.7),
        [[R(title, 16, WHITE, True)], [R(kind, 10.5, col, True)]], ls=1.0, sa=1)
    txt(s, Inches(5.95), cy + Inches(0.12), Inches(6.5), Inches(0.7),
        [[R(feat, 12, MUTED)],
         [R(loc, 11, ACCENT, False, MONO)]], ls=1.1, sa=2)
    cy += h + Inches(0.12)
page_deco(s, 6)

# =================================================================
# SLIDE 7 — 시스템 아키텍처
# =================================================================
s = slide()
section_head(s, "SYSTEM ARCHITECTURE", "시스템 아키텍처 & 구현 구조")
pic(s, DECOR, Inches(7.7), Inches(1.95), w=Inches(5.2))
txt(s, Inches(0.7), Inches(1.85), Inches(6.6), Inches(0.6),
    [[R("계층형 설계 — 책임 분리로 유지보수성과 확장성 확보", 14.5, SOFT, True)]])
layers = [
    ("① 사용자 레이어 (Streamlit UI)", "main.py · 3개 탭(개인 관리 / 거래소 / DFS 엔진) 렌더링", BLUE),
    ("② 로직 레이어 (Controller)", "book_exchange.py · 그래프 구성, KMP 검색, DFS 사이클 매칭", ACCENT),
    ("③ 데이터 레이어 (Data Layer)", "db_helper.py + MySQL · CRUD, 캐싱, seed 데이터 관리", GOOD),
]
ly = Inches(2.6)
for tl, ds, col in layers:
    card(s, Inches(0.7), ly, Inches(6.7), Inches(1.15), accent=col)
    txt(s, Inches(0.95), ly + Inches(0.15), Inches(6.2), Inches(0.5),
        [[R(tl, 16, WHITE, True)]])
    txt(s, Inches(0.95), ly + Inches(0.6), Inches(6.2), Inches(0.5),
        [[R(ds, 12, MUTED, False, MONO)]], ls=1.05)
    ly += Inches(1.3)
txt(s, Inches(7.7), Inches(6.0), Inches(5.2), Inches(0.6),
    [[R("▲ 교환 네트워크 그래프 — 하이라이트된 폐쇄형 사이클", 11.5, MUTED)]],
    align=PP_ALIGN.CENTER)
page_deco(s, 7)

# =================================================================
# SLIDE 8 — 핵심 코드 구현
# =================================================================
s = slide()
section_head(s, "CORE CODE", "핵심 코드 구현 (Core Implementation)")
txt(s, Inches(0.7), Inches(1.8), Inches(12), Inches(0.5),
    [[R("보유 교재와 상대의 필요 교재를 비교해 방향 간선을 만들고, "
        "DFS 기반 simple_cycles로 모든 폐쇄형 교환 사이클을 탐색합니다.", 13.5, MUTED)]])
box(s, Inches(0.7), Inches(2.4), Inches(7.7), Inches(3.9), fill=CODEBG, line=ACCENT, lw=1)
box(s, Inches(0.7), Inches(2.4), Inches(0.08), Inches(3.9), fill=ACCENT, shape=MSO_SHAPE.RECTANGLE)
code = [
    ("# 보유==상대 필요 → 간선 생성, DFS로 사이클 탐색", RGBColor(0x6B, 0x7F, 0xA3)),
    ("def find_barter_cycles(data):", RGBColor(0xFF, 0x9A, 0xA2)),
    ("    graph = {u: [] for u in data}", SOFT),
    ("    for u in data:", SOFT),
    ("        for v in data:", SOFT),
    ("            if u != v and \\", SOFT),
    ("               data[u][\"has\"] == data[v][\"wants\"]:", SOFT),
    ("                graph[u].append(v)", GOOD),
    ("    G = nx.DiGraph(graph)", SOFT),
    ("    cycles = nx.simple_cycles(G)   # DFS", ACCENT),
    ("    return [c for c in cycles if len(c) >= 2]", GOOD),
]
txt(s, Inches(1.0), Inches(2.6), Inches(7.3), Inches(3.6),
    [[R(t, 13.5, c, False, MONO)] for t, c in code], ls=1.25, sa=2)
# explanation bullets
exps = [
    ("🔗", "간선 생성", "A의 보유 교재 == B의 필요 교재일 때 A→B 방향 간선"),
    ("🔁", "DFS 탐색", "NetworkX simple_cycles(DFS)로 모든 사이클 완전 탐색"),
    ("✅", "유효 사이클", "길이 2 이상만 반환 → 실제 교환 가능 경로만 추출"),
]
ey = Inches(2.4)
for ic, tl, ds in exps:
    card(s, Inches(8.6), ey, Inches(4.05), Inches(1.22), accent=ACCENT)
    txt(s, Inches(8.8), ey + Inches(0.16), Inches(3.7), Inches(0.5),
        [[R(ic + "  ", 16, WHITE), R(tl, 15, WHITE, True)]])
    txt(s, Inches(8.8), ey + Inches(0.62), Inches(3.7), Inches(0.55),
        [[R(ds, 11.5, MUTED)]], ls=1.1)
    ey += Inches(1.34)
page_deco(s, 8)

# =================================================================
# SLIDE 9 — 최종 완성 결과
# =================================================================
s = slide()
section_head(s, "FINAL RESULTS", "최종 완성 결과 (Final Results)")
txt(s, Inches(0.7), Inches(1.85), Inches(12), Inches(0.5),
    [[R("Streamlit 웹 인터페이스 구축이 완료되었으며, 다음 기능을 정상 지원합니다.",
        14.5, SOFT, True)]])
feats = [
    ("📦", "개인 교재 리소스 관리", "보유·필요 교재 등록/삭제 (MySQL 연동 CRUD)"),
    ("🛒", "공개 교재 거래소", "KMP 검색으로 전체 교재 거래 목록 실시간 필터링"),
    ("🗺️", "DFS 교환 사이클 엔진", "버튼 클릭 시 폐쇄형 교환 사이클 탐색 + 그래프 시각화"),
    ("📞", "교환 연락망 자동 생성", "매칭된 사이클 참여자 연락처 표 자동 구성"),
    ("🛡️", "관리자 대시보드", "전체 학생·교재 관리 및 모니터링"),
    ("🌐", "외부 추천 Fallback", "사이클 없을 시 알라딘·쿠팡·교보 링크 추천"),
]
fx0 = Inches(0.7); fw = Inches(3.92); fh = Inches(1.5)
for i, (ic, tl, ds) in enumerate(feats):
    col = i % 3
    row = i // 3
    x = fx0 + col * (fw + Inches(0.18))
    y = Inches(2.55) + row * (fh + Inches(0.2))
    card(s, x, y, fw, fh, accent=ACCENT)
    txt(s, x + Inches(0.22), y + Inches(0.18), fw - Inches(0.4), Inches(0.5),
        [[R(ic + "  ", 17, WHITE), R(tl, 14.5, WHITE, True)]])
    txt(s, x + Inches(0.22), y + Inches(0.72), fw - Inches(0.44), Inches(0.65),
        [[R(ds, 11.5, MUTED)]], ls=1.15)
page_deco(s, 9)

# =================================================================
# SLIDE 10 — 스크린샷 (placeholder)
# =================================================================
s = slide()
section_head(s, "SCREENSHOTS", "실제 구동 화면")
shots = [
    ("로그인 & 개인 교재 관리", "학번 202339835로 로그인 → 보유/필요 교재 2열 관리 화면"),
    ("DFS 사이클 + 연락망", "DFS 엔진 실행 → 4인 교환 사이클 다이어그램 & 연락처 표"),
]
sx0 = Inches(0.7); sw = Inches(5.95)
for i, (tl, ds) in enumerate(shots):
    x = sx0 + i * (sw + Inches(0.18))
    box(s, x, Inches(1.95), sw, Inches(3.6), fill=PANEL, line=ACCENT, lw=1.2)
    txt(s, x, Inches(3.35), sw, Inches(0.8),
        [[R("🖼  여기에 캡처 이미지 삽입", 16, MUTED, True)]], align=PP_ALIGN.CENTER)
    card(s, x, Inches(5.7), sw, Inches(1.05), accent=ACCENT)
    txt(s, x + Inches(0.25), Inches(5.8), sw - Inches(0.5), Inches(0.45),
        [[R(tl, 15, WHITE, True)]])
    txt(s, x + Inches(0.25), Inches(6.25), sw - Inches(0.5), Inches(0.45),
        [[R(ds, 11.5, MUTED)]], ls=1.1)
page_deco(s, 10)

# =================================================================
# SLIDE 11 — PMI
# =================================================================
s = slide()
section_head(s, "LESSONS LEARNED", "기술 학습 및 경험 (PMI 관점)")
pmi = [
    ("Plus (강점/성과)", GOOD, [
        "이론(DFS·KMP)을 실제 UI 검색·매칭에 직접 연결",
        "교환 관계를 유향 그래프로 모델링해 다자간 거래 자동화",
        "MySQL 캐싱·세션으로 Streamlit 성능 최적화"]),
    ("Minus (약점/한계)", WARN, [
        "Streamlit rerun 시 seed 데이터 중복/삭제 버그 → 조건부 seed로 해결",
        "초기 UI 렌더링 지연 → 캐싱·지연 실행(lazy DFS)으로 개선",
        "테스트 데이터 규모가 작아 대규모 그래프 성능 검증 부족"]),
    ("Interesting (흥미로운 점)", ACCENT, [
        "'책 이름 일치'만으로 실제 교환 네트워크가 형성됨",
        "1:1로 불가능한 거래가 사이클로는 성사되는 구조",
        "simple_cycles의 DFS 탐색 과정을 그래프로 시각화"]),
    ("Verification (팀 확인)", PURPLE, [
        "자료구조 2종 + 알고리즘 3종 요구사항 충족",
        "알고리즘 직접 구현(KMP LPS) 제약 조건 준수",
        "팀 코드 컨벤션·모듈 분리 기준 준수"]),
]
qx0 = Inches(0.7); qy0 = Inches(1.95); qw = Inches(5.95); qh = Inches(2.4)
for i, (tl, col, lines) in enumerate(pmi):
    x = qx0 if i % 2 == 0 else qx0 + qw + Inches(0.18)
    y = qy0 if i < 2 else qy0 + qh + Inches(0.18)
    card(s, x, y, qw, qh, accent=col)
    txt(s, x + Inches(0.3), y + Inches(0.2), qw - Inches(0.6), Inches(0.5),
        [[R(tl, 17, col, True)]])
    txt(s, x + Inches(0.3), y + Inches(0.78), qw - Inches(0.6), Inches(1.5),
        [[R("• " + ln, 12.5, MUTED)] for ln in lines], ls=1.2, sa=4)
page_deco(s, 11)

# =================================================================
# SLIDE 12 — 감사합니다
# =================================================================
s = slide(NAVY2)
grad(s, 0, 0, SW, SH, (0x0F, 0x27, 0x47), (0x0B, 0x1A, 0x33), angle=120,
     shape=MSO_SHAPE.RECTANGLE)
pic(s, HERO, Inches(8.3), Inches(3.7), w=Inches(4.6))
txt(s, Inches(0.9), Inches(2.0), Inches(8), Inches(0.5),
    [[R("THANK YOU  ·  Q & A", 15, ACCENT, True)]])
txt(s, Inches(0.85), Inches(2.6), Inches(9), Inches(1.4),
    [[R("감사합니다", 56, WHITE, True)]])
txt(s, Inches(0.9), Inches(4.0), Inches(7.5), Inches(1.2),
    [[R("이상으로 G-Barter 자동 교재 교환 시스템 — ", 16, MUTED),
      R("Exchange Ecosystem", 16, ACCENT, True),
      R(" 발표를 마칩니다. 질문을 환영합니다.", 16, MUTED)]], ls=1.3)
txt(s, Inches(0.9), Inches(5.4), Inches(8), Inches(0.5),
    [[R("쩐득롱 (202339835)  ·  modules/book_exchange.py", 13, SOFT, False, MONO)]])
page_deco(s, 12)

out = r"d:\Gachon_Finder\G-Barter_발표자료_A7M_쩐득롱.pptx"
prs.save(out)
print("SAVED OK")
