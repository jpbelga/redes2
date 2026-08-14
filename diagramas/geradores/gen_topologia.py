#!/usr/bin/env python3
# Gerador do desenho topologico unico - Etapa 5
# PCS3724 Redes II - Campus Lapa (EEC)
from html import escape

W, H = 1800, 1320

C = {
    "bg":       "#ffffff",
    "ink":      "#0f172a",
    "muted":    "#64748b",
    "faint":    "#94a3b8",
    "grpbg":    "#f8fafc",
    "grpst":    "#cbd5e1",
    "acc_bg":   "#e0f2fe", "acc_st": "#0369a1",
    "lab_bg":   "#fef3c7", "lab_st": "#b45309",
    "dst_bg":   "#dbeafe", "dst_st": "#1d4ed8",
    "cor_bg":   "#ede9fe", "cor_st": "#6d28d9",
    "srv_bg":   "#dcfce7", "srv_st": "#15803d",
    "wan_bg":   "#fee2e2", "wan_st": "#b91c1c",
    "wl_bg":    "#ccfbf1", "wl_st":  "#0f766e",
    "dmz_bg":   "#ffedd5", "dmz_st": "#ea580c",
    # enlaces
    "l_cu":     "#94a3b8",   # 1000BASE-T cobre
    "l_10t":    "#0891b2",   # 10GBASE-T CAT6A
    "l_om4":    "#0284c7",   # 10GBASE-SR OM4
    "l_os2":    "#1d4ed8",   # 10GBASE-LR OS2
    "l_hi":     "#6d28d9",   # 40/100G
    "l_wan":    "#b91c1c",
    "l_dmz":    "#ea580c",
    "l_wl":     "#0f766e",
}
F = "Helvetica, Arial, sans-serif"
s = []
def add(x): s.append(x)

def txt(x, y, t, size=12, fill=C["ink"], anchor="start", weight="normal", ls=None, rot=None):
    e = f' letter-spacing="{ls}"' if ls else ""
    r = f' transform="rotate({rot} {x} {y})"' if rot is not None else ""
    add(f'<text x="{x}" y="{y}" font-family="{F}" font-size="{size}" fill="{fill}" '
        f'text-anchor="{anchor}" font-weight="{weight}"{e}{r}>{escape(t)}</text>')

def htxt(x, y, t, size=12, fill=C["ink"], weight="bold"):
    """Texto com halo branco, para rotulos que cruzam enlaces."""
    w = len(t) * size * 0.52
    add(f'<rect x="{x-6}" y="{y-size+2}" width="{w+12}" height="{size+8}" fill="{C["bg"]}"/>')
    txt(x, y, t, size, fill, weight=weight)

