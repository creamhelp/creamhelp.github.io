# SwingCatch 지원 사이트 생성기: 틀 하나 + 언어별 문구(i18n/<언어>.py) → swingcatch/<언어>/{index,support,privacy}.html
# 영어는 swingcatch/ 바로 아래. 사용: python3 build.py   (밑줄로 시작하는 이 폴더는 사이트에 나가지 않는다)
# pickday/_build/build.py 를 옮겨 왔다(2026-11-15). App Store 주소가 아직 없어서:
#   - assets/icon.png 가 없으면 머리에 글자 네모("S")를 그리고, 탭 아이콘과 마지막 권유 칸의 아이콘을 뺀다.
#   - assets/<언어 폴더>/shot-<이름>.jpg(SHOTS 의 이름)가 하나도 없으면 "앱 화면" 장을 그리지 않는다(지금은 없다:
#     반복 재생, 두 기기, 각도는 첫머리, 두 기기 장, 각도 장의 그림에 이미 들어 있다).
#   - STORE = None 이면 누를 수 없는 "App Store 출시 예정" 표시를 그린다.
# 그림(세 단계, 첫머리 폰 화면, 두 기기의 아이패드와 폰 화면, 각도 장)은 모두 이 파일이 그리는 SVG 다. 실제 연습 영상 사진은 쓰지 않는다
#   (사용자 요청, 2026-11-23). 그림 속 글은 앱 문구 그대로인 "스윙 N" 과 "실시간"(문구 파일의 screen_swing, screen_live)뿐이다.
import html, importlib.util, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
LOCALES = [  # (폴더, html lang, 언어 이름)
    ("en", "en", "English"), ("ko", "ko", "한국어"), ("ja", "ja", "日本語"), ("zh-Hans", "zh-Hans", "简体中文"),
    ("zh-Hant", "zh-Hant", "繁體中文"), ("es-ES", "es", "Español"), ("de-DE", "de", "Deutsch"), ("fr-FR", "fr", "Français"),
    ("it", "it", "Italiano"), ("pt-BR", "pt-BR", "Português"), ("ru", "ru", "Русский"),
]
# App Store 주소. None 이면 링크 대신 누를 수 없는 "App Store 출시 예정" 표시를 그린다(출시 전).
STORE = "https://apps.apple.com/app/id6838291449"
HAS_ICON = os.path.exists(os.path.join(SITE, "assets", "icon.png"))
SHOTS = ["replay", "duo", "angles", "history"]  # 문구 파일의 shots 와 같은 순서
APPLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.37 12.64c-.02-2.2 1.8-3.26 1.88-3.31-1.02-1.5-2.61-1.7-3.18-1.72-1.35-.14-2.64.8-3.33.8-.69 0-1.74-.78-2.87-.76-1.47.02-2.83.86-3.59 2.18-1.53 2.66-.39 6.59 1.1 8.75.73 1.05 1.6 2.24 2.73 2.2 1.1-.04 1.51-.71 2.84-.71 1.32 0 1.7.71 2.86.69 1.18-.02 1.93-1.07 2.65-2.13.83-1.22 1.18-2.4 1.2-2.46-.03-.01-2.3-.88-2.33-3.5zM14.2 6.17c.6-.73 1.01-1.75.9-2.76-.87.04-1.92.58-2.54 1.31-.56.65-1.05 1.69-.92 2.68.97.08 1.96-.49 2.56-1.23z"/></svg>'
G = {  # 선 그림(24×24)
    "camera": '<rect x="2" y="6" width="14" height="12" rx="2.5"/><path d="M16 10.5l6-3.5v10l-6-3.5"/>',
    "ball": '<circle cx="15" cy="9" r="5"/><path d="M2 12h6M4 16h6M7 20h5"/>',  # 날아가는 공(소리 물결은 빼었다: 앱은 소리로 가리지 않는다)
    "loop": '<path d="M17 2l3 3-3 3"/><path d="M4 11V9a4 4 0 0 1 4-4h12"/><path d="M7 22l-3-3 3-3"/><path d="M20 13v2a4 4 0 0 1-4 4H4"/>',
    "angle": '<path d="M4 20h16"/><path d="M4 20L16 6"/><path d="M11 20a7 7 0 0 0-2.4-5.3"/>',
    "devices": '<rect x="2" y="4" width="14" height="17" rx="2"/><rect x="17.5" y="9" width="5" height="12" rx="1.5"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M7 14h4M7 17h7"/>',
}
ICONS = ["camera", "ball", "loop", "angle", "devices", "calendar"]  # 문구 파일의 feats 와 같은 순서
e = html.escape

# ── 그림 ───────────────────────────────────────────────────────────────
# 그림은 모두 이 파일이 그리는 SVG 다(실제 연습 영상 사진은 쓰지 않는다, 2026-11-23 사용자 요청).
# 장면 색은 앱의 디자인 토큰(MyGolfLab/Sources/DesignSystem/Tokens.swift)에서 시작하고 밝은 화면과 어두운 화면에서 같다.
# 한 쪽에 SVG 가 여럿 들어가므로 그라데이션과 필터의 id 에는 그림마다 앞글자(uid)를 붙인다.
C = dict(wall="#0C1410", turf="#1B5631", stripe="#205F39", bone="#FFFFFF", outline="#000000", left="#FF9F0A", right="#40C8E0",
         angle="#FFD60A", accent="#34C06E", panel="#1C1C1E", live="#30D158")
# 골퍼의 옷: 주황, 청록, 노랑, 초록(관절 점, 각도, 강조색)을 피하고, 흰 뼈 선이 셔츠와 바지 위에서 모두 보이는 색.
WEAR = dict(shirt="#3B5B92", shirt_far="#2E4874", shirt_dark="#2A416B", collar="#5475B0", pants="#D7DADD", pants_far="#AEB3B8",
            pants_line="#8E949A", skin="#D29B74", skin_far="#B07E5C", hair="#3F2D24", cap="#F4F5F1", cap_shade="#C9CEC8",
            shoe="#F6F6F3", shoe_far="#D2D6D2", sole="#9DA4A0", belt="#22252A", glove="#F4F5F1", rim="#BFD3F7",
            grip="#1E2322", shaft="#D5DBD7", clubhead="#C3CAC6", face="#5D6661")

# 오른손잡이 골퍼를 오른쪽 어깨 뒤(뒤쪽 비스듬히)에서 본 모습. 앱이 실제로 찍는 시점이다(정면은 그리지 않는다).
# 골퍼는 그림 오른쪽 아래의 공을 본다. 좌표는 200×280 상자, 땅은 y≈264. l 은 골퍼의 왼쪽(먼 쪽), r 은 오른쪽(가까운 쪽).
# face 는 얼굴이 보는 방향(도, 0 은 오른쪽, 90 은 아래), "back" 이면 뒤통수. order 는 뒤에서 앞으로 그리는 차례.
POSES = {
    "address": dict(head=(130, 76), ls=(105, 80), rs=(112, 92), le=(110, 116), re=(115, 127), lw=(121, 149), rw=(123, 156),
                    lh=(69, 137), rh=(83, 142), lk=(87, 190), rk=(101, 194), la=(91, 245), ra=(81, 256),
                    club=(175, 252), face=32, feet=("side", "side"),
                    order=("larm", "lleg", "pelvis", "rleg", "torso", "head", "club", "rarm", "hands")),
    "top": dict(head=(129, 79), ls=(123, 99), rs=(91, 77), le=(112, 72), re=(77, 87), lw=(97, 48), rw=(93, 52),
                lh=(84, 141), rh=(68, 136), lk=(101, 193), rk=(93, 194), la=(91, 245), ra=(81, 256),
                club=(140, 34), face=36, feet=("side", "side"),
                order=("lleg", "pelvis", "rleg", "torso", "club", "head", "larm", "rarm", "hands")),
    "impact": dict(head=(129, 73), ls=(100, 68), rs=(115, 94), le=(108, 106), re=(114, 122), lw=(120, 146), rw=(122, 153),
                   lh=(65, 132), rh=(86, 138), lk=(79, 188), rk=(103, 192), la=(88, 244), ra=(86, 250),
                   club=(175, 252), face=34, feet=("side", "heel_up"),
                   order=("larm", "lleg", "pelvis", "rleg", "torso", "head", "club", "rarm", "hands")),
    "finish": dict(head=(93, 57), ls=(70, 91), rs=(110, 80), le=(50, 104), re=(98, 66), lw=(64, 63), rw=(68, 60),
                   lh=(76, 145), rh=(100, 151), lk=(80, 197), rk=(93, 205), la=(81, 247), ra=(104, 238),
                   club=(136, 108), face="back", feet=("back", "toe"),
                   order=("rarm", "lleg", "rleg", "pelvis", "torso", "head", "club", "larm", "hands")),
}
BALL = (184, 252)  # 공(어드레스, 백스윙, 임팩트 때): 발 앞 오른쪽

BONES = [("ls", "rs"), ("ls", "le"), ("le", "lw"), ("rs", "re"), ("re", "rw"), ("ls", "lh"), ("rs", "rh"),
         ("lh", "rh"), ("lh", "lk"), ("lk", "la"), ("rh", "rk"), ("rk", "ra")]
POINTS = ("head", "ls", "rs", "le", "re", "lw", "rw", "lh", "rh", "lk", "rk", "la", "ra", "club")
JOINTS = ["ls", "rs", "le", "re", "lw", "rw", "lh", "rh", "lk", "rk", "la", "ra"]
BENDS = [("lh", "lk", "la"), ("rh", "rk", "ra"), ("ls", "le", "lw"), ("rs", "re", "rw")]  # 무릎과 팔꿈치 호
SIDES = ["spine", "left", "right", "left", "right", "left", "right"]  # 각도 일곱 줄의 표식(척추, 왼 고관절, 오른 고관절, ...)

def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")

def mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)

def along(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

def unit(a, b):
    d = math.dist(a, b) or 1
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)

def inside(a, b, c):
    """b 에서 a 와 c 로 가는 두 선 사이 각도(0~180). 앱의 BodyAngles.inside 와 같다."""
    deg = abs(math.atan2(a[1] - b[1], a[0] - b[0]) - math.atan2(c[1] - b[1], c[0] - b[0])) * 180 / math.pi
    return 360 - deg if deg > 180 else deg

def body_angles(P):
    """화면에 보이는 각도 일곱 개(척추, 왼 고관절, 오른 고관절, 왼 무릎, 오른 무릎, 왼 팔꿈치, 오른 팔꿈치). 앱의 BodyAngles 를 옮겼다.
    고관절은 새 정의: 척추(두 엉덩이 가운데에서 두 어깨 가운데로)와 같은 쪽 허벅지 사이의 몸 앞쪽 각. 똑바로 서면 180."""
    S, H = mid(P["ls"], P["rs"]), mid(P["lh"], P["rh"])
    spine = abs(math.atan2(S[0] - H[0], H[1] - S[1])) * 180 / math.pi
    up = (S[0] - H[0], S[1] - H[1])
    hip = lambda h, k: inside((P[h][0] + up[0], P[h][1] + up[1]), P[h], P[k])
    vals = [spine, hip("lh", "lk"), hip("rh", "rk")] + [inside(P[a], P[j], P[b]) for a, j, b in BENDS]
    return [round(v) for v in vals]

ANGLES = body_angles(POSES["impact"])  # 사이트의 모든 각도 숫자(첫머리 폰, 두 기기, 각도 장)는 이 한 자세의 값이다

def placed(pose, tx, ty, s):
    return {k: (tx + v[0] * s, ty + v[1] * s) for k, v in POSES[pose].items() if k in POINTS}

def smooth(pts):
    """점들을 지나는 닫힌 부드러운 곡선(Catmull-Rom 을 3차 베지어로)."""
    n = len(pts)
    d = f'M{f(pts[0][0])} {f(pts[0][1])}'
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        d += (f'C{f(p1[0] + (p2[0] - p0[0]) / 6)} {f(p1[1] + (p2[1] - p0[1]) / 6)} '
              f'{f(p2[0] - (p3[0] - p1[0]) / 6)} {f(p2[1] - (p3[1] - p1[1]) / 6)} {f(p2[0])} {f(p2[1])}')
    return d + "Z"

