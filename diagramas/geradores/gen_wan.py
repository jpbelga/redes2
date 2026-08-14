#!/usr/bin/env python3
# Gerador do desenho topologico MAN/WAN - Etapa 6
# PCS3724 Redes II - Universidade (Lapa / Perdizes / Vila Mariana)
from html import escape
import os

W, H = 1800, 1200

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
    "l_cu":     "#94a3b8",
    "l_10t":    "#0891b2",
    "l_om4":    "#0284c7",
    "l_os2":    "#1d4ed8",
    "l_hi":     "#6d28d9",
    "l_wan":    "#b91c1c",   # MAN entre campi (Metro Ethernet + MPLS)
    "l_dmz":    "#ea580c",   # caminho academico internacional
    "l_wl":     "#0f766e",   # SD-WAN overlay
    "l_int":    "#0369a1",   # transito comercial Internet
}
F = "Helvetica, Arial, sans-serif"
s = []
def add(x): s.append(x)


def txt(x, y, t, size=12, fill=C["ink"], anchor="start", weight="normal", ls=None, rot=None):
    e = f' letter-spacing="{ls}"' if ls else ""
    r = f' transform="rotate({rot} {x} {y})"' if rot is not None else ""
    add(f'<text x="{x}" y="{y}" font-family="{F}" font-size="{size}" fill="{fill}" '
        f'text-anchor="{anchor}" font-weight="{weight}"{e}{r}>{escape(t)}</text>')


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


def par(x1, y1, x2, y2, off, color, sw=2.0, dash="8 6"):
    """Enlace paralelo deslocado (usado para o overlay SD-WAN)."""
    dx, dy = x2 - x1, y2 - y1
    L = (dx * dx + dy * dy) ** 0.5
    ux, uy = -dy / L * off, dx / L * off
    line(x1 + ux, y1 + uy, x2 + ux, y2 + uy, color, sw, dash=dash)


def band(x, y, label):
    txt(x, y, label, 12, C["muted"], weight="bold", ls="1.6")


def hlab(cx, cy, items, pad=7):
    """Rotulo centrado com halo branco, para textos sobre enlaces."""
    gap = 4
    total = sum(it[1] for it in items) + gap * (len(items) - 1)
    w = max(len(it[0]) * it[1] * 0.55 for it in items)
    y0 = cy - total / 2
    add(f'<rect x="{cx - w/2 - pad:.1f}" y="{y0 - 4:.1f}" width="{w + 2*pad:.1f}" '
        f'height="{total + 9:.1f}" rx="3" fill="{C["bg"]}"/>')
    y = y0
    for t, sz, col, wt in items:
        y += sz
        txt(f"{cx:.1f}", f"{y:.1f}", t, sz, col, anchor="middle", weight=wt)
        y += gap


def bullets(x, y, lines, size=9.5, step=16, color=C["ink"]):
    for i, (t, bold) in enumerate(lines):
        txt(x, y + i * step, t, size, color if bold else C["muted"],
            weight="bold" if bold else "normal")