def box(x, y, w, h, fill, stroke, r=7, sw=1.6, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

def line(x1, y1, x2, y2, color, sw=2.4, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
        f'stroke-width="{sw}" stroke-linecap="round"{d}/>')

def poly(pts, color, sw=2.4, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    p = " ".join(f"{a},{b}" for a, b in pts)
    add(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{sw}" '
        f'stroke-linecap="round" stroke-linejoin="round"{d}/>')

def band(x, y, label):
    txt(x, y, label, 12, C["muted"], weight="bold", ls="1.6")

add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add(f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>')

# ---------------------------------------------------------------- cabecalho
txt(30, 44, "Topologia da Rede — Campus Lapa · Escola de Engenharia de Computação", 25, C["ink"], weight="bold")
txt(30, 72, "PCS3724 Redes II · Etapa 5 — projeto físico-lógico da rede local · "
            "468 pontos cabeados · 427 portas ativas · 31 switches", 13, C["muted"])

# ============================================================ CAMADA ACESSO
band(30, 108, "CAMADA DE ACESSO — LOCAIS TÉCNICOS DE ANDAR")

GY, GH = 122, 292
buildings = [
    dict(x=30,   w=400, name="PRÉDIO ADMINISTRATIVO",
         sub="5 andares · 5 locais técnicos · IPv4", tot="110 portas ativas · 120 instaladas",
         rows=[("Andar 1 · térreo · sala de equipamentos do prédio",
                "20 micros · 1 AP · 1 impressora",
                "1 × Switch acesso 24p PoE+ · 1000BASE-T", False),
               ("Andares 2–5 · 20 funcionários/andar",
                "80 micros · 4 APs · 4 impressoras",
                "4 × Switch acesso 24p PoE+ · 1000BASE-T", False)]),
    dict(x=450,  w=440, name="PRÉDIO ACADÊMICO 1 — GRADUAÇÃO",
         sub="Térreo + 6 andares · 7 locais técnicos · IPv4", tot="136 portas ativas · 192 instaladas",
         rows=[("Térreo · Pós-graduação · 5 salas",
                "5 micros · 2 APs · 1 impressora",
                "1 × Switch acesso 16p PoE+ · 1000BASE-T", False),
               ("Andares 1,2,3,5,6 · 20 salas de aula",
                "20 micros · 20 APs · 5 impressoras",
                "5 × Switch acesso 16p PoE+ · 1000BASE-T", False),
               ("Andar 4 · 4 laboratórios de ensino",
                "80 micros · 2 APs · 1 impressora",
                "2 × Switch acesso 48p PoE+ · 1000BASE-T", False)]),
    dict(x=910,  w=440, name="PRÉDIO ACADÊMICO 2 — PESQUISA E EXTENSÃO",
         sub="Térreo + 2 andares · 3 locais técnicos · IPv6 NATIVO",
         hi=True, tot="117 portas ativas · 136 instaladas",
         rows=[("Térreo · 5 salas de aula",
                "5 micros · 5 APs · 1 impressora",
                "1 × Switch acesso 16p PoE+ · 1000BASE-T", False),
               ("1º andar · 5 salas de docentes",
                "15 micros · 5 servidores · 2 APs · 1 impr.",
                "1 × Switch acesso 24p PoE+ · 1000BASE-T", False),
               ("2º andar · 4 LABORATÓRIOS DE PESQUISA",
                "80 pontos · 2 APs · 1 impressora",
                "2 × Switch acesso 48p · 10GBASE-T · CAT 6A", True)]),
    dict(x=1370, w=400, name="BIBLIOTECA",
         sub="Térreo + 1 andar · 2 locais técnicos · IPv4", tot="42 portas ativas · 64 instaladas",
         rows=[("Térreo · Administração + consulta",
                "24 micros · 3 APs · 1 impressora",
                "1 × Switch acesso 48p PoE+ · 1000BASE-T", False),
               ("1º andar · Baias de consulta",
                "10 micros · 3 APs · 1 impressora",
                "1 × Switch acesso 16p PoE+ · 1000BASE-T", False)]),
]

for b in buildings:
    x, w = b["x"], b["w"]
    box(x, GY, w, GH, C["grpbg"], C["lab_st"] if b.get("hi") else C["grpst"],
        sw=2.2 if b.get("hi") else 1.6)
    txt(x + 16, GY + 26, b["name"], 13.5, C["ink"], weight="bold")
    txt(x + 16, GY + 45, b["sub"], 10.5,
        C["lab_st"] if b.get("hi") else C["muted"], weight="bold" if b.get("hi") else "normal")
    ry = GY + 60
    for loc, eps, sw_, hi in b["rows"]:
        box(x + 14, ry, w - 28, 66, C["lab_bg"] if hi else C["acc_bg"],
            C["lab_st"] if hi else C["acc_st"], r=6, sw=1.4)
        txt(x + 26, ry + 19, loc, 11.5, C["ink"], weight="bold")
        txt(x + 26, ry + 36, eps, 10.5, C["muted"])
        txt(x + 26, ry + 55, sw_, 11, C["lab_st"] if hi else C["acc_st"], weight="bold")
        ry += 72
    txt(x + w - 16, GY + GH - 12, b["tot"], 10.5, C["muted"], anchor="end", weight="bold")

# ------------------------------------------------- acesso -> distribuicao
DY = 470
for b in buildings:
    cx = b["x"] + b["w"] / 2
    line(cx, GY + GH, cx, DY, C["l_om4"], 3.0)
# rotulos curtos: cabem na margem livre a esquerda da 1a coluna (x < 215), sem cortar enlace
txt(30, 442, "BACKBONE VERTICAL", 11, C["l_om4"], weight="bold")
txt(30, 457, "13 lances · OM4 12F", 10, C["muted"])
txt(30, 471, "2 fibras ativas · shaft", 10, C["muted"])

# ====================================================== CAMADA DISTRIBUICAO
band(30, 505, "CAMADA DE DISTRIBUIÇÃO — SALA DE EQUIPAMENTOS DO TÉRREO")
DBY, DBH = 518, 68
for b in buildings:
    cx = b["x"] + b["w"] / 2
    box(cx - 155, DBY, 310, DBH, C["dst_bg"], C["dst_st"], r=6)
    txt(cx, DBY + 26, "Switch Distribuição L3 · 24p SFP+", 12, C["dst_st"],
        anchor="middle", weight="bold")
    txt(cx, DBY + 46, "roteamento inter-VLAN (SVI) · 802.1Q · OSPF", 10, C["muted"], anchor="middle")

# ----------------------------------------------- barramento de campus
BUS = 634
cx0 = buildings[0]["x"] + buildings[0]["w"] / 2
cx3 = buildings[3]["x"] + buildings[3]["w"] / 2
for i, b in enumerate(buildings):
    cx = b["x"] + b["w"] / 2
    hi = (i == 2)
    line(cx, DBY + DBH, cx, BUS, C["l_os2"], 4.2 if hi else 3.0)
dists = ["30 m", "40 m", "110 m", "160 m"]
for b, d in zip(buildings, dists):
    cx = b["x"] + b["w"] / 2
    txt(cx + 9, DBY + DBH + 17, d, 10, C["l_os2"], weight="bold")
txt(buildings[2]["x"] + buildings[2]["w"] / 2 + 9, DBY + DBH + 44, "2 × 10G LAG", 9.5,
    C["lab_st"], weight="bold")
line(cx0, BUS, cx3, BUS, C["l_os2"], 4.0)
txt(30, BUS - 30, "BACKBONE DE CAMPUS", 11, C["l_os2"], weight="bold")
txt(30, BUS - 16, "4 rotas subterrâneas", 10, C["muted"])
txt(30, BUS - 2, "em estrela · OS2 12F", 10, C["muted"])

# ============================================================ DATA CENTER
band(30, 676, "CAMADA DE NÚCLEO — PRÉDIO DATA CENTER")
DCY, DCH = 690, 336
box(30, DCY, 1180, DCH, C["grpbg"], C["grpst"])
txt(46, DCY + 24, "PRÉDIO DATA CENTER", 13.5, C["ink"], weight="bold")
txt(46, DCY + 42, "vão livre sem divisórias · piso elevado · infraestrutura virtualizada", 10.5, C["muted"])

# core
CORY = DCY + 56
for i, cxc in enumerate((455, 775)):
    box(cxc - 125, CORY, 250, 62, C["cor_bg"], C["cor_st"], r=6)
    txt(cxc, CORY + 25, f"Core L3 #{i+1} · 24p SFP+", 12, C["cor_st"], anchor="middle", weight="bold")
    txt(cxc, CORY + 44, "VRRP · OSPF · DiffServ", 10, C["muted"], anchor="middle")
line(580, CORY + 31, 650, CORY + 31, C["l_hi"], 3.0)
# bus -> cores
line(455, BUS, 455, CORY, C["l_os2"], 3.4)
line(775, BUS, 775, CORY, C["l_os2"], 3.4)

# spine / leaf / servidores
def dcrow(y, h, title, sub, bg, st, x=330, w=570):
    box(x, y, w, h, bg, st, r=6)
    txt(x + w / 2, y + 22, title, 12, st, anchor="middle", weight="bold")
    txt(x + w / 2, y + 40, sub, 10, C["muted"], anchor="middle")

SPY = CORY + 78
dcrow(SPY, 50, "2 × Spine · 16p 40/100GbE", "malha leaf-spine do Data Center", C["cor_bg"], C["cor_st"])
LFY = SPY + 64
dcrow(LFY, 50, "2 × Leaf · 48p 10GBASE-T / SFP+", "F/UTP CAT 6A blindado até o cluster", C["srv_bg"], C["srv_st"])
SVY = LFY + 64
box(330, SVY, 570, 62, C["srv_bg"], C["srv_st"], r=6)
txt(615, SVY + 21, "14 VMs institucionais · Cluster HPC CPU/GPU (Lab 02)", 11, C["srv_st"],
    anchor="middle", weight="bold")
txt(615, SVY + 39, "Intranet 4 · Adm. escolares 3 · BD 2 · Desenvolvimento 5", 9.5, C["muted"], anchor="middle")
txt(615, SVY + 54, "Edge Cloud Kubernetes (Lab 04) · brokers MQTT/CoAP", 9.5, C["muted"], anchor="middle")
line(455, CORY + 62, 455, SPY, C["l_hi"], 3.0)
line(775, CORY + 62, 775, SPY, C["l_hi"], 3.0)
line(615, SPY + 50, 615, LFY, C["l_hi"], 3.0)
line(615, LFY + 50, 615, SVY, C["l_10t"], 3.0)

# CPD
box(48, CORY, 260, 76, C["acc_bg"], C["acc_st"], r=6)
txt(178, CORY + 22, "CPD · Operação", 12, C["acc_st"], anchor="middle", weight="bold")
txt(178, CORY + 40, "20 micros · 1 AP · 1 impressora", 10, C["muted"], anchor="middle")
txt(178, CORY + 58, "1 × Switch 24p · 1000BASE-T", 10.5, C["acc_st"], anchor="middle", weight="bold")
line(308, CORY + 38, 330, CORY + 38, C["l_cu"], 2.4)

# NFVs
box(920, CORY, 272, 250, C["cor_bg"], C["cor_st"], r=6)
txt(1056, CORY + 22, "NFVs — funções virtualizadas", 11.5, C["cor_st"], anchor="middle", weight="bold")
for i, t in enumerate(["vFirewall / NGFW", "Gateway NAT64 + DNS64", "Controladora Wi-Fi (WLC)",
                       "Controlador SDN (ONOS)", "IDS/IPS out-of-band", "vRouter · vLoad Balancer",
                       "DHCP · DNS · RADIUS"]):
    txt(940, CORY + 48 + i * 27, "▪ " + t, 10.5, C["ink"])
line(900, CORY + 31, 920, CORY + 31, C["l_hi"], 2.4)

# ================================================== WIRELESS / IoT (direita)
JX, JW = 1240, 530
box(JX, DCY, JW, DCH, C["grpbg"], C["wl_st"], sw=1.8)
txt(JX + 16, DCY + 24, "WIRELESS E IoT DO CAMPUS", 13.5, C["ink"], weight="bold")
txt(JX + 16, DCY + 42, "jardins internos ≈ 6.400 m² · cobertura interna · sensores", 10.5, C["muted"])
wl = [("1 × Switch de fibra 16p SFP", "rack dedicado no Data Center", C["acc_bg"], C["acc_st"]),
      ("8 × AP externo 802.11ax", "postes de 4 m · fibra + conversor + PoE · jardins", C["wl_bg"], C["wl_st"]),
      ("45 × AP interno 802.11ax PoE+", "todos os prédios · rádio BT5 integrado (Lab 04)", C["wl_bg"], C["wl_st"]),
      ("Gateways LoRaWAN / NB-IoT", "estações base nos tetos · Fog Computing (Lab 04)", C["wl_bg"], C["wl_st"])]
wy = DCY + 56
for t, sub, bg, st in wl:
    box(JX + 16, wy, JW - 32, 60, bg, st, r=6)
    txt(JX + 30, wy + 24, t, 11.5, st, weight="bold")
    txt(JX + 30, wy + 42, sub, 10, C["muted"])
    wy += 68
# uplink do switch dos jardins: sobe direto para o barramento de campus (sem cruzar a caixa de NFVs)
line(1290, DCY, 1290, BUS, C["l_os2"], 3.0)
txt(1300, DCY - 18, "10G SFP", 10, C["l_os2"], weight="bold")

# ============================================================== BORDA / WAN
band(30, 1058, "BORDA DO CAMPUS E CONEXÃO WAN/MAN — detalhamento na Etapa 6")
BOY, BOH = 1072, 84
box(430, BOY, 420, BOH, C["cor_bg"], C["cor_st"], r=6, sw=2.0)
txt(640, BOY + 25, "3 × Roteador de Borda + NGFW (NFV)", 12.5, C["cor_st"], anchor="middle", weight="bold")
txt(640, BOY + 43, "CE-LAPA-01 + CE-LAPA-02 (VRRP) · RTR-INTL-01 (internacional)", 9.5,
    C["muted"], anchor="middle")
txt(640, BOY + 59, "BGP · DiffServ · NAT/PAT · dual-stack IPv4/IPv6", 9.5, C["muted"], anchor="middle")
txt(640, BOY + 75, "tráfego administrativo e acadêmico comum", 9.5, C["muted"], anchor="middle")
line(620, DCY + DCH, 620, BOY, C["l_hi"], 3.4)
txt(630, DCY + DCH + 26, "2 × 10G", 10, C["l_hi"], weight="bold")

# Science DMZ
box(1180, BOY, 590, BOH, C["dmz_bg"], C["dmz_st"], r=6, sw=2.0, dash="8 5")
txt(1475, BOY + 27, "SCIENCE DMZ — caminho de baixo atraso", 12.5, C["dmz_st"], anchor="middle", weight="bold")
txt(1475, BOY + 46, "sem firewall stateful · ACL sem estado em hardware", 10, C["muted"], anchor="middle")
txt(1475, BOY + 64, "IDS passivo out-of-band · atende à Premissa 2d", 9.5, C["muted"], anchor="middle")
# desvia do nucleo: sai da distribuicao do Acadêmico 2 e desce pelo corredor livre em x=1222
poly([(1285, DBY + DBH / 2), (1222, DBY + DBH / 2), (1222, BOY)], C["l_dmz"], 3.2, dash="9 6")
txt(1214, 880, "Labs 01 · 02 · 03 — desvia do firewall stateful", 10, C["l_dmz"],
    anchor="middle", weight="bold", rot=-90)

# ------------------------------------------------------------- destinos WAN
WY, WH = 1196, 78
wans = [(120, 300, "Campus Perdizes", "Adm. e Economia"),
        (450, 300, "Campus Vila Mariana", "Artes e Design"),
        (780, 260, "Internet", "trânsito comercial"),
        (1080, 400, "RNP / ANSP → Internet2", "colaboração internacional · Labs 02 e 03")]
for x, w, t, sub in wans:
    box(x, WY, w, WH, C["wan_bg"], C["wan_st"], r=6)
    txt(x + w / 2, WY + 32, t, 12, C["wan_st"], anchor="middle", weight="bold")
    txt(x + w / 2, WY + 52, sub, 9.5, C["muted"], anchor="middle")
for x, w, *_ in wans[:3]:
    line(640, BOY + BOH, x + w / 2, WY, C["l_wan"], 2.6)
line(640, BOY + BOH, 1200, WY, C["l_wan"], 2.6)
line(1475, BOY + BOH, 1370, WY, C["l_dmz"], 3.2, dash="9 6")
txt(30, WY + 36, "Serviços de", 10, C["wan_st"], weight="bold")
txt(30, WY + 50, "concessionária", 10, C["wan_st"], weight="bold")
txt(30, WY + 64, "(Etapa 6)", 10, C["muted"])

# =================================================================== LEGENDA
LY = 1300
leg = [("1000BASE-T · CAT 6", C["l_cu"], None),
       ("10GBASE-T · CAT 6A blind.", C["l_10t"], None),
       ("10GBASE-SR · OM4 (vertical)", C["l_om4"], None),
       ("10GBASE-LR · OS2 (campus)", C["l_os2"], None),
       ("40/100GbE (spine-leaf)", C["l_hi"], None),
       ("WAN · concessionária", C["l_wan"], None),
       ("Science DMZ", C["l_dmz"], "9 6"),
       ("802.11ax · BT5 · LoRaWAN", C["l_wl"], "7 5")]
lx = 30
for t, c, d in leg:
    line(lx, LY - 4, lx + 30, LY - 4, c, 3.2, dash=d)
    txt(lx + 38, LY, t, 10.5, C["muted"])
    lx += 222

add("</svg>")

out = "/Users/jpbelga/fun/faculdade/redes/diagramas/topologia-campus-lapa.svg"
import os
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w").write("\n".join(s))
print("ok ->", out)