def frame(pts, u):
    """꺾은선 pts 위 u(0..len-1, 정수는 관절)에서의 위치와 옆 방향. 관절 둘레에서는 앞뒤 방향을 섞어 꺾임이 둥글다.
    옆 방향은 진행 방향의 왼쪽(화면에서는 아래로 가는 선의 오른쪽): 다리와 팔에서는 몸 앞쪽, 위로 가는 몸통에서는 등 쪽."""
    last = len(pts) - 1
    i = min(int(u), last - 1) if u >= 0 else 0
    t = u - i
    pos = along(pts[i], pts[i + 1], t)
    d = unit(pts[i], pts[i + 1])
    blend = .3
    if t < blend and i > 0:
        p, w = unit(pts[i - 1], pts[i]), .5 + t / blend / 2
        d = (p[0] * (1 - w) + d[0] * w, p[1] * (1 - w) + d[1] * w)
    elif t > 1 - blend and i < last - 1:
        nx, w = unit(pts[i + 1], pts[i + 2]), .5 + (1 - t) / blend / 2
        d = (nx[0] * (1 - w) + d[0] * w, nx[1] * (1 - w) + d[1] * w)
    m = math.hypot(*d) or 1
    return pos, (d[1] / m, -d[0] / m), (d[0] / m, d[1] / m)

def ribbon(pts, stations, cap0=0, cap1=0):
    """꺾은선을 따라 양옆 너비가 달라지는 살 붙은 모양. stations 는 (u, 옆 방향 쪽 너비, 반대쪽 너비). cap 은 양 끝을 둥글게 내미는 길이."""
    A, B = [], []
    for u, a, b in stations:
        pos, n, _ = frame(pts, u)
        A.append((pos[0] + n[0] * a, pos[1] + n[1] * a))
        B.append((pos[0] - n[0] * b, pos[1] - n[1] * b))
    out = list(A)
    if cap1:
        pos, _, d = frame(pts, stations[-1][0])
        out.append((pos[0] + d[0] * cap1, pos[1] + d[1] * cap1))
    out += B[::-1]
    if cap0:
        pos, _, d = frame(pts, stations[0][0])
        out.append((pos[0] - d[0] * cap0, pos[1] - d[1] * cap0))
    return smooth(out)

def crease(pts, j, half, color, n=2):
    """관절 j 의 접히는 쪽에 옷 주름 몇 줄."""
    d1, d2 = unit(pts[j - 1], pts[j]), unit(pts[j], pts[j + 1])
    cross = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(cross) < .12:
        return ""
    side = -1 if cross > 0 else 1  # 접히는 쪽
    o = []
    for i in range(n):
        u = j - .1 + .2 * i
        pos, nr, d = frame(pts, u)
        a = (pos[0] + nr[0] * side * half * .95, pos[1] + nr[1] * side * half * .95)
        k = (i - (n - 1) / 2) * 5
        b = (pos[0] + nr[0] * side * half * .15 + d[0] * k, pos[1] + nr[1] * side * half * .15 + d[1] * k)
        c = (mid(a, b)[0] + d[0] * k * .4, mid(a, b)[1] + d[1] * k * .4)
        o.append(f'M{f(a[0])} {f(a[1])}Q{f(c[0])} {f(c[1])} {f(b[0])} {f(b[1])}')
    return f'<path d="{"".join(o)}" fill="none" stroke="{color}" stroke-opacity=".5" stroke-width="1.1" stroke-linecap="round"/>'

SHOE_SIDE = "M-7.5-5C-8.6 0-9.8 4.5-9.4 8.4L18.5 8.4C22.4 8.4 23.4 5 20.6 2.6C17 0 11.4-.6 6.5-5Z"

def shoe(a, kind, near):
    """신발. side: 발끝이 공 쪽(오른쪽), heel_up: 뒤꿈치를 든 임팩트의 오른발, back: 뒤에서 본 발, toe: 발끝으로 선 피니시의 오른발(밑창이 보인다)."""
    W = WEAR
    col = W["shoe"] if near else W["shoe_far"]
    if kind in ("side", "heel_up"):
        rot = f' rotate(24)' if kind == "heel_up" else ""
        return (f'<g transform="translate({f(a[0])} {f(a[1])}){rot}"><path d="{SHOE_SIDE}" fill="{col}"/>'
                f'<path d="M-9.6 6.6H20.4C22.2 6.8 22.2 9.4 20 9.4H-9C-10 9.4-10.2 6.8-9.6 6.6Z" fill="{W["sole"]}"/>'
                f'<path d="M4-1.5l3.5 2.6M7.5-.2l3 2.2" stroke="{W["cap_shade"]}" stroke-width="1" stroke-linecap="round"/></g>')
    if kind == "back":
        return (f'<g transform="translate({f(a[0])} {f(a[1])})"><path d="M-6.5-4C-8 2-8 6-7.5 9H7.5C8 6 8 2 6.5-4Z" fill="{col}"/>'
                f'<path d="M-7.6 7H7.6V9.4H-7.6Z" fill="{W["sole"]}"/><path d="M0-3V3" stroke="{W["cap_shade"]}" stroke-width="1.6" stroke-linecap="round"/></g>')
    return (f'<g transform="translate({f(a[0])} {f(a[1])}) rotate(8)"><path d="M-6-4C-7.5 4-7 12-4.5 17.5C-2.5 20 2.5 20 4.5 17.5C7 12 7.5 4 6-4Z" fill="{col}"/>'
            f'<path d="M-4.6 0C-5.4 6-5 11-3.4 15.4C-1.8 17.4 1.8 17.4 3.4 15.4C5 11 5.4 6 4.6 0Z" fill="{W["sole"]}"/>'
            f'<path d="M-3.4 4H3.4M-3.6 8H3.6M-3 12H3" stroke="{W["shoe_far"]}" stroke-width="1" stroke-linecap="round"/></g>')

def leg(P, side, near, kind):
    """바지 입은 다리 하나: 허벅지 뒤(햄스트링)와 종아리 뒤가 조금 불룩하고, 무릎 뒤 주름, 밑단, 아래쪽 그늘."""
    W = WEAR
    pts = [P[side + "h"], P[side + "k"], P[side + "a"]]
    k = 1 if near else .93
    if kind in ("back", "toe"):  # 뒤에서 본 다리: 좌우가 같다
        st = [(0, 10.5, 10.5), (.35, 10.5, 10.5), (.75, 8.6, 8.6), (1, 7.8, 7.8), (1.3, 7.6, 7.8), (1.7, 6.6, 6.8), (1.97, 6.4, 6.4)]
    else:
        st = [(0, 9.5, 11), (.3, 10.2, 10.8), (.7, 8.8, 8.6), (1, 8, 7.4), (1.28, 6.8, 8), (1.65, 6.2, 7), (1.97, 6.4, 6.6)]
    st = [(u, a * k, b * k) for u, a, b in st]
    col = W["pants"] if near else W["pants_far"]
    o = [shoe(P[side + "a"], kind, near), f'<path d="{ribbon(pts, st, cap0=6, cap1=1.5)}" fill="{col}"/>']
    if near:  # 다리 뒤쪽(조명 반대쪽) 그늘과 옆 솔기
        shade = [(u, -b * .25, b) for u, a, b in st]
        o.append(f'<path d="{ribbon(pts, shade, cap0=3)}" fill="#1C2733" fill-opacity=".13"/>')
    o.append(crease(pts, 1, 7.5 * k, W["pants_line"]))
    pos, n, d = frame(pts, 1.93)
    o.append(f'<path d="M{f(pos[0] + n[0] * 6.2 * k)} {f(pos[1] + n[1] * 6.2 * k)}L{f(pos[0] - n[0] * 6.4 * k)} {f(pos[1] - n[1] * 6.4 * k)}" stroke="{W["pants_line"]}" stroke-opacity=".45" stroke-width="1"/>')
    return "".join(o)

def pelvis(P, p0):
    """엉덩이: 두 고관절을 감싸고 등 쪽으로 불룩한 덩어리(바지 색). 뒤에서 보면 가운데 솔기와 뒷주머니."""
    W = WEAR
    lh, rh = P["lh"], P["rh"]
    H, S = mid(lh, rh), mid(P["ls"], P["rs"])
    up = unit(H, S)
    if p0["face"] == "back":
        back = (-up[1], up[0])  # 화면 왼쪽
        pts = [(lh[0] - 8, lh[1] - 5), (H[0], H[1] - 6), (rh[0] + 8, rh[1] - 5), (rh[0] + 12.5, rh[1] + 6), (rh[0] + 6, rh[1] + 16),
               (H[0], H[1] + 13), (lh[0] - 6, lh[1] + 16), (lh[0] - 12.5, lh[1] + 6)]
        extra = (f'<path d="M{f(H[0])} {f(H[1] - 6)}Q{f(H[0] + 1.5)} {f(H[1] + 5)} {f(H[0])} {f(H[1] + 13)}" fill="none" stroke="{W["pants_line"]}" stroke-opacity=".5" stroke-width="1.1" stroke-linecap="round"/>'
                 f'<path d="M{f(rh[0] - 3)} {f(rh[1] - 1)}h9M{f(lh[0] - 6)} {f(lh[1] - 1)}h9" stroke="{W["pants_line"]}" stroke-opacity=".45" stroke-width="1" stroke-linecap="round"/>')
        return f'<path d="{smooth(pts)}" fill="{W["pants"]}"/>' + extra
    back = (up[1], -up[0])  # 등 쪽(화면 왼쪽 위)
    back = back if back[0] < 0 else (-back[0], -back[1])
    q = lambda base, a, b: (base[0] + back[0] * a + up[0] * b, base[1] + back[1] * a + up[1] * b)
    pts = [q(lh, 6, 9), q(lh, 12.5, 2), q(lh, 13, -7), q(lh, 6, -15), q(rh, -1, -17), q(rh, -10.5, -9), q(rh, -10.5, 2), q(rh, -6, 9)]
    seam = q(rh, 9, -6)
    return (f'<path d="{smooth(pts)}" fill="{W["pants"]}"/>'
            f'<path d="{smooth([q(lh, 4, -2), q(lh, 13, -7), q(lh, 6, -15), q(rh, 2, -15), q(rh, 6, -6)])}" fill="#1C2733" fill-opacity=".1"/>'
            f'<path d="M{f(q(rh, 3, 1)[0])} {f(q(rh, 3, 1)[1])}Q{f(seam[0])} {f(seam[1])} {f(q(rh, 5, -14)[0])} {f(q(rh, 5, -14)[1])}" fill="none" stroke="{W["pants_line"]}" stroke-opacity=".4" stroke-width="1" stroke-linecap="round"/>')