add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add(f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>')

# ---------------------------------------------------------------- cabecalho
txt(30, 44, "Topologia MAN / WAN — interligação dos três campi da universidade",
    25, C["ink"], weight="bold")
txt(30, 72, "PCS3724 Redes II · Etapa 6 — Metro Ethernet (EVPL) + MPLS L3VPN com SD-WAN overlay · "
            "malha completa · BGP multi-homed · DiffServ fim a fim", 13, C["muted"])

# ================================================== SAIDAS EXTERNAS (TOPO)
band(30, 108, "SAÍDAS EXTERNAS — TRÂNSITO COMERCIAL E REDE ACADÊMICA INTERNACIONAL")

EY, EH = 124, 95

# ISP-B (contingencia por Perdizes)
box(30, EY, 290, EH, C["acc_bg"], C["l_int"], r=6, sw=1.8, dash="7 5")
txt(175, EY + 28, "INTERNET — ISP-B", 12.5, C["l_int"], anchor="middle", weight="bold")
txt(175, EY + 48, "saída de contingência pelo campus Perdizes", 9.5, C["muted"], anchor="middle")
txt(175, EY + 66, "assume o tráfego em falha do circuito da Lapa", 9.5, C["muted"], anchor="middle")
txt(175, EY + 84, "BGP: local-preference menor + AS-path prepend", 9, C["l_int"], anchor="middle")

# ISP-A (principal, Lapa)
box(340, EY, 330, EH, C["acc_bg"], C["l_int"], r=6, sw=2.0)
txt(505, EY + 28, "INTERNET — ISP-A · 2 Gbps", 13, C["l_int"], anchor="middle", weight="bold")
txt(505, EY + 48, "trânsito comercial centralizado no campus Lapa", 9.5, C["muted"], anchor="middle")
txt(505, EY + 66, "saída única institucional · NAT/PAT · dual-stack", 9.5, C["muted"], anchor="middle")
txt(505, EY + 84, "ASN próprio anunciado por eBGP (multi-homed)", 9, C["l_int"], anchor="middle")

# RNP / ANSP
box(760, EY, 380, EH, C["dmz_bg"], C["l_dmz"], r=6, sw=2.0, dash="8 5")
txt(950, EY + 28, "RNP / ANSP — REDE ACADÊMICA · 10 Gbps", 13, C["l_dmz"], anchor="middle", weight="bold")
txt(950, EY + 48, "caminho dedicado, SEPARADO do trânsito comercial", 9.5, C["muted"], anchor="middle")
txt(950, EY + 66, "destino: Internet2 (EUA) e GÉANT (Europa)", 9.5, C["muted"], anchor="middle")
txt(950, EY + 84, "atende o Lab 02 (clima) e o Lab 03 (telemedicina)", 9, C["l_dmz"], anchor="middle")

# cabos submarinos (multi-homing do Lab 03)
sub_cables = [
    (118, "Cabo submarino A — Monet (BR ↔ EUA)", "provedor de trânsito internacional 1 → Internet2"),
    (172, "Cabo submarino B — EllaLink (BR ↔ Europa)", "provedor de trânsito internacional 2 → GÉANT"),
]
for cy, t1, t2 in sub_cables:
    box(1200, cy, 570, 48, C["wan_bg"], C["wan_st"], r=6, sw=1.6)
    txt(1216, cy + 20, t1, 11.5, C["wan_st"], weight="bold")
    txt(1216, cy + 38, t2, 9.5, C["muted"])
line(1140, 150, 1200, 142, C["l_dmz"], 2.6, dash="9 6")
line(1140, 192, 1200, 196, C["l_dmz"], 2.6, dash="9 6")
txt(1200, 244, "MULTI-HOMING DO LAB 03 — dois provedores de trânsito em cabos submarinos distintos;",
    10, C["wan_st"], weight="bold")
txt(1200, 260, "failover de sessão sem interrupção da cirurgia (Classe 1, perda 0%).",
    10, C["muted"])

# ============================================== MALHA MAN/WAN ENTRE CAMPI
# o rotulo de faixa fica no corredor livre entre os dois enlaces verticais de saida
band(442, 288, "MALHA COMPLETA (TRIÂNGULO) — 3 CIRCUITOS ENTRE OS CAMPI")

# ---------------------------------------------------------- campus Lapa
LX, LY, LW, LH = 400, 300, 560, 258
box(LX, LY, LW, LH, C["grpbg"], C["lab_st"], sw=2.4)
txt(LX + 16, LY + 28, "CAMPUS LAPA — EEC (novo)", 14.5, C["ink"], weight="bold")
txt(LX + 16, LY + 47, "sede do Data Center · saída Internet principal · 142.107.0.0/18 · 20a1:db8:0::/48",
    10, C["muted"])

box(LX + 16, LY + 56, 262, 76, C["srv_bg"], C["srv_st"], r=6)
txt(LX + 147, LY + 78, "Data Center institucional", 11.5, C["srv_st"], anchor="middle", weight="bold")
txt(LX + 147, LY + 96, "NGFW como VNF · servidores e HPC", 9.5, C["muted"], anchor="middle")
txt(LX + 147, LY + 113, "DMZ 142.107.194.0/24", 9.5, C["srv_st"], anchor="middle", weight="bold")

box(LX + 290, LY + 56, 254, 76, C["dmz_bg"], C["dmz_st"], r=6, dash="7 5")
txt(LX + 417, LY + 78, "Science DMZ", 11.5, C["dmz_st"], anchor="middle", weight="bold")
txt(LX + 417, LY + 96, "sem firewall stateful · ACL em HW", 9.5, C["muted"], anchor="middle")
txt(LX + 417, LY + 113, "142.107.195.0/24 · Labs 02 e 03", 9.5, C["dmz_st"], anchor="middle", weight="bold")

CEY = LY + 142
box(LX + 16, CEY, 528, 98, C["cor_bg"], C["cor_st"], r=6, sw=2.0)
txt(LX + 280, CEY + 22, "CE-LAPA-01 + CE-LAPA-02 — Roteadores de Borda redundantes",
    12, C["cor_st"], anchor="middle", weight="bold")
txt(LX + 280, CEY + 40, "eBGP com ISP-A · OSPF interno · DiffServ · LLQ e encaminhamento em hardware",
    9.5, C["muted"], anchor="middle")
txt(LX + 280, CEY + 56, "IPsec + SD-WAN · VRRP entre os dois CEs — sem ponto único de falha",
    9.5, C["muted"], anchor="middle")
txt(LX + 280, CEY + 74, "RTR-INTL-01 — roteador dedicado ao caminho internacional (RNP/ANSP)",
    9.5, C["dmz_st"], anchor="middle", weight="bold")
txt(LX + 280, CEY + 90, "loopbacks 142.107.193.1/32 · .2/32 · .4/32", 9.5, C["cor_st"],
    anchor="middle", weight="bold")
line(LX + 147, LY + 132, LX + 147, CEY, C["l_hi"], 2.4)
line(LX + 417, LY + 132, LX + 417, CEY, C["l_dmz"], 2.4, dash="6 4")

# --------------------------------------------------------- campus Perdizes
PX, PY, PW, PH = 30, 660, 420, 190
box(PX, PY, PW, PH, C["grpbg"], C["grpst"], sw=1.8)
txt(PX + 16, PY + 28, "CAMPUS PERDIZES", 14, C["ink"], weight="bold")
txt(PX + 16, PY + 46, "Administração e Economia · 142.107.64.0/18 · 20a1:db8:1::/48", 10, C["muted"])
box(PX + 16, PY + 56, PW - 32, 74, C["cor_bg"], C["cor_st"], r=6, sw=1.8)
txt(PX + PW / 2, PY + 78, "CE-PERDIZES — Roteador de Borda", 12, C["cor_st"], anchor="middle", weight="bold")
txt(PX + PW / 2, PY + 96, "eBGP com ISP-B · OSPF · SD-WAN · DiffServ", 9.5, C["muted"], anchor="middle")
txt(PX + PW / 2, PY + 114, "loopback 142.107.193.2/32", 9.5, C["cor_st"], anchor="middle", weight="bold")
box(PX + 16, PY + 140, PW - 32, 38, C["acc_bg"], C["acc_st"], r=6, sw=1.4)
txt(PX + PW / 2, PY + 164, "LAN do campus · saída Internet de contingência", 10, C["acc_st"],
    anchor="middle", weight="bold")

# ----------------------------------------------------- campus Vila Mariana
VX, VY, VW, VH = 740, 660, 420, 190
box(VX, VY, VW, VH, C["grpbg"], C["grpst"], sw=1.8)
txt(VX + 16, VY + 28, "CAMPUS VILA MARIANA", 14, C["ink"], weight="bold")
txt(VX + 16, VY + 46, "Artes e Design · 142.107.128.0/18 · 20a1:db8:2::/48", 10, C["muted"])
box(VX + 16, VY + 56, VW - 32, 74, C["cor_bg"], C["cor_st"], r=6, sw=1.8)
txt(VX + VW / 2, VY + 78, "CE-VILA MARIANA — Roteador de Borda", 12, C["cor_st"], anchor="middle", weight="bold")
txt(VX + VW / 2, VY + 96, "OSPF · SD-WAN · DiffServ · sem trânsito próprio", 9.5, C["muted"], anchor="middle")
txt(VX + VW / 2, VY + 114, "loopback 142.107.193.3/32", 9.5, C["cor_st"], anchor="middle", weight="bold")
box(VX + 16, VY + 140, VW - 32, 38, C["acc_bg"], C["acc_st"], r=6, sw=1.4)
txt(VX + VW / 2, VY + 164, "LAN do campus · estúdios de mídia (Classe 2 e 3)", 10, C["acc_st"],
    anchor="middle", weight="bold")

# ----------------------------------------------------------- enlaces MAN
mesh = [
    ((470, 526), (300, 660), (385, 600), "1 Gbps", "142.107.192.0/30", "Lapa ↔ Perdizes", 12),
    ((890, 526), (1000, 660), (945, 600), "1 Gbps", "142.107.192.4/30", "Lapa ↔ Vila Mariana", -12),
    # rotulo acima da linha horizontal, para nao partir o enlace ao meio
    ((450, 762), (740, 762), (595, 722), "500 Mbps", "142.107.192.8/30", "Perdizes ↔ Vila Mariana", 13),
]
for (x1, y1), (x2, y2), (lx, ly), bw, net, name, off in mesh:
    line(x1, y1, x2, y2, C["l_wan"], 4.2)
    par(x1, y1, x2, y2, off, C["l_wl"], 2.2, dash="8 6")

# nuvem da operadora, no centro do triangulo
box(520, 575, 300, 78, C["wan_bg"], C["wan_st"], r=14, sw=2.0, dash="10 6")
txt(670, 599, "TRANSPORTE DA OPERADORA", 11.5, C["wan_st"], anchor="middle", weight="bold")
txt(670, 617, "Metro Ethernet (EVPL) + MPLS L3VPN", 10, C["ink"], anchor="middle", weight="bold")
txt(670, 633, "SLA contratado por classe de serviço", 9.5, C["muted"], anchor="middle")
txt(670, 648, "SD-WAN overlay (IPsec) sobre os 3 circuitos", 9.5, C["wl_st"], anchor="middle", weight="bold")

# rotulos dos enlaces MAN (depois das linhas, para ficarem por cima)
for (x1, y1), (x2, y2), (lx, ly), bw, net, name, off in mesh:
    hlab(lx, ly, [(name, 9.5, C["muted"], "normal"),
                  (bw, 13, C["l_wan"], "bold"),
                  (net, 9.5, C["ink"], "normal")])

# ------------------------------------------------- saidas externas: enlaces
# Lapa -> ISP-A (transito comercial)
poly([(LX + 16, CEY + 42), (384, CEY + 42), (384, EY + 48), (340, EY + 48)], C["l_int"], 3.4)
hlab(384, 262, [("2 Gbps", 12.5, C["l_int"], "bold"),
                ("142.107.192.12/30", 9.5, C["ink"], "normal")])

# Lapa (Science DMZ) -> RNP/ANSP
poly([(LX + 544, LY + 94), (985, LY + 94), (985, EY + EH)], C["l_dmz"], 3.6, dash="10 6")
hlab(985, 262, [("10 Gbps", 12.5, C["l_dmz"], "bold"),
                ("142.107.192.20/30", 9.5, C["ink"], "normal")])

# Perdizes -> ISP-B (contingencia)
line(120, PY, 120, EY + EH, C["l_int"], 2.8, dash="9 6")
hlab(120, 600, [("contingência", 11, C["l_int"], "bold"),
                ("142.107.192.16/30", 9.5, C["ink"], "normal")])

# ------------------------------------------------------ painel SLA (esquerda)
box(145, 330, 218, 190, C["grpbg"], C["grpst"], r=7)
txt(158, 353, "SLA MPLS L3VPN POR CLASSE", 10.5, C["ink"], weight="bold")
sla = [("Classe 1 — Crítica", C["wan_st"]), ("< 5 ms local · < 80 ms intl · perda 0%", None),
       ("Classe 2 — Tempo Real", C["dmz_st"]), ("< 20 ms · jitter < 2 ms · perda < 0,1%", None),
       ("Classe 3 — Dados em Lote", C["dst_st"]), ("vazão garantida · perda 0% (integridade)", None),
       ("Classe 4 — Serviços Gerais", C["srv_st"]), ("banda residual · melhor esforço", None)]
yy = 374
for t, col in sla:
    if col:
        txt(158, yy, t, 9.5, col, weight="bold")
        yy += 14
    else:
        txt(158, yy, t, 8.2, C["muted"])
        yy += 21

# ================================================ PAINEL DE ENDERECAMENTO
band(1200, 286, "ENDEREÇAMENTO DA MAN/WAN")
AX, AY, AW, AH = 1200, 300, 570, 550
box(AX, AY, AW, AH, C["grpbg"], C["grpst"], r=7)


def sect(y, title):
    txt(AX + 18, y, title, 10.5, C["ink"], weight="bold")
    line(AX + 18, y + 6, AX + AW - 18, y + 6, C["grpst"], 1.2)
    return y + 24


def prow(y, left, right, col=C["ink"]):
    txt(AX + 24, y, left, 10, col, weight="bold")
    txt(AX + 210, y, right, 9.5, C["muted"])
    return y + 20


y = sect(AY + 28, "BLOCOS POR CAMPUS — 142.107.0.0/16")
y = prow(y, "142.107.0.0/18", "Campus Lapa (EEC) — 468 pontos")
y = prow(y, "142.107.64.0/18", "Campus Perdizes — Adm. e Economia")
y = prow(y, "142.107.128.0/18", "Campus Vila Mariana — Artes e Design")
y = prow(y, "142.107.192.0/18", "Infraestrutura comum e WAN")

y = sect(y + 12, "ENLACES PONTO-A-PONTO — 142.107.192.0/24 (um /30 por circuito)")
y = prow(y, "142.107.192.0/30", "Lapa ↔ Perdizes · 1 Gbps", C["l_wan"])
y = prow(y, "142.107.192.4/30", "Lapa ↔ Vila Mariana · 1 Gbps", C["l_wan"])
y = prow(y, "142.107.192.8/30", "Perdizes ↔ Vila Mariana · 500 Mbps", C["l_wan"])
y = prow(y, "142.107.192.12/30", "Lapa ↔ ISP-A · Internet 2 Gbps", C["l_int"])
y = prow(y, "142.107.192.16/30", "Perdizes ↔ ISP-B · contingência", C["l_int"])
y = prow(y, "142.107.192.20/30", "Lapa ↔ RNP/ANSP · 10 Gbps", C["l_dmz"])

y = sect(y + 12, "DEMAIS BLOCOS DA INFRAESTRUTURA COMUM")
y = prow(y, "142.107.193.0/24", "loopbacks /32 (router-id OSPF/BGP)")
y = prow(y, "142.107.194.0/24", "DMZ institucional publicada")
y = prow(y, "142.107.195.0/24", "Science DMZ — Labs 02 e 03", C["l_dmz"])

y = sect(y + 12, "IPv6 — 20a1:db8::/32 (um /48 por campus)")
y = prow(y, "20a1:db8:0::/48", "Campus Lapa (Acadêmico 2 nativo)")
y = prow(y, "20a1:db8:1::/48", "Campus Perdizes")
y = prow(y, "20a1:db8:2::/48", "Campus Vila Mariana")
y = prow(y, "20a1:db8:ffff::/48", "Enlaces WAN e loopbacks")
line(AX + 18, y + 2, AX + AW - 18, y + 2, C["grpst"], 1.2)
txt(AX + 18, y + 22, "Convenção: o gateway é sempre o primeiro endereço útil do bloco;",
    9, C["muted"])
txt(AX + 18, y + 37, "cada circuito WAN recebe um /30 do 142.107.192.0/24 e um /64 do 20a1:db8:ffff::/48.",
    9, C["muted"])

# ====================================================== TABELA DIFFSERV
band(30, 890, "PARAMETRIZAÇÃO DIFFSERV NA MAN/WAN — AS 4 CLASSES DE SERVIÇO DA EEC (ITEM 5C)")

TX, TY, TW = 30, 902, 1140
HDR = 30
RH = 38
NROWS = 5
TH = HDR + RH * NROWS
box(TX, TY, TW, TH, C["bg"], C["grpst"], r=7)
add(f'<path d="M {TX+7} {TY} h {TW-14} a 7 7 0 0 1 7 7 v {HDR-7} h {-TW} v {-(HDR-7)} '
    f'a 7 7 0 0 1 7 -7 z" fill="{C["grpbg"]}"/>')

cols = [30, 280, 390, 470, 570, 830, 920, 1170]
heads = ["Classe de serviço da EEC", "PHB", "DSCP", "CoS 802.1p",
         "Fila / escalonamento", "Banda", "Descarte"]
center = {1, 2, 3, 5}
for i, h in enumerate(heads):
    if i in center:
        txt((cols[i] + cols[i + 1]) / 2, TY + 20, h, 10.5, C["ink"], anchor="middle", weight="bold")
    else:
        txt(cols[i] + 14, TY + 20, h, 10.5, C["ink"], weight="bold")
for cx in cols[1:-1]:
    line(cx, TY, cx, TY + TH, C["grpst"], 1.0)
line(TX, TY + HDR, TX + TW, TY + HDR, C["grpst"], 1.4)

rows = [
    ("1 — Crítica", "controle robótico (Lab 03) e alertas V2X (Lab 04)",
     "EF", "46", "5", "LLQ (priority) com policer", "5%", "sem descarte", C["wan_st"]),
    ("2 — Tempo Real", "vídeo cirúrgico 4K (Lab 03) e sinalização SDN/PTP (Lab 01)",
     "AF41", "34", "4", "CBWFQ", "30%", "WRED", C["dmz_st"]),
    ("3 — Dados em Lote", "HPC climático (Lab 02) e chaves QKD (Lab 01)",
     "AF31 / AF21", "26 / 18", "3 / 2", "CBWFQ", "38%", "WRED", C["dst_st"]),
    ("4 — Serviços Gerais", "web, intranet, IoT comum, Wi-Fi de alunos e visitantes",
     "AF11 / BE", "10 / 0", "1 / 0", "banda residual", "25%", "WRED agressivo", C["srv_st"]),
    ("Gerência (fora das 4 classes)", "switches, APs, DIOs e controladoras — out-of-band",
     "CS6", "48", "6", "fila de controle", "2%", "sem descarte", C["cor_st"]),
]
ry = TY + HDR
for name, apps, phb, dscp, cos, fila, banda, desc, col in rows:
    if ry > TY + HDR:
        line(TX, ry, TX + TW, ry, C["grpst"], 1.0)
    add(f'<rect x="{TX+1}" y="{ry+1}" width="6" height="{RH-2}" fill="{col}"/>')
    txt(cols[0] + 18, ry + 17, name, 11, col, weight="bold")
    txt(cols[0] + 18, ry + 31, apps, 8.5, C["muted"])
    txt((cols[1] + cols[2]) / 2, ry + 24, phb, 11.5, col, anchor="middle", weight="bold")
    txt((cols[2] + cols[3]) / 2, ry + 24, dscp, 11, C["ink"], anchor="middle")
    txt((cols[3] + cols[4]) / 2, ry + 24, cos, 11, C["ink"], anchor="middle")
    txt(cols[4] + 14, ry + 24, fila, 10.5, C["ink"])
    txt((cols[5] + cols[6]) / 2, ry + 24, banda, 11.5, C["ink"], anchor="middle", weight="bold")
    txt(cols[6] + 14, ry + 24, desc, 10.5, C["muted"])
    ry += RH

# ============================================ PAINEL DE ROTEAMENTO/SEGURANCA
band(1200, 890, "ROTEAMENTO, QoS E SEGURANÇA DA WAN")
RX, RY2, RW, RH2 = 1200, 902, 570, TH
box(RX, RY2, RW, RH2, C["grpbg"], C["grpst"], r=7)
bl = [
    ("▪ BGP com as operadoras — ASN próprio, multi-homed;", True),
    ("   OSPF como IGP interno em todos os campi.", False),
    ("▪ Marcação DSCP feita na borda do acesso, confiada no núcleo", True),
    ("   e remarcada na saída para a operadora, conforme o SLA.", False),
    ("▪ A Classe 1 é de baixa vazão (até 2 Mbps): a LLQ exige policer", True),
    ("   para que o EF não consuma a banda das demais filas.", False),
    ("▪ IPsec nos enlaces WAN · MACsec nos enlaces de campus;", True),
    ("   as chaves vêm do KMS do Lab 01 (QKD) — pesquisa vira serviço.", False),
    ("▪ SD-WAN escolhe o caminho por classe e mede o SLA fim a fim;", True),
    ("   em falha de um circuito, a malha reencaminha pelo terceiro campus.", False),
    ("▪ Science DMZ e caminho RNP/ANSP ficam fora do NGFW stateful,", True),
    ("   preservando o atraso exigido pelos Labs 02 e 03.", False),
]
bullets(RX + 18, RY2 + 26, bl, size=9.8, step=15.5)

# =================================================================== LEGENDA
LGY = 1160
leg = [("Enlace MAN — Metro Ethernet (EVPL) + MPLS L3VPN", C["l_wan"], None, 4.0),
       ("SD-WAN overlay — túneis IPsec", C["l_wl"], "8 6", 2.4),
       ("Trânsito comercial — Internet (ISP)", C["l_int"], None, 3.2),
       ("Saída de contingência (backup)", C["l_int"], "9 6", 2.8),
       ("Caminho acadêmico internacional — RNP/ANSP · Science DMZ", C["l_dmz"], "10 6", 3.4)]
lx = 30
for t, c, d, sw in leg:
    line(lx, LGY - 4, lx + 30, LGY - 4, c, sw, dash=d)
    txt(lx + 38, LGY, t, 10.5, C["muted"])
    lx += 348

add("</svg>")

out = "/Users/jpbelga/fun/faculdade/redes/diagramas/topologia-man-wan.svg"
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w", encoding="utf-8").write("\n".join(s))
print("ok ->", out)