def torso(P, p0):
    """셔츠 입은 몸통: 척추를 따라 엉덩이에서 어깨까지, 두 어깨와 두 엉덩이가 벌어진 만큼 넓어진다. 허리는 조금 들어가고 등과 가슴은 불룩하다.
    카라, 허리띠, 허리 주름, 아래쪽 그늘, 등 쪽 테두리 빛."""
    W = WEAR
    H, S = mid(P["lh"], P["rh"]), mid(P["ls"], P["rs"])
    up = unit(H, S)
    n = (up[1], -up[0])  # 옆 방향(등 쪽 또는 화면 왼쪽)
    side = lambda j, c: (P[j][0] - c[0]) * n[0] + (P[j][1] - c[1]) * n[1]
    ha, hb = max(side("lh", H), side("rh", H)) + 9.5, max(-side("lh", H), -side("rh", H)) + 9.5
    sa, sb = max(side("ls", S), side("rs", S)) + 9.5, max(-side("ls", S), -side("rs", S)) + 9.5
    back = p0["face"] == "back"
    waist = .86 if back else .92
    L = math.dist(H, S)
    pts = [H, S]
    mix = lambda t: (ha + (sa - ha) * t, hb + (sb - hb) * t)
    wl = waist - (.08 if back else 0)  # 뒤에서 보면 체중을 실은 왼쪽 옆구리가 더 들어간다
    st = [(-.02, ha * .96, hb * .96), (.2, mix(.2)[0] * wl, mix(.2)[1] * waist), (.42, mix(.42)[0] * (waist + .04), mix(.42)[1] * (waist + .05)),
          (.66, mix(.72)[0] * 1.03, mix(.72)[1] * 1.03), (.86, sa * 1.02, sb), (1, sa * .93, sb * .9), (1 + 7 / L, sa * .6, sb * .55)]
    o = [f'<path d="{ribbon(pts, st, cap1=3.5)}" fill="{W["shirt"]}"/>']
    # 그늘: 앞으로 숙인 자세에서는 배 쪽(아래), 뒤에서 보면 오른쪽 옆구리
    shade = [(u, -b * .35, b) for u, a, b in st[:5]]
    o.append(f'<path d="{ribbon(pts, shade)}" fill="{W["shirt_dark"]}" fill-opacity="{".3" if back else ".55"}"/>')
    # 등 쪽 변의 테두리 빛(연습장 조명)
    rim = [frame(pts, u) for u in (.25, .5, .75, .92)]
    rp = [(pos[0] + nn[0] * (a - 1.6), pos[1] + nn[1] * (a - 1.6)) for (pos, nn, _), a in zip(rim, (st[1][1] * 1.02, st[2][1] * 1.04, st[3][1], st[4][1]))]
    o.append(f'<path d="M{f(rp[0][0])} {f(rp[0][1])}C{f(rp[1][0])} {f(rp[1][1])} {f(rp[2][0])} {f(rp[2][1])} {f(rp[3][0])} {f(rp[3][1])}" fill="none" stroke="{W["rim"]}" stroke-opacity=".5" stroke-width="1.4" stroke-linecap="round"/>')
    # 허리 주름: 셔츠가 허리띠 위에서 접힌다
    w0 = frame(pts, .16)[0]
    folds = "".join(f'M{f(w0[0] - n[0] * hb * t0 + up[0] * k)} {f(w0[1] - n[1] * hb * t0 + up[1] * k)}q{f(n[0] * 5 + up[0] * 3)} {f(n[1] * 5 + up[1] * 3)} {f(n[0] * 9 + up[0] * 2)} {f(n[1] * 9 + up[1] * 2)}'
                    for t0, k in ((.8, 1), (.72, 7)))
    o.append(f'<path d="{folds}" fill="none" stroke="{W["shirt_dark"]}" stroke-width="1.2" stroke-linecap="round"/>')
    if back:  # 등 가운데 골과 어깨뼈
        c1, c2 = frame(pts, .3)[0], frame(pts, .8)[0]
        o.append(f'<path d="M{f(c1[0])} {f(c1[1])}Q{f(mid(c1, c2)[0] + 1.5)} {f(mid(c1, c2)[1])} {f(c2[0])} {f(c2[1])}" fill="none" stroke="{W["shirt_dark"]}" stroke-opacity=".8" stroke-width="1.2" stroke-linecap="round"/>')
    # 허리띠
    b0 = frame(pts, .02)[0]
    o.append(f'<path d="M{f(b0[0] + n[0] * (ha * .95 - 1))} {f(b0[1] + n[1] * (ha * .95 - 1))}L{f(b0[0] - n[0] * (hb * .95 - 1))} {f(b0[1] - n[1] * (hb * .95 - 1))}" stroke="{W["belt"]}" stroke-width="3.4" stroke-linecap="round"/>')
    return "".join(o)

def arm(P, side, near):
    """팔 하나: 반소매(어깨의 둥근 살과 소매 끝), 팔꿈치 아래로 가늘어지는 아래팔."""
    W = WEAR
    pts = [P[side + "s"], P[side + "e"], P[side + "w"]]
    k = 1 if near else .92
    skin = W["skin"] if near else W["skin_far"]
    st = [(.35, 6.6, 6.6), (.7, 6.2, 6.2), (1, 5.8, 6), (1.22, 6.3, 5.8), (1.6, 5.2, 5), (1.95, 4.1, 4.1)]
    sl = [(0, 8.2, 8.2), (.18, 8.6, 8.4), (.42, 7.8, 7.8), (.58, 7.6, 7.6)]
    st, sl = [(u, a * k, b * k) for u, a, b in st], [(u, a * k, b * k) for u, a, b in sl]
    pos, n, d = frame(pts, .57)
    o = [f'<path d="{ribbon(pts, st, cap1=2)}" fill="{skin}"/>',
         f'<path d="{ribbon(pts, [(u, -b * .2, b) for u, a, b in st], cap1=1)}" fill="#5A2E14" fill-opacity=".16"/>' if near else "",
         f'<path d="{ribbon(pts, sl, cap0=7.5 if near else 1.5)}" fill="{W["shirt"] if near else W["shirt_far"]}"/>',
         f'<path d="M{f(pos[0] + n[0] * 7.3 * k)} {f(pos[1] + n[1] * 7.3 * k)}L{f(pos[0] - n[0] * 7.3 * k)} {f(pos[1] - n[1] * 7.3 * k)}" stroke="{W["shirt_dark"]}" stroke-width="1.5" stroke-linecap="round"/>']
    return "".join(o)

def head(P, p0):
    """목과 머리. 옆에서 보면 흰 모자와 공 쪽을 보는 챙, 귀, 목덜미 머리카락(얼굴은 그리지 않는다). 뒤에서 보면 뒤통수와 모자 뒤 조절 끈."""
    W = WEAR
    hd, S = P["head"], mid(P["ls"], P["rs"])
    H = mid(P["lh"], P["rh"])
    up = unit(H, S)
    base = (S[0] + up[0] * 6, S[1] + up[1] * 6)
    neck = f'<path d="{ribbon([base, hd], [(0, 6.4, 6.4), (.5, 5.6, 5.6), (1, 5.4, 5.4)], cap0=2)}" fill="{W["skin_far"]}"/>'
    # 카라: 목 둘레의 밝은 띠
    cn = unit(base, hd)
    cp = (-cn[1], cn[0])
    c0 = (base[0] - cn[0] * .5, base[1] - cn[1] * .5)
    collar = f'<path d="M{f(c0[0] + cp[0] * 5.6)} {f(c0[1] + cp[1] * 5.6)}Q{f(c0[0] - cn[0] * 3.5)} {f(c0[1] - cn[1] * 3.5)} {f(c0[0] - cp[0] * 5.6)} {f(c0[1] - cp[1] * 5.6)}" fill="none" stroke="{W["collar"]}" stroke-width="2.6" stroke-linecap="round"/>'
    if p0["face"] == "back":
        skull = (f'<g transform="translate({f(hd[0])} {f(hd[1])}) rotate(4)">'
                 f'<ellipse cx="-12" cy="2.5" rx="2.2" ry="3.6" fill="{W["skin_far"]}"/><ellipse cx="12" cy="2.5" rx="2.2" ry="3.6" fill="{W["skin"]}"/>'
                 f'<ellipse rx="12.2" ry="14" fill="{W["hair"]}"/>'
                 f'<path d="M-12.6 1.5C-13.6-8-8-15.4 0-15.4C8-15.4 13.6-8 12.6 1.5C8 3 5.5 3 4.6 2.6C4.4-1.6-4.4-1.6-4.6 2.6C-5.5 3-8 3-12.6 1.5Z" fill="{W["cap"]}"/>'
                 f'<path d="M6-13.2C10.4-10 13-5 12.6 1.5C10 2.4 8 2.7 6.6 2.8C8.6-3 8.4-8.6 6-13.2Z" fill="{W["cap_shade"]}" fill-opacity=".7"/>'
                 f'<path d="M-4.6 2.6C-2 3.6 2 3.6 4.6 2.6" fill="none" stroke="{W["cap_shade"]}" stroke-width="1.6" stroke-linecap="round"/>'
                 f'<circle cy="-15" r="1.4" fill="{W["cap_shade"]}"/></g>')
    else:
        skull = (f'<g transform="translate({f(hd[0])} {f(hd[1])}) rotate({p0["face"]})">'
                 f'<path d="M12.4-2.6C16-3.6 20.5-2.6 23 .2C20 .8 16 .8 12.6 .8Z" fill="{W["cap_shade"]}"/>'
                 f'<ellipse rx="12.4" ry="13.6" fill="{W["skin"]}"/>'
                 f'<path d="M-12.4-1C-13 6-10 11.8-4 13.5C-.6 13.8 2.4 12.4 3.6 9.6C3.4 7.4 3.8 5.4 5 3.6L5.4-1Z" fill="{W["hair"]}"/>'
                 f'<ellipse cx="4.6" cy="4.4" rx="2" ry="3.1" fill="{W["skin"]}"/>'
                 f'<path d="M-13 .6C-14.4-8.6-8.4-15.4-.4-15.4C7-15.4 12.4-10.6 13.2-2.4Z" fill="{W["cap"]}"/>'
                 f'<path d="M-13 .6C-14-5-12.4-10-8.6-13C-9.6-8.6-9.4-3.6-8 .1Z" fill="{W["cap_shade"]}" fill-opacity=".7"/>'
                 f'<path d="M12.2-3.8C16-5 21-4 23.6-.6C20-1.4 16-1.6 12.8-1.6Z" fill="{W["cap"]}"/></g>')
    return neck + skull + collar

def club(P):
    """클럽: 샤프트, 손 아래로 내려오는 검은 그립, 아이언 머리."""
    W = WEAR
    hands, ch = mid(P["lw"], P["rw"]), P["club"]
    cu = unit(hands, ch)
    g0, g1 = (hands[0] - cu[0] * 9, hands[1] - cu[1] * 9), (hands[0] + cu[0] * 13, hands[1] + cu[1] * 13)
    ang = math.degrees(math.atan2(cu[1], cu[0]))
    return (f'<path d="M{f(hands[0])} {f(hands[1])}L{f(ch[0])} {f(ch[1])}" stroke="{W["shaft"]}" stroke-width="1.7" stroke-linecap="round"/>'
            f'<path d="M{f(g0[0])} {f(g0[1])}L{f(g1[0])} {f(g1[1])}" stroke="{W["grip"]}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<g transform="translate({f(ch[0])} {f(ch[1])}) rotate({f(ang - 62)})"><path d="M-3.2-5.6L-.6-6.4L1.6-.6C5-.4 8 1.2 8.6 4.2L-.6 4.2C-2.4 4.2-2.8 2-3.2-5.6Z" fill="{W["clubhead"]}"/>'
            f'<path d="M.4 2.2H6.6" stroke="{W["face"]}" stroke-width="1" stroke-linecap="round"/></g>')

def hands(P):
    """그립을 쥔 두 손: 위쪽에 흰 장갑 낀 왼손, 그 아래 오른손이 겹친다."""
    W = WEAR
    h, ch = mid(P["lw"], P["rw"]), P["club"]
    cu = unit(h, ch)
    ang = math.degrees(math.atan2(cu[1], cu[0]))
    return (f'<g transform="translate({f(h[0])} {f(h[1])}) rotate({f(ang)})">'
            f'<rect x="-8.5" y="-5.4" width="10.5" height="10.8" rx="4.8" fill="{W["glove"]}"/>'
            f'<path d="M-2.5-5V5" stroke="{W["cap_shade"]}" stroke-width="1"/>'
            f'<rect x="-.5" y="-5.2" width="10.2" height="10.4" rx="4.8" fill="{W["skin"]}"/>'
            f'<path d="M1.2-5C3.4-6.6 6.6-6 7.6-4" fill="none" stroke="{W["skin_far"]}" stroke-width="1" stroke-linecap="round"/></g>')

def figure(pose):
    p0 = POSES[pose]
    P = {k: p0[k] for k in POINTS}
    part = dict(larm=lambda: arm(P, "l", p0["order"].index("larm") > p0["order"].index("torso")),
                rarm=lambda: arm(P, "r", p0["order"].index("rarm") > p0["order"].index("torso")),
                lleg=lambda: leg(P, "l", False, p0["feet"][0]), rleg=lambda: leg(P, "r", True, p0["feet"][1]),
                pelvis=lambda: pelvis(P, p0), torso=lambda: torso(P, p0), head=lambda: head(P, p0), club=lambda: club(P), hands=lambda: hands(P))
    g = mid(P["la"], P["ra"])
    shadow = (f'<ellipse cx="{f(g[0] + 4)}" cy="{f(g[1] + 12)}" rx="38" ry="6.4" fill="#000" fill-opacity=".2"/>'
              f'<ellipse cx="{f(g[0] + 5)}" cy="{f(g[1] + 12)}" rx="25" ry="4.2" fill="#000" fill-opacity=".22"/>')
    return shadow, "".join(part[name]() for name in p0["order"])

FIG = {name: figure(name) for name in POSES}

def golfer(pose, tx, ty, s, shadow=True):
    sh, body = FIG[pose]
    return f'<g transform="translate({f(tx)} {f(ty)}) scale({f(s) if s >= 1 else round(s, 3)})">{sh if shadow else ""}{body}</g>'

def arc_d(J, A, B, r):
    """J 에서 A 쪽과 B 쪽 사이의 작은 호."""
    a1, a2 = math.atan2(A[1] - J[1], A[0] - J[0]), math.atan2(B[1] - J[1], B[0] - J[0])
    d = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    s1 = (J[0] + r * math.cos(a1), J[1] + r * math.sin(a1))
    s2 = (J[0] + r * math.cos(a1 + d), J[1] + r * math.sin(a1 + d))
    return f'M{f(s1[0])} {f(s1[1])}A{f(r)} {f(r)} 0 0 {1 if d > 0 else 0} {f(s2[0])} {f(s2[1])}'

def overlay(pose, tx, ty, s, k):
    """앱의 PoseOverlay 처럼 관절 위 그림: 노란 점선 척추 안내선, 흰 뼈 선(검은 테두리), 노란 각도 호, 점(왼쪽 주황 동그라미, 오른쪽 청록 네모).
    k 는 선과 점의 크기 배율(1 이면 앱의 포인트 크기). 고관절 호는 새 정의대로 엉덩이 점에서 척추 방향과 허벅지 사이
    (고관절마다 척추 방향 점선을 더하면 엉덩이 둘레가 뭉쳐 보여, 그 점선은 각도 장의 확대 원에만 둔다)."""
    P = placed(pose, tx, ty, s)
    S, H = mid(P["ls"], P["rs"]), mid(P["lh"], P["rh"])
    torso = math.dist(S, H)
    sr = min(max(torso * .2, 14 * k), 24 * k)
    guide = sr + 16 * k
    sp = unit(H, S)
    r = min(14 * k, min(math.dist(P["lh"], P["lk"]), math.dist(P["lk"], P["la"])) * .4)
    hr = min(r, math.dist(P["lh"], P["rh"]) * .9 + 6 * k)
    guides = f'M{f(H[0])} {f(H[1])}V{f(H[1] - guide)}M{f(H[0])} {f(H[1])}L{f(H[0] + sp[0] * guide)} {f(H[1] + sp[1] * guide)}'
    dash = f'stroke-dasharray="{f(4 * k)} {f(3 * k)}"'
    arcs = (arc_d(H, (H[0], H[1] - 1), S, sr)
            + "".join(arc_d(P[h], (P[h][0] + sp[0], P[h][1] + sp[1]), P[kn], hr) for h, kn in (("lh", "lk"), ("rh", "rk")))
            + "".join(arc_d(P[j], P[a], P[b], r) for a, j, b in BENDS))
    bones = "".join(f'M{f(P[a][0])} {f(P[a][1])}L{f(P[b][0])} {f(P[b][1])}' for a, b in BONES)
    jr = 4 * k
    dots = "".join(
        f'<circle cx="{f(P[j][0])}" cy="{f(P[j][1])}" r="{f(jr)}" fill="{C["left"]}" stroke="#000" stroke-width="{f(k)}"/>' if j[0] == "l" else
        f'<rect x="{f(P[j][0] - jr)}" y="{f(P[j][1] - jr)}" width="{f(2 * jr)}" height="{f(2 * jr)}" fill="{C["right"]}" stroke="#000" stroke-width="{f(k)}"/>'
        for j in JOINTS)
    return (f'<g fill="none" stroke-linecap="round">'
            f'<path d="{guides}" stroke="#000" stroke-width="{f(4 * k)}" {dash}/><path d="{guides}" stroke="{C["angle"]}" stroke-width="{f(2 * k)}" {dash}/>'
            f'<path d="{bones}" stroke="#000" stroke-width="{f(4.5 * k)}"/><path d="{bones}" stroke="{C["bone"]}" stroke-width="{f(2.5 * k)}"/>'
            f'<path d="{arcs}" stroke="#000" stroke-width="{f(4 * k)}"/><path d="{arcs}" stroke="{C["angle"]}" stroke-width="{f(2 * k)}"/></g>{dots}')

def ball(x, y, r):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#fff"/><circle cx="{f(x + r * .25)}" cy="{f(y + r * .3)}" r="{f(r * .7)}" fill="#D7DBD8" fill-opacity=".55"/>'

def tee(x, y, s):
    """고무 티(공이 놓이는 자리)."""
    return f'<rect x="{f(x - 1.6 * s)}" y="{f(y - 5 * s)}" width="{f(3.2 * s)}" height="{f(6 * s)}" rx="{f(1 * s)}" fill="#111"/><ellipse cx="{f(x)}" cy="{f(y + 1 * s)}" rx="{f(4 * s)}" ry="{f(1.3 * s)}" fill="#111"/>'

# 연습장 배경 두 가지: "night" 는 세 단계 그림의 어두운 밤 연습장, "footage" 는 기기 화면 속 카메라 영상(앱처럼 밝다)
BACKDROP = {
    "night": dict(sky=("#0A110D", "#12241A"), post="#2A3A30", trees="#0F1E15", ground=("#2A6E45", "#1B5631"), stripe="#205F39",
                  green="#3B8A57", mat="#3E4442", strip=("#2F7D47", "#3A9152"), vignette=.38, lights=True),
    "footage": dict(sky=("#1D2B24", "#24382B"), post="#3A4A40", trees="#22382B", ground=("#3E8F5C", "#2F7E4C"), stripe="#2A7446",
                    green="#56A673", mat="#5B605D", strip=("#2E8A4E", "#3BA05E"), vignette=.12, lights=False),
}

def backdrop(uid, w, h, kind, horizon, vx, mat):
    """연습장: 그물 친 하늘, 먼 나무 줄, 원근 줄무늬 잔디와 흩어진 공, 목표 그린, 앞쪽 타석 매트와 타격 띠, 가장자리 어둡게.
    mat = (윗변 왼쪽 x, 윗변 오른쪽 x, 윗변 y, 아랫변 왼쪽 x, 아랫변 오른쪽 x). 타격 띠는 매트 오른쪽 30%."""
    B, k = BACKDROP[kind], h / 220
    rnd = random.Random(7)  # 빌드할 때마다 같은 그림
    defs = (f'<defs><linearGradient id="{uid}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{B["sky"][0]}"/><stop offset="1" stop-color="{B["sky"][1]}"/></linearGradient>'
            f'<linearGradient id="{uid}-turf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{B["ground"][0]}"/><stop offset="1" stop-color="{B["ground"][1]}"/></linearGradient>'
            f'<pattern id="{uid}-net" width="{f(6 * k)}" height="{f(6 * k)}" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V{f(6 * k)}" stroke="#fff" stroke-opacity=".05" stroke-width="{f(.8 * k)}"/></pattern>'
            f'<radialGradient id="{uid}-glow"><stop offset="0" stop-color="#FFF6D8" stop-opacity=".22"/><stop offset="1" stop-color="#FFF6D8" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{uid}-vig" cx=".5" cy=".45" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="{B["vignette"]}"/></radialGradient></defs>')
    o = [defs, f'<rect width="{w}" height="{f(horizon)}" fill="url(#{uid}-sky)"/><rect width="{w}" height="{f(horizon)}" fill="url(#{uid}-net)"/>']
    # 그물 기둥: 소실점에 가까울수록 간격이 좁다
    for t in (-1.6, -.75, .55, 1.25, 2.1):
        x = vx + t * w * .32
        o.append(f'<path d="M{f(x)} {f(horizon * .05)}V{f(horizon)}" stroke="{B["post"]}" stroke-width="{f(1.5 * k)}"/>')
    if B["lights"]:
        for x in (w * .22, w * .55, w * .86):
            o.append(f'<circle cx="{f(x)}" cy="{f(horizon * .26)}" r="{f(22 * k)}" fill="url(#{uid}-glow)"/><circle cx="{f(x)}" cy="{f(horizon * .26)}" r="{f(1.6 * k)}" fill="#FFF6D8"/>')
    trees = f'M0 {f(horizon)}' + "".join(f'Q{f(x + 9 * k)} {f(horizon - (8 + rnd.random() * 6) * k)} {f(x + 18 * k)} {f(horizon - 6 * k * rnd.random())}' for x in [i * 18 * k for i in range(int(w / (18 * k)) + 2)]) + f'V{f(horizon)}Z'
    o.append(f'<path d="{trees}" fill="{B["trees"]}"/>')
    o.append(f'<rect y="{f(horizon)}" width="{w}" height="{f(h - horizon)}" fill="url(#{uid}-turf)"/>')
    band = w * .16
    for i in range(-12, 14, 2):  # 소실점으로 모이는 줄무늬
        x0, x1 = vx + i * band, vx + (i + 1) * band
        o.append(f'<path d="M{f(vx + (x0 - vx) * .3)} {f(horizon)}L{f(vx + (x1 - vx) * .3)} {f(horizon)}L{f(x1)} {f(h)}L{f(x0)} {f(h)}Z" fill="{B["stripe"]}" fill-opacity=".4"/>')
    for _ in range(40):  # 흩어진 공: 멀수록 작고 촘촘하다
        d = rnd.random() ** 1.6
        y = horizon + 2 * k + d * (min(mat[2], h) - horizon - 6 * k)
        o.append(f'<circle cx="{f(rnd.random() * w)}" cy="{f(y)}" r="{f((.5 + d * .8) * k)}" fill="#fff" fill-opacity="{f(.5 + rnd.random() * .35)}"/>')
    for gx, gy, gr in ((vx - w * .2, horizon + 8 * k, 12), (vx + w * .18, horizon + 20 * k, 17)):  # 목표 그린과 깃발
        o.append(f'<ellipse cx="{f(gx)}" cy="{f(gy)}" rx="{f(gr * k)}" ry="{f(gr * .2 * k)}" fill="{B["green"]}"/>'
                 f'<path d="M{f(gx)} {f(gy)}v{f(-gr * .45 * k)}" stroke="#fff" stroke-opacity=".6" stroke-width="{f(.7 * k)}"/><path d="M{f(gx)} {f(gy - gr * .45 * k)}l{f(3 * k)} {f(1.2 * k)}l{f(-3 * k)} {f(1.2 * k)}z" fill="#fff" fill-opacity=".7"/>')
    tl, tr, ty, bl, br = mat
    o.append(f'<path d="M{f(tl)} {f(ty)}L{f(tr)} {f(ty)}L{f(br)} {f(h)}L{f(bl)} {f(h)}Z" fill="{B["mat"]}"/>')
    for t in (.33, .66):  # 매트 타일 선
        o.append(f'<path d="M{f(tl + (tr - tl) * t)} {f(ty)}L{f(bl + (br - bl) * t)} {f(h)}" stroke="#fff" stroke-opacity=".06" stroke-width="{f(k)}"/>')
    o.append(f'<path d="M{f(along((tl, ty), (bl, h), .5)[0])} {f((ty + h) / 2)}H{f(along((tr, ty), (br, h), .5)[0])}" stroke="#fff" stroke-opacity=".06" stroke-width="{f(k)}"/>')
    n = 6  # 타격 띠: 매트 오른쪽 30%의 초록 줄무늬
    for i in range(n):
        a0, a1 = .7 + .3 * i / n, .7 + .3 * (i + 1) / n
        o.append(f'<path d="M{f(tl + (tr - tl) * a0)} {f(ty)}L{f(tl + (tr - tl) * a1)} {f(ty)}L{f(bl + (br - bl) * a1)} {f(h)}L{f(bl + (br - bl) * a0)} {f(h)}Z" fill="{B["strip"][i % 2]}"/>')
    return "".join(o)

def vignette(uid, w, h):
    return f'<rect width="{w}" height="{h}" fill="url(#{uid}-vig)"/>'

def svg(vb, body, label_text="", cls="scene"):
    aria = f'role="img" aria-label="{e(label_text)}"' if label_text else 'aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="{vb}" {aria} xmlns="http://www.w3.org/2000/svg">{body}</svg>'

def phone_body(uid, x, y, w, h, screen):
    """화면이 보는 사람 쪽을 보는 폰: 금속 테두리, 검은 화면 테두리, 둥글게 자른 화면, 화면 위 반사광, 옆 버튼.
    screen 은 (w-2b)×(h-2b) 화면의 SVG 내용(b 는 화면 테두리)."""
    r, b = w * .18, max(2.5, w * .055)
    sw, sh = w - 2 * b, h - 2 * b
    return (f'<defs><linearGradient id="{uid}-rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8A918D"/><stop offset="1" stop-color="#3A403C"/></linearGradient>'
            f'<clipPath id="{uid}-scr"><rect x="{f(x + b)}" y="{f(y + b)}" width="{f(sw)}" height="{f(sh)}" rx="{f(r - b)}"/></clipPath>'
            f'<linearGradient id="{uid}-glare" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
            f'<rect x="{f(x - 1.4)}" y="{f(y + h * .2)}" width="2" height="{f(h * .08)}" rx="1" fill="#2A2E2C"/><rect x="{f(x - 1.4)}" y="{f(y + h * .31)}" width="2" height="{f(h * .08)}" rx="1" fill="#2A2E2C"/>'
            f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(r)}" fill="#1C1F1E" stroke="url(#{uid}-rim)" stroke-width="2"/>'
            f'<g clip-path="url(#{uid}-scr)"><svg x="{f(x + b)}" y="{f(y + b)}" width="{f(sw)}" height="{f(sh)}" viewBox="0 0 {f(sw)} {f(sh)}">{screen}</svg>'
            f'<rect x="{f(x + b)}" y="{f(y + b)}" width="{f(sw)}" height="{f(sh)}" fill="url(#{uid}-glare)"/></g>')

def tripod(cx, top, ground):
    """삼각대: 볼헤드, 가운데 기둥, 다리 셋(앞다리는 짧고 굵게). ground 가 그림 아래보다 크면 다리가 그림 밖으로 잘려 가까운 물건으로 읽힌다."""
    head = top + 7
    return (f'<path d="M{f(cx)} {f(head)}L{f(cx - 34)} {f(ground)}M{f(cx)} {f(head)}L{f(cx + 30)} {f(ground)}" stroke="#2B302E" stroke-width="2.6" stroke-linecap="round"/>'
            f'<path d="M{f(cx)} {f(head)}L{f(cx + 5)} {f(ground + 12)}" stroke="#3A403D" stroke-width="3.6" stroke-linecap="round"/>'
            f'<rect x="{f(cx - 3)}" y="{f(top)}" width="6" height="10" rx="2" fill="#1A1D1C"/>'
            f'<circle cx="{f(cx)}" cy="{f(top + 2)}" r="5" fill="#3A403D"/><circle cx="{f(cx - 1.4)}" cy="{f(top + .6)}" r="2" fill="#5A615D"/>')

def footage_mat(gx, gy, gs):
    """영상 속 타석 매트: 골퍼 발밑에서 앞으로 넓어진다."""
    return (gx + 30 * gs, gx + 230 * gs, gy + 228 * gs, gx - 40 * gs, gx + 290 * gs)

def footage_view(uid, w, h, pose, gx, gy, gs, bones=False, k=1.0, ball_at=True):
    """기기 화면 속 카메라 영상 칸(w×h): 밝은 연습장 위 골퍼. bones 면 앱처럼 관절 위 그림을 얹는다(k 는 선 크기)."""
    body = backdrop(uid, w, h, "footage", h * .42, w * .62, footage_mat(gx, gy, gs))
    if ball_at and pose != "finish":
        body += tee(gx + BALL[0] * gs, gy + (BALL[1] + 4) * gs, gs) + ball(gx + BALL[0] * gs, gy + BALL[1] * gs, 3.2 * gs)
    body += golfer(pose, gx, gy, gs)
    if bones:
        body += overlay(pose, gx, gy, gs, k)
    return body + vignette(uid, w, h)

def place(x, y, w, h, content):
    return f'<svg x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" viewBox="0 0 {f(w)} {f(h)}">{content}</svg>'

def scene_stand(text):
    """1단계 "폰을 세워요": 폰 자리(골퍼의 오른쪽 어깨 뒤)에 서서 본 모습. 앞쪽 왼편 삼각대 위 폰과 화면에 들어오는 범위(흐린 쐐기),
    그 너머에 어드레스한 골퍼, 골퍼와 공을 감싸는 초록 액자 모서리(몸 전체와 공이 화면에 들어오게)."""
    W, H, u = 320, 220, "st"
    gx, gy, gs = 150, 30, .62
    px, py, pw, ph = 28, 70, 58, 124
    head_top = (gx + 121 * gs, gy + 70 * gs)
    bl = (gx + BALL[0] * gs, gy + BALL[1] * gs)
    b = max(2.5, pw * .055)
    screen = footage_view("st-s", pw - 2 * b, ph - 2 * b, "address", -13, 20, .28)
    corners = "".join(f'M{x0 + dx * 10} {y0}H{x0}V{y0 + dy * 10}' for x0, y0, dx, dy in ((140, 60, 1, 1), (288, 60, -1, 1), (140, 206, 1, -1), (288, 206, -1, -1)))
    body = (backdrop(u, W, H, "night", 92, 210, (148, 304, 168, 110, 344))
            + tee(bl[0], bl[1] + 3, gs) + ball(bl[0], bl[1], 2.8) + golfer("address", gx, gy, gs)
            + f'<defs><linearGradient id="{u}-cone" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity=".02"/></linearGradient></defs>'
            + f'<path d="M86 84L{f(head_top[0] + 8)} {f(head_top[1] - 6)}L{f(bl[0] + 18)} {f(bl[1] + 16)}L86 {py + ph - 16}Z" fill="url(#{u}-cone)"/>'
            + f'<path d="M86 84L{f(head_top[0] + 8)} {f(head_top[1] - 6)}M86 {py + ph - 16}L{f(bl[0] + 18)} {f(bl[1] + 16)}" stroke="#fff" stroke-opacity=".22" stroke-width="1"/>'
            + f'<path d="{corners}" fill="none" stroke="{C["accent"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
            + vignette(u, W, H)
            + tripod(px + pw / 2, py + ph, H + 18) + f'<rect x="{px - 3}" y="{f(py + ph * .45)}" width="{pw + 6}" height="10" rx="3" fill="#151817"/>'
            + phone_body(u, px, py, pw, ph, screen))
    return svg(f"0 0 {W} {H}", body, text)

def scene_catch(text, uid="ca"):
    """2단계 "평소처럼 공을 쳐요": 스윙을 마친 골퍼(뒤에서), 공이 떠난 빈 티와 소실점 쪽으로 오르는 공,
    아래에 떠 있는 시간 띠에서 공을 친 구간만 초록으로 남긴 모습. 앱은 임팩트 직전에 있던 공이 직후 사라졌는지로 공을 친 스윙을 가린다."""
    W, H, u = 320, 220, uid
    gx, gy, gs = 70, 0, .70
    tx, ty = gx + BALL[0] * gs, gy + (BALL[1] + 2) * gs  # 빈 티(193, 178)
    fx, fy = 228, 62
    flight = (f'<path d="M{f(tx)} {f(ty - 6)}Q{f(tx + 10)} {f(ty - 90)} {fx} {fy + 3}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.6" stroke-dasharray="3 6" stroke-linecap="round"/>'
              + ball(fx, fy, 1.4))
    dust = "".join(f'<path d="M{f(tx + dx)} {f(ty - 7)}l{f(dx * .6)} -3" stroke="#fff" stroke-opacity=".5" stroke-width="1" stroke-linecap="round"/>' for dx in (-3, 0, 3))
    ticks = "".join(f'M{x} 193v12' for x in range(28, 300, 8))
    bar = (f'<defs><filter id="{u}-lift" x="-10%" y="-60%" width="120%" height="220%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#000" flood-opacity=".5"/></filter>'
           f'<filter id="{u}-shine" x="-30%" y="-80%" width="160%" height="260%"><feGaussianBlur stdDeviation="3"/></filter></defs>'
           f'<rect x="16" y="188" width="288" height="22" rx="11" fill="#080C0A" fill-opacity=".78" stroke="#fff" stroke-opacity=".08" filter="url(#{u}-lift)"/>'
           f'<path d="{ticks}" stroke="#fff" stroke-opacity=".18" stroke-width="1"/>'
           f'<rect x="168" y="191" width="58" height="16" rx="6" fill="{C["accent"]}" fill-opacity=".5" filter="url(#{u}-shine)"/>'
           f'<rect x="168" y="191" width="58" height="16" rx="6" fill="{C["accent"]}"/>'
           f'<path d="M{f(tx - 5)} 181h10l-5 6z" fill="#fff"/>')
    body = (backdrop(u, W, H, "night", 92, 210, (96, 266, 160, 40, 330)) + tee(tx, ty, gs) + dust + golfer("finish", gx, gy, gs)
            + flight + vignette(u, W, H) + bar)
    return svg(f"0 0 {W} {H}", body, text)

def text_width(t, size):
    """글 너비 추정(굵은 글 기준): 한글, 한자, 가나는 1em, 나머지는 0.64em."""
    return sum(size * (1.0 if ord(ch) > 0x2E80 else .64) for ch in t)

def fit(t, size, room):
    """자리보다 길면 글자 크기를 70%까지 줄인다."""
    return max(size * .7, min(size, size * room / max(1, text_width(t, size))))

def label(x, y, t, size, room, anchor="start", weight=600, op="1"):
    """그림 속 앱 글 한 줄: 자리(room)보다 길면 줄인다. y 는 글 가운데."""
    fs = fit(t, size, room)
    # 70%까지 줄여도 자리보다 길 것 같으면 글 길이를 자리에 맞춘다(그림 밖으로 나가지 않게)
    squeeze = f' textLength="{f(room)}" lengthAdjust="spacingAndGlyphs"' if text_width(t, fs) > room * 1.02 else ""
    return f'<text x="{f(x)}" y="{f(y + fs * .36)}" font-size="{f(fs)}" font-weight="{weight}" fill="#fff" fill-opacity="{op}" text-anchor="{anchor}"{squeeze}>{e(t)}</text>'

def angle_panel(x, y, w, rows_h, fs, pad, names):
    """앱의 각도 판: 일곱 줄마다 왼쪽에 각도 이름(앱 문구), 오른쪽에 숫자."""
    o = []
    vw = text_width("000°", fs) * .95
    for i, (n, v) in enumerate(zip(names, ANGLES)):
        cy = y + pad + rows_h * (i + .5)
        o.append(label(x + pad, cy, n, fs * .72, w - 2 * pad - vw - 4, weight=500, op=".8")
                 + f'<text x="{f(x + w - pad)}" y="{f(cy + fs * .36)}" font-size="{f(fs)}" font-weight="600" fill="#fff" text-anchor="end">{v}°</text>')
    return "".join(o)

LOOP = '<path d="M17 2l3 3-3 3"/><path d="M4 11V9a4 4 0 0 1 4-4h12"/><path d="M7 22l-3-3 3-3"/><path d="M20 13v2a4 4 0 0 1-4 4H4"/>'
SLIDERS = '<path d="M4 7h10M18 7h2M4 12h4M12 12h8M4 17h12"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="17" r="2"/>'
CAMERA = '<rect x="2" y="6" width="14" height="12" rx="2.5" fill="#fff"/><path d="M16 10.5l6-3.5v10l-6-3.5" fill="#fff"/>'

def icon_at(paths, x, y, size, color="#fff", width=2.2):
    return f'<g transform="translate({f(x)} {f(y)}) scale({f(size / 24)})" fill="none" stroke="{color}" stroke-width="{f(width)}" stroke-linecap="round" stroke-linejoin="round">{paths}</g>'

def pill(x, y, w, h, fill=C["panel"], op="1", stroke=""):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(h / 2)}" fill="{fill}" fill-opacity="{op}"{stroke}/>'

def stub(x, y, w, h=6, op=".55"):
    """3단계의 작은 폰 화면에서 글 대신 쓰는 짧은 막대(그 크기에서는 글이 읽히지 않는다)."""
    return f'<rect x="{f(x)}" y="{f(y - h / 2)}" width="{f(w)}" height="{f(h)}" rx="{f(h / 2)}" fill="#fff" fill-opacity="{op}"/>'

def ring_button(x, y, w, h, t, fs):
    """빈 동그라미와 글이 있는 알약(연습 스윙 기록, 임팩트만 느리게)."""
    cy = y + h / 2
    return (pill(x, y, w, h) + f'<circle cx="{f(x + h * .5)}" cy="{f(cy)}" r="{f(fs * .42)}" fill="none" stroke="#fff" stroke-width="1.6"/>'
            + label(x + h * .5 + fs * .8, cy, t, fs, w - h * .5 - fs * 1.3))

def check_chip(x, y, h, t, fs):
    """켜진 칩(관절, 각도): 초록 바탕에 초록 체크와 초록 글. 너비는 글에서 정하고 돌려준다."""
    cy = y + h / 2
    w = h * .9 + text_width(t, fs) + fs * .9
    return (pill(x, y, w, h, C["accent"], ".24") + f'<circle cx="{f(x + h * .45)}" cy="{f(cy)}" r="{f(fs * .5)}" fill="{C["accent"]}"/>'
            + f'<path d="M{f(x + h * .45 - fs * .22)} {f(cy)}l{f(fs * .16)} {f(fs * .16)}l{f(fs * .3)} {f(-fs * .3)}" stroke="#000" stroke-width="{f(fs * .13)}" fill="none" stroke-linecap="round"/>'
            + f'<text x="{f(x + h * .9)}" y="{f(cy + fs * .36)}" font-size="{f(fs)}" font-weight="600" fill="{C["accent"]}">{e(t)}</text>'), w

def transport(x, cy, size, gap):
    """앞으로, 재생(초록), 뒤로 아이콘."""
    s = size
    back = f'<path d="M{f(x + s * .55)} {f(cy - s * .4)}L{f(x)} {f(cy)}L{f(x + s * .55)} {f(cy + s * .4)}Z" fill="#fff"/><rect x="{f(x + s * .62)}" y="{f(cy - s * .4)}" width="{f(s * .16)}" height="{f(s * .8)}" fill="#fff"/>'
    px = x + gap
    play = f'<path d="M{f(px)} {f(cy - s * .5)}L{f(px + s * .85)} {f(cy)}L{f(px)} {f(cy + s * .5)}Z" fill="{C["accent"]}"/>'
    fx = x + gap * 2
    fwd = f'<rect x="{f(fx)}" y="{f(cy - s * .4)}" width="{f(s * .16)}" height="{f(s * .8)}" fill="#fff"/><path d="M{f(fx + s * .23)} {f(cy - s * .4)}L{f(fx + s * .78)} {f(cy)}L{f(fx + s * .23)} {f(cy + s * .4)}Z" fill="#fff"/>'
    return back + play + fwd

def scrubber(x0, x1, cy, knob, tri, k):
    """재생 막대: 지나간 쪽은 흰색, 남은 쪽은 흐리게, 흰 손잡이, 그 위 흰 임팩트 세모(앱 디자인 시스템 4-18: 세모는 흰색, 노랑은 각도 색)."""
    return (f'<rect x="{f(x0)}" y="{f(cy - 1.5 * k)}" width="{f(x1 - x0)}" height="{f(3 * k)}" rx="{f(1.5 * k)}" fill="#fff" fill-opacity=".3"/>'
            f'<rect x="{f(x0)}" y="{f(cy - 1.5 * k)}" width="{f(knob - x0)}" height="{f(3 * k)}" rx="{f(1.5 * k)}" fill="#fff"/>'
            f'<path d="M{f(tri - 5 * k)} {f(cy - 13 * k)}h{f(10 * k)}l{f(-5 * k)} {f(6 * k)}z" fill="#fff"/>'
            f'<circle cx="{f(knob)}" cy="{f(cy)}" r="{f(8 * k)}" fill="#fff"/>')

def live_window(uid, x, y, w, h, t, fs, pose="address"):
    """실시간 작은 창: 흰 테두리 안의 카메라 영상(관절 선 없음)과 "실시간" 알약."""
    gs = h / 330
    inner = footage_view(uid, w, h, pose, w * .42 - 105 * gs, h * .11, gs)
    lfs = fit(t, fs, w - fs * 2)
    lw = text_width(t, lfs) + fs * 1.1
    return (f'<defs><clipPath id="{uid}-c"><rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(fs * .8)}"/></clipPath></defs>'
            f'<g clip-path="url(#{uid}-c)">{place(x, y, w, h, inner)}</g>'
            f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(fs * .8)}" fill="none" stroke="#fff" stroke-width="{f(fs * .18)}"/>'
            + pill(x + fs * .4, y + fs * .4, lw, fs * 1.7, "#000", ".6")
            + f'<text x="{f(x + fs * .4 + lw / 2)}" y="{f(y + fs * 1.25 + lfs * .36)}" font-size="{f(lfs)}" font-weight="600" fill="#fff" text-anchor="middle">{e(t)}</text>')

def scene_replay(text):
    """3단계 "돌아보면 바로 재생": 같은 연습장, 앞쪽 삼각대 위 큰 폰(그림 높이의 80%)만 또렷하고 뒤 배경과 골퍼는 흐리다.
    폰 화면은 첫머리 폰 화면과 같은 구도를 줄인 것(골퍼 발이 영상 높이의 85%, 각도 판은 화면 폭의 29%). 이 크기에서는 글 대신 막대."""
    W, H, u = 320, 220, "re"
    px, py, pw, ph = 40, 18, 82, 176
    b = max(2.5, pw * .055)
    sw, sh = pw - 2 * b, ph - 2 * b
    k = sw / 150
    vh = sh * .86
    gs = .62 * vh / 195.5
    vid = footage_view("re-s", sw, vh, "impact", sw * .36 - 113 * gs, .22 * vh - 74.5 * gs, gs, bones=True, k=.42 * k)
    pw2 = sw * .29
    panel = f'<rect x="{f(sw * .68)}" y="{f(sh * .04)}" width="{f(pw2)}" height="{f(sh * .24)}" rx="{f(5 * k)}" fill="{C["panel"]}" fill-opacity=".8"/>'
    rows = "".join(stub(sw * .71, sh * .04 + 6 * k + i * (sh * .24 - 10 * k) / 6.4, pw2 * .45, 2.4 * k, ".5") + stub(sw * .71 + pw2 * .58, sh * .04 + 6 * k + i * (sh * .24 - 10 * k) / 6.4, pw2 * .26, 3 * k, ".95")
                   for i in range(7))
    loop = pill(sw * .05, sh * .04, 20 * k, 12 * k, "#000", ".7") + icon_at(LOOP, sw * .05 + 5 * k, sh * .04 + 1 * k, 10 * k, width=2.8)
    bottom = (f'<rect y="{f(vh)}" width="{f(sw)}" height="{f(sh - vh)}" fill="#000"/>'
              + scrubber(sw * .08, sw * .92, vh - 6 * k, sw * .55, sw * .6, .5 * k)
              + f'<rect x="{f(sw * .06)}" y="{f(sh * .885)}" width="{f(sw * .26)}" height="{f(sh * .07)}" rx="{f(4 * k)}" fill="{C["panel"]}" stroke="{C["accent"]}" stroke-width="{f(1.2 * k)}"/>'
              + f'<rect x="{f(sw * .35)}" y="{f(sh * .885)}" width="{f(sw * .26)}" height="{f(sh * .07)}" rx="{f(4 * k)}" fill="{C["panel"]}"/>'
              + stub(sw * .1, sh * .92, sw * .14, 3 * k, ".8") + stub(sw * .39, sh * .92, sw * .14, 3 * k, ".5"))
    screen = f'<rect width="{f(sw)}" height="{f(sh)}" fill="#000"/>' + vid + panel + rows + loop + bottom
    defs = (f'<defs><filter id="{u}-blur" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="1.4"/></filter>'
            f'<filter id="{u}-lift" x="-30%" y="-20%" width="160%" height="150%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#000" flood-opacity=".45"/></filter></defs>')
    scene = lambda uid: backdrop(uid, W, H, "night", 92, 210, (150, 300, 172, 120, 340))
    # 흐림은 그림 가장자리를 투명하게 만들어 카드 바탕이 비치므로, 흐리지 않은 같은 배경을 아래에 한 번 더 깐다(디자인 검수 2026-11-23)
    body = (defs + scene("re0") + f'<g filter="url(#{u}-blur)">' + scene(u) + golfer("finish", 180, 40, .55) + vignette(u, W, H) + '</g>'
            + tripod(px + pw / 2, py + ph, H + 18) + f'<rect x="{px - 3}" y="{f(py + ph * .5)}" width="{pw + 6}" height="12" rx="3" fill="#151817"/>'
            + f'<g filter="url(#{u}-lift)">' + phone_body(u, px, py, pw, ph, screen) + '</g>')
    return svg(f"0 0 {W} {H}", body, text)

def practice_screen(I, swing_n, live):
    """첫머리 큰 폰: 앱의 폰 연습 화면을 그림으로(393×852, App Store 01_iphone_practice 의 자리). 영상 칸의 임팩트 골퍼와 관절 위 그림,
    오른쪽 위 각도 판, 오른쪽 아래 실시간 작은 창, 아래 재생 막대, 스윙 칩, 켜진 칩, 재생 아이콘. 글은 앱 문구(문구 파일의 screen_ui)."""
    U = I["screen_ui"]
    W, H = 393, 852
    o = [f'<defs><clipPath id="hero-c"><rect width="{W}" height="{H}" rx="55"/></clipPath></defs><g clip-path="url(#hero-c)">',
         f'<rect width="{W}" height="{H}" fill="#000"/>',
         f'<rect x="135" y="11" width="123" height="36" rx="18" fill="#111"/>']
    # 위 줄: 왼쪽에 단독, 오른쪽에 연습 스윙 기록, 촬영 설정 아이콘, 끝내기. 자리가 모자라면 글을 함께 줄인다
    fs = 14
    w_solo = 44 + text_width(U["one_device"], fs)
    w_end = 28 + text_width(U["end"], fs)
    w_keep = 46 + text_width(U["keep_practice"], fs)
    room = 381 - 12 - 8 * 3 - 38
    scale = min(1, (room - 0) / (w_solo + w_end + w_keep))
    w_solo, w_end, w_keep = w_solo * scale, w_end * scale, w_keep * scale
    x_end = 381 - w_end
    x_set = x_end - 8 - 38
    x_keep = x_set - 8 - w_keep
    o.append(pill(12, 57, w_solo, 38) + icon_at(CAMERA, 22, 66, 20, width=1.5) + label(48, 76, U["one_device"], fs, w_solo - 52))
    o.append(ring_button(x_keep, 57, w_keep, 38, U["keep_practice"], fs))
    o.append(pill(x_set, 57, 38, 38) + icon_at(SLIDERS, x_set + 9, 66, 20, width=1.8))
    o.append(pill(x_end, 57, w_end, 38) + label(x_end + w_end / 2, 76, U["end"], fs, w_end - 20, anchor="middle"))
    vx, vy, vw, vh = 21, 98, 351, 625
    o.append(place(vx, vy, vw, vh, footage_view("hero-v", vw, vh, "impact", -52, 146, 1.5, bones=True, k=1.0)))
    # 각도 판
    o.append(f'<rect x="232" y="110" width="130" height="206" rx="12" fill="{C["panel"]}" fill-opacity=".8"/>'
             + label(243, 128, swing_n, 16, 108) + angle_panel(232, 142, 130, 23, 15, 11, U["angle_names"]))
    o.append(live_window("hero-l", 260, 501, 99, 176, live, 12))
    o.append(scrubber(35, 359, 703, 213, 228, 1))
    # 스윙 칩 둘, 켜진 칩 둘(관절, 각도)
    prev = I["screen_swing"].format(n=1)
    x = 12
    for t, on in ((swing_n, True), (prev, False)):
        cw = max(69, text_width(t, 15) + 26)
        stroke = f' stroke="{C["accent"]}" stroke-width="2"' if on else ""
        o.append(f'<rect x="{f(x)}" y="730" width="{f(cw)}" height="44" rx="10" fill="{C["panel"]}"{stroke}/>' + label(x + cw / 2, 752, t, 15, cw - 16, anchor="middle"))
        x += cw + 8
    aw, jw = check_chip(0, 0, 36, U["angles"], 13)[1], check_chip(0, 0, 36, U["joints"], 13)[1]
    ax = 381 - aw
    jx = ax - 8 - jw
    o.append(check_chip(jx, 734, 36, U["joints"], 13)[0] + check_chip(ax, 734, 36, U["angles"], 13)[0])
    o.append(f'<text x="18" y="805" font-size="21" font-weight="500" fill="#fff" font-variant-numeric="tabular-nums">0:02.39</text>' + transport(130, 798, 20, 48))
    o.append(pill(330, 780, 52, 36) + f'<text x="356" y="804" font-size="17" font-weight="600" fill="#fff" text-anchor="middle">½</text>')
    o.append("</g>")
    return svg(f"0 0 {W} {H}", "".join(o), I["hero_alt"], cls="screen")

def pad_screen(I, swing_n, live):
    """두 기기 장의 아이패드(가로, 뷰어): 앱 화면을 그림으로(1194×834, App Store 01_ipad_pair 의 자리). 왼쪽 위 연결 상태와 "스윙 N",
    가운데 세로 영상 칸의 임팩트 골퍼와 관절 위 그림, 오른쪽 띠의 각도 일곱 줄, 이번 연습 스윙 목록, 실시간 작은 창, 촬영 설정, 아래 재생 막대."""
    U = I["screen_ui"]
    W, H = 1194, 834
    o = [f'<defs><clipPath id="pad-c"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs><g clip-path="url(#pad-c)">',
         f'<rect width="{W}" height="{H}" fill="#000"/>']
    cw = 40 + text_width(U["connected"], 15)
    o.append(pill(12, 14, cw, 28) + f'<circle cx="28" cy="28" r="4" fill="{C["live"]}"/>' + label(40, 28, U["connected"], 15, cw - 46, weight=500))
    fs = fit(swing_n, 56, 180)
    o.append(f'<rect x="12" y="54" width="{f(76 + text_width(swing_n, fs) + 20)}" height="80" rx="14" fill="{C["panel"]}" fill-opacity=".8"/>'
             + icon_at(LOOP, 26, 74, 40, width=2.6) + f'<text x="88" y="{f(94 + fs * .36)}" font-size="{f(fs)}" font-weight="700" fill="#fff">{e(swing_n)}</text>')
    o.append(place(295, 0, 430, 763, footage_view("pad-v", 430, 763, "impact", -76, -47, 2.6, bones=True, k=1.15)))
    o.append(ring_button(871, 13, 150, 43, U["keep_practice"], 15))
    o.append(pill(1031, 13, 152, 43) + label(1107, 34.5, U["end"], 16, 130, anchor="middle"))
    o.append(f'<rect x="1031" y="69" width="152" height="211" rx="12" fill="{C["panel"]}"/>' + angle_panel(1031, 69, 152, 27.5, 21, 12, U["angle_names"]))
    o.append(f'<rect x="1031" y="292" width="152" height="124" rx="12" fill="{C["panel"]}"/>' + label(1045, 312, U["this_practice"], 14, 100, weight=500, op=".6")
             + f'<text x="1171" y="317" font-size="15" fill="#fff" fill-opacity=".55" text-anchor="end">5</text>'
             + f'<rect x="1031" y="330" width="152" height="44" fill="{C["accent"]}" fill-opacity=".24"/><rect x="1031" y="330" width="3" height="44" fill="{C["accent"]}"/>')
    prev = I["screen_swing"].format(n=4)
    for y, t in ((352, swing_n), (396, prev)):
        o.append(label(1045, y, t, 22, 124))
    o.append(live_window("pad-l", 1031, 432, 152, 272, live, 13, pose="top"))
    o.append(pill(1031, 715, 152, 45) + icon_at(SLIDERS, 1043, 727, 20, width=1.8) + label(1070, 737.5, U["camera_settings"], 15, 104))
    o.append(ring_button(1031, 772, 152, 43, U["slow_impact"], 14))
    o.append(f'<text x="12" y="802" font-size="22" font-weight="500" fill="#fff" font-variant-numeric="tabular-nums">0:02.66</text>' + transport(112, 794, 22, 52))
    # 켜진 칩 둘은 오른쪽 띠(1031부터)와 겹치지 않게 오른쪽 끝을 1021 에 맞추고, 배속 알약과 재생 막대가 그 왼쪽에 온다
    aw, jw = check_chip(0, 0, 44, U["angles"], 15)[1], check_chip(0, 0, 44, U["joints"], 15)[1]
    ax = 1021 - aw
    jx = ax - 10 - jw
    hx = jx - 11 - 73
    end = hx - 17
    o.append(scrubber(250, end, 794, 250 + (end - 250) * .53, 250 + (end - 250) * .59, 1))
    o.append(pill(hx, 772, 73, 44) + f'<text x="{f(hx + 36.5)}" y="801" font-size="20" font-weight="600" fill="#fff" text-anchor="middle">½</text>')
    o.append(check_chip(jx, 772, 44, U["joints"], 15)[0] + check_chip(ax, 772, 44, U["angles"], 15)[0])
    o.append("</g>")
    return svg(f"0 0 {W} {H}", "".join(o), cls="screen")

def camera_screen(I):
    """두 기기 장의 폰(카메라): 영상 칸의 백스윙 꼭대기 골퍼(아이패드 실시간 창과 같은 순간)와 위의 연결 알약, 촬영 설정, 끝내기,
    아래 판의 스윙 수 "5" 와 연습 스윙 토글."""
    U = I["screen_ui"]
    W, H = 393, 852
    cw = 40 + text_width(U["connected"], 14)
    ew = 26 + text_width(U["end"], 14)
    o = [f'<defs><clipPath id="cam-c"><rect width="{W}" height="{H}" rx="55"/></clipPath></defs><g clip-path="url(#cam-c)">',
         f'<rect width="{W}" height="{H}" fill="#000"/>',
         place(0, 0, W, 690, footage_view("cam-v", W, 690, "top", -4, 150, 1.7)),
         f'<rect x="135" y="11" width="123" height="36" rx="18" fill="#000"/>',
         pill(14, 64, cw, 34, "#000", ".55") + f'<circle cx="30" cy="81" r="4" fill="{C["live"]}"/>' + label(42, 81, U["connected"], 14, cw - 48, weight=500),
         pill(380 - ew - 8 - 34, 64, 34, 34, "#000", ".55") + icon_at(SLIDERS, 380 - ew - 8 - 26, 72, 18, width=1.9),
         pill(380 - ew, 64, ew, 34, "#000", ".55") + label(380 - ew / 2, 81, U["end"], 14, ew - 16, anchor="middle"),
         f'<rect x="16" y="704" width="361" height="108" rx="14" fill="{C["panel"]}"/>',
         label(32, 740, U["swings"], 14, 220, weight=500, op=".7") + label(32, 784, U["practice_swings"], 14, 260, weight=500, op=".7"),
         f'<text x="361" y="752" font-size="34" font-weight="700" fill="#fff" text-anchor="end">5</text>',
         pill(315, 770, 48, 28, "#3A3A3C") + f'<circle cx="329" cy="784" r="11" fill="#fff"/>',
         "</g>"]
    return svg(f"0 0 {W} {H}", "".join(o), cls="screen")

def angles_scene(I):
    """각도 장: 밝은 연습장 위 임팩트 골퍼를 크게(모자 위가 그림 높이의 약 18%), 앱과 같은 관절 위 그림, 왼쪽 확대 원 안에 두 고관절의
    새 정의(엉덩이 점, 척추 방향 점선, 허벅지 뼈, 그 사이 호)와 두 숫자. 나머지 다섯 값은 옆 목록에 있다. 858×1072 은 예전 사진과 같은 비율."""
    W, H, u = 858, 1072, "ang"
    gx, gy, gs = 0, -130, 4.4
    P = placed("impact", gx, gy, gs)
    body = footage_view(u, W, H, "impact", gx, gy, gs, bones=True, k=2.0)
    S, Hm = mid(P["ls"], P["rs"]), mid(P["lh"], P["rh"])
    zc, zr, zs = (150, 790), 125, 1.75
    zoom_t = f'translate({zc[0]} {zc[1]}) scale({zs}) translate({f(-Hm[0])} {f(-Hm[1])})'
    sp = unit(Hm, S)
    gl = 32
    ns = 'vector-effect="non-scaling-stroke"'
    zl = "".join(f'M{f(P[h][0])} {f(P[h][1])}l{f(sp[0] * gl)} {f(sp[1] * gl)}' for h in ("lh", "rh"))
    thighs = "".join(f'M{f(P[h][0])} {f(P[h][1])}L{f(P[kn][0])} {f(P[kn][1])}' for h, kn in (("lh", "lk"), ("rh", "rk")))
    harcs = "".join(arc_d(P[h], (P[h][0] + sp[0], P[h][1] + sp[1]), P[kn], 19) for h, kn in (("lh", "lk"), ("rh", "rk")))
    jr = 11 / zs
    zdots = (f'<circle cx="{f(P["lh"][0])}" cy="{f(P["lh"][1])}" r="{f(jr)}" fill="{C["left"]}" stroke="#000" stroke-width="2" {ns}/>'
             f'<rect x="{f(P["rh"][0] - jr)}" y="{f(P["rh"][1] - jr)}" width="{f(2 * jr)}" height="{f(2 * jr)}" fill="{C["right"]}" stroke="#000" stroke-width="2" {ns}/>')
    inner = (f'<g transform="{zoom_t}">' + backdrop(u + "-z", W, H, "footage", H * .42, W * .62, footage_mat(gx, gy, gs)) + golfer("impact", gx, gy, gs, shadow=False)
             + f'<rect x="{f(Hm[0] - 80)}" y="{f(Hm[1] - 80)}" width="160" height="160" fill="#000" fill-opacity=".22"/><g fill="none" stroke-linecap="round">'
             + f'<path d="{zl}" stroke="#000" stroke-width="8" stroke-dasharray="10 8" {ns}/><path d="{zl}" stroke="{C["angle"]}" stroke-width="4.5" stroke-dasharray="10 8" {ns}/>'
             + f'<path d="{thighs}" stroke="#000" stroke-width="11" {ns}/><path d="{thighs}" stroke="#fff" stroke-width="6.5" {ns}/>'
             + f'<path d="{harcs}" stroke="#000" stroke-width="9" {ns}/><path d="{harcs}" stroke="{C["angle"]}" stroke-width="5" {ns}/></g>{zdots}</g>')
    def tag(x, y, side, v):
        """확대 원 밖 왼쪽 빈 자리의 값 꼬리표: 목록과 같은 표식과 숫자."""
        mk = 9
        shape = (f'<circle cx="{x + 22}" cy="{y + 25}" r="{mk}" fill="{C["left"]}" stroke="#000" stroke-width="1.5"/>' if side == "left" else
                 f'<rect x="{x + 22 - mk}" y="{y + 25 - mk}" width="{2 * mk}" height="{2 * mk}" rx="2" fill="{C["right"]}" stroke="#000" stroke-width="1.5"/>')
        return (f'<rect x="{x}" y="{y}" width="146" height="50" rx="25" fill="#000" fill-opacity=".75"/>' + shape
                + f'<text x="{x + 128}" y="{y + 37}" font-size="34" font-weight="700" fill="#fff" text-anchor="end" font-variant-numeric="tabular-nums">{v}°</text>')
    ring = (f'<defs><clipPath id="{u}-zc"><circle cx="{zc[0]}" cy="{zc[1]}" r="{zr}"/></clipPath>'
            f'<filter id="{u}-zs" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="#000" flood-opacity=".35"/></filter></defs>'
            f'<path d="M{f(zc[0] + zr * .62)} {f(zc[1] - zr * .78)}L{f(Hm[0] - 50)} {f(Hm[1] + 43)}" stroke="#000" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M{f(zc[0] + zr * .62)} {f(zc[1] - zr * .78)}L{f(Hm[0] - 50)} {f(Hm[1] + 43)}" stroke="#fff" stroke-width="3" stroke-linecap="round"/>'
            f'<circle cx="{f(Hm[0])}" cy="{f(Hm[1])}" r="66" fill="none" stroke="#000" stroke-width="6"/><circle cx="{f(Hm[0])}" cy="{f(Hm[1])}" r="66" fill="none" stroke="#fff" stroke-width="3"/>'
            f'<circle cx="{zc[0]}" cy="{zc[1]}" r="{zr}" fill="#000" filter="url(#{u}-zs)"/>'
            f'<g clip-path="url(#{u}-zc)">{inner}</g>'
            f'<circle cx="{zc[0]}" cy="{zc[1]}" r="{zr}" fill="none" stroke="#fff" stroke-width="4"/>'
            + tag(zc[0] - 118, zc[1] - zr - 64, "left", ANGLES[1]) + tag(zc[0] - 118, zc[1] + zr + 12, "right", ANGLES[2]))
    return svg(f"0 0 {W} {H}", body + ring, I["analysis_alt"], cls="scene photo")

# ── 쪽 ─────────────────────────────────────────────────────────────────
def load(loc):
    spec = importlib.util.spec_from_file_location(loc, os.path.join(HERE, "i18n", loc.replace("-", "_") + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m.S

def icon(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{G[name]}</svg>'

def asset(loc, name):
    """언어별 그림 파일이 있으면 그 주소(쪽 기준). 없으면 영어 판(아직 찍지 못한 언어는 영어 화면으로 임시), 그것도 없으면 None."""
    for folder in (loc, "en"):
        rel = os.path.join("assets", folder, name)
        if os.path.exists(os.path.join(SITE, rel)):
            return rel
    return None

def store(I, logo=True):
    """App Store 단추. STORE 가 없으면(출시 전) 누를 수 없는 '출시 예정' 표시."""
    mark = APPLE if logo else ""
    if STORE:
        return f'<a class="store" href="{STORE}">{mark}{e(I["store"])}</a>'
    return f'<span class="store soon">{mark}{e(I["soon"])}</span>'

def head(S, lang, title, desc, up):
    ic = f'\n<link rel="icon" href="{up}assets/icon.png">' if HAS_ICON else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">{ic}
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
"""

def header(S, loc, page, up):
    langs = []
    for folder, _, name in LOCALES:
        if folder == loc:
            langs.append(f'<span class="cur">{name}</span>')
        else:
            langs.append(f'<a href="{up + ("" if folder == "en" else folder + "/") + page}">{name}</a>')
    logo = f'<img class="appicon" src="{up}assets/icon.png" alt="">' if HAS_ICON else '<div class="mark" aria-hidden="true">S</div>'
    return f"""  <header class="site">
    {logo}<div class="name">{e(S['name'])}</div>
    <nav><a href="index.html">{e(S['nav'][0])}</a><a href="support.html">{e(S['nav'][1])}</a><a href="privacy.html">{e(S['nav'][2])}</a></nav>
  </header>
  <div class="langs">{' '.join(langs)}</div>
"""

def footer(S, extra=""):
    tm = f'<span class="tm">{e(extra)}</span>' if extra else ""
    return f"""  <footer><span>© 2026 Cream</span><a href="support.html">{e(S['nav'][1])}</a><a href="privacy.html">{e(S['nav'][2])}</a>{tm}</footer>
"""

def index(S, loc, lang, up):
    I = S["index"]
    swing_n, live = I["screen_swing"].format(n=2), I["screen_live"]
    hero_vis = f'<div class="hero-shot"><div class="phone">{practice_screen(I, swing_n, live)}</div></div>'
    steps = "\n".join(
        f'      <figure class="step">{fn(alt)}<figcaption><b><span class="n">{i + 1}</span>{e(b)}</b><span>{e(s)}</span></figcaption></figure>'
        for i, (fn, (b, s), alt) in enumerate(zip((scene_stand, scene_catch, scene_replay), I["steps"], I["step_alts"])))
    duo = "\n".join(f'        <li><b>{e(b)}</b><span>{e(s)}</span></li>' for b, s in I["duo_points"])
    angles = "\n".join(f'        <li><i class="dot {side}"></i><b>{e(n)}</b><span class="v">{v}°</span></li>'
                       for side, n, v in zip(SIDES, I["angles"], ANGLES))
    bar = "\n".join(f'        <li><i class="mk {k}"></i><div><b>{e(b)}</b><span>{e(s)}</span></div></li>'
                    for k, (b, s) in zip(("tri", "speed"), I["bar"]))
    shots = [(n, asset(loc, f"shot-{n}.jpg"), cap) for n, cap in zip(SHOTS, I["shots"])]
    shots = [(n, p, cap) for n, p, cap in shots if p]
    shots_html = ""
    if shots:
        figs = "\n".join(f'      <figure><div class="phone"><img src="{up}{p}" alt="{e(b)}" loading="lazy"></div><figcaption>{e(b)}<span>{e(s)}</span></figcaption></figure>'
                         for _, p, (b, s) in shots)
        shots_html = f"""
  <section class="block">
    <span class="kicker">{e(I['k_shots'])}</span>
    <h2>{e(I['h2_shots'])}</h2>
    <div class="shots n{len(shots)}">
{figs}
    </div>
  </section>
"""
    feats = "\n".join(f'      <div class="feat"><div class="ic">{icon(ICONS[i])}</div><b>{e(b)}</b><p>{e(p)}</p></div>'
                      for i, (b, p) in enumerate(I["feats"]))
    cta_icon = f'\n    <img src="{up}assets/icon.png" alt="{e(S["name"])}">' if HAS_ICON else ""
    return head(S, lang, I["title"], I["desc"], up) + '<div class="wrap wide">\n' + header(S, loc, "index.html", up) + f"""
  <section class="hero">
    <div>
      <h1>{I['h1']}</h1>
      <p class="lede">{e(I['lede'])}</p>
      {store(I)}
      <p class="fine">{e(I['fine'])}</p>
    </div>
    {hero_vis}
  </section>

  <section class="block">
    <span class="kicker">{e(I['k1'])}</span>
    <h2>{e(I['h2_1'])}</h2>
    <p>{e(I['p1'])}</p>
    <div class="steps">
{steps}
    </div>
  </section>

  <section class="block duo">
    <span class="kicker">{e(I['k2'])}</span>
    <h2>{e(I['h2_2'])}</h2>
    <p>{e(I['p2'])}</p>
    <figure class="devices" role="img" aria-label="{e(I['duo_alt'])}">
      <div class="pad">{pad_screen(I, I["screen_swing"].format(n=5), live)}</div>
      <div class="phone">{camera_screen(I)}</div>
    </figure>
    <ul class="points">
{duo}
    </ul>
  </section>

  <section class="block split rev">
    <div class="head">
      <span class="kicker">{e(I['k3'])}</span>
      <h2>{e(I['h2_3'])}</h2>
      <p>{e(I['p3'])}</p>
    </div>
    <figure class="art">{angles_scene(I)}<figcaption>{e(I['angle_note'])}</figcaption></figure>
    <div class="rest">
      <ul class="angles">
{angles}
      </ul>
      <ul class="legend">
{bar}
      </ul>
    </div>
  </section>
{shots_html}
  <section class="block">
    <span class="kicker">{e(I['k4'])}</span>
    <h2>{e(I['h2_4'])}</h2>
    <div class="grid">
{feats}
    </div>
  </section>

  <section class="block">
    <div class="privacy-band">
      <div class="ic"><svg viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg></div>
      <div><b>{e(I['priv_b'])}</b><p>{e(I['priv_p'])} <a href="privacy.html">{e(I['priv_link'])}</a></p></div>
    </div>
  </section>

  <section class="cta{'' if HAS_ICON else ' noicon'}">{cta_icon}
    <h2>{e(I['cta'])}</h2>
    {store(I, logo=False)}
  </section>

""" + footer(S, I["tm"]) + """</div>
</body>
</html>
"""

def rich(a):
    """답 하나: 목록이면 글머리표 목록, 아니면 문단. 글은 문구 파일에 쓴 HTML 그대로."""
    return ("<ul>" + "".join(f"<li>{x}</li>" for x in a) + "</ul>") if isinstance(a, list) else f"<p>{a}</p>"

def support(S, loc, lang, up):
    P = S["support"]
    body = []
    for h2, qa in P["sections"]:
        body.append(f"  <h2>{e(h2)}</h2>")
        for q, a in qa:
            body.append(f'  <details class="card"><summary>{e(q)}</summary>\n    {rich(a)}\n  </details>')
    return head(S, lang, P["title"], P["lede"], up) + '<div class="wrap">\n' + header(S, loc, "support.html", up) + f"""
  <h1>{e(P['h1'])}</h1>
  <p class="lede">{e(P['lede'])}</p>

""" + "\n".join(body) + f"""

  <h2>{e(P['contact_h'])}</h2>
  <div class="card">
    <p>{e(P['contact_p'])}</p>
    <p><a class="btn" href="mailto:creamhelp@gmail.com?subject=SwingCatch%20Support">{e(P['contact_btn'])}</a></p>
  </div>

  <h2>{e(P['req_h'])}</h2>
  <p>{e(P['req_p'])}</p>

""" + footer(S) + """</div>
</body>
</html>
"""

def privacy(S, loc, lang, up):
    P = S["privacy"]
    body = "\n\n".join(f"  <h2>{e(h)}</h2>\n  {rich(p)}" for h, p in P["sections"])
    return head(S, lang, P["title"], P["summary"], up) + '<div class="wrap">\n' + header(S, loc, "privacy.html", up) + f"""
  <h1>{e(P['h1'])}</h1>
  <p class="lede">{e(P['effective'])}</p>

  <div class="card"><p><b>{e(P['summary_b'])}</b> {e(P['summary'])}</p></div>

{body}

""" + footer(S) + """</div>
</body>
</html>
"""

if __name__ == "__main__":
    import sys
    only = sys.argv[1:]  # 언어 폴더 이름을 주면 그 언어만 만든다(예: python3 build.py en ko). 없으면 모두.
    made = 0
    for folder, lang, _ in LOCALES:
        if only and folder not in only:
            continue
        S = load(folder)
        out = SITE if folder == "en" else os.path.join(SITE, folder)
        up = "" if folder == "en" else "../"
        os.makedirs(out, exist_ok=True)
        for name, fn in (("index.html", index), ("support.html", support), ("privacy.html", privacy)):
            page = fn(S, folder, lang, up)
            top, body = page.split("<body>", 1)  # 본문의 "Wi-Fi" 가 줄 끝에서 "Wi-" 와 "Fi" 로 갈리지 않게 줄 안 끊김 붙임표(U+2011)로
            open(os.path.join(out, name), "w", encoding="utf-8").write(top + "<body>" + body.replace("Wi-Fi", "Wi\u2011Fi")); made += 1
    print("만든 페이지", made, "(아이콘 있음)" if HAS_ICON else "(아이콘 없음: 글자 네모로 그림)")
