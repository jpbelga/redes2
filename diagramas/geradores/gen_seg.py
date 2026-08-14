#!/usr/bin/env python3
# Gerador do diagrama de arquitetura de seguranca - Etapa 6 (slide 9)
# PCS3724 Redes II - Campus Lapa (EEC)
# Mesmo sistema visual de gen_topologia.py
import math
import os
from html import escape

W, H = 1800, 1225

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
    "det_bg":   "#f1f5f9", "det_st": "#475569",
    # enlaces / fluxos
    "l_com":    "#6d28d9",   # caminho comum (inspecao completa)
    "l_dmz":    "#ea580c",   # caminho Science DMZ (bypass)
    "l_tel":    "#64748b",   # espelhamento / telemetria
    "l_kms":    "#b45309",   # chaves quanticas
}
F = "Helvetica, Arial, sans-serif"
s = []
def add(x): s.append(x)


def txt(x, y, t, size=12, fill=C["ink"], anchor="start", weight="normal", ls=None):
    e = f' letter-spacing="{ls}"' if ls else ""
    add(f'<text x="{x}" y="{y}" font-family="{F}" font-size="{size}" fill="{fill}" '
        f'text-anchor="{anchor}" font-weight="{weight}"{e}>{escape(t)}</text>')


def lines(x, y, items, size=9, fill=C["muted"], dy=15, anchor="start", weight="normal"):
    for i, t in enumerate(items):
        txt(x, y + i * dy, t, size, fill, anchor=anchor, weight=weight)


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


def head(x, y, ang, color, size=10):
    """Ponta de seta apontando na direcao ang (graus)."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    b = size * 0.5
    p2 = (x - size * ux + b * px, y - size * uy + b * py)
    p3 = (x - size * ux - b * px, y - size * uy - b * py)
    pts = f"{x},{y} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}"
    add(f'<polygon points="{pts}" fill="{color}"/>')


def arr(pts, color, sw=2.6, dash=None, hs=10):
    """Polilinha com ponta de seta no fim."""
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    trimmed = list(pts[:-1]) + [(x2 - ux * hs * 0.85, y2 - uy * hs * 0.85)]
    poly(trimmed, color, sw, dash)
    head(x2, y2, ang, color, hs)


def band(x, y, label):
    txt(x, y, label, 12, C["muted"], weight="bold", ls="1.6")


def chip(x, y, t, bg, st, size=9.5, h=26):
    w = len(t) * size * 0.53 + 22
    box(x, y, w, h, bg, st, r=13, sw=1.2)
    txt(x + w / 2, y + h / 2 + size * 0.36, t, size, st, anchor="middle", weight="bold")
    return x + w + 12


add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add(f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>')

# ---------------------------------------------------------------- cabecalho
txt(30, 44, "Arquitetura de Segurança — Campus Lapa · Escola de Engenharia de Computação",
    25, C["ink"], weight="bold")
txt(30, 70, "PCS3724 Redes II · Etapa 6 — dois caminhos de saída: inspeção profunda para o tráfego comum · "
            "Science DMZ para os laboratórios de banda larga e baixo atraso (R-04)", 13, C["muted"])

# =========================================================== 1. ORIGEM
band(30, 100, "ORIGEM DO TRÁFEGO — VLANs POR CLASSE DE INTEGRANTE")
SRC_Y, SRC_H = 110, 158

# ---- grupo A: trafego comum
box(30, SRC_Y, 780, SRC_H, C["grpbg"], C["cor_st"], sw=2.0)
txt(46, SRC_Y + 24, "TRÁFEGO COMUM — vai para a cadeia completa de inspeção", 13, C["cor_st"], weight="bold")
txt(46, SRC_Y + 41, "usuários, serviços institucionais e Wi-Fi de todo o campus", 10, C["muted"])
srcA = [
    ("ADMINISTRATIVO", ["VLAN 10 · ADM-CORP", "110 pontos · Classe 4"]),
    ("ACADÊMICO 1 e 2", ["VLANs 20·21·22·30·31·32", "aulas, pós, docentes, srv"]),
    ("BIBLIOTECA", ["VLANs 40 · 41", "administração e consulta"]),
    ("Wi-Fi 802.11ax", ["VLANs 300 · 301", "53 APs · WPA3-Enterprise"]),
    ("DATA CENTER · VoIP", ["VLANs 200–203 · 220 · 400", "servidores institucionais"]),
]
for i, (t, subs) in enumerate(srcA):
    bx = 44 + i * 152
    box(bx, SRC_Y + 52, 142, 94, C["acc_bg"], C["acc_st"], r=6, sw=1.4)
    txt(bx + 12, SRC_Y + 74, t, 10, C["acc_st"], weight="bold")
    lines(bx + 12, SRC_Y + 94, subs, 9, C["muted"], dy=15)

# ---- grupo B: laboratorios de baixo atraso
box(830, SRC_Y, 620, SRC_H, C["grpbg"], C["dmz_st"], sw=2.2, dash="9 5")
txt(846, SRC_Y + 24, "LABORATÓRIOS DE BANDA LARGA E BAIXO ATRASO", 13, C["dmz_st"], weight="bold")
txt(846, SRC_Y + 41, "R-04 — não podem passar por firewall tradicional (perda de desempenho)", 10, C["dmz_st"])
srcB = [
    ("LAB 01 — QUÂNTICA", ["VLANs 100 · 101", "QKD · PTP · SDN · KMS"]),
    ("LAB 02 — CLIMA", ["VLAN 110 → HPC 210", "10 GbE · < 1 ms · perda 0"]),
    ("LAB 03 — TELEMEDICINA", ["VLANs 120 · 121", "vídeo 4K + háptico · EF"]),
]
for i, (t, subs) in enumerate(srcB):
    bx = 844 + i * 202
    box(bx, SRC_Y + 52, 188, 94, C["dmz_bg"], C["dmz_st"], r=6, sw=1.4)
    txt(bx + 14, SRC_Y + 74, t, 10, C["dmz_st"], weight="bold")
    lines(bx + 14, SRC_Y + 94, subs, 9, C["muted"], dy=15)

# ---- grupo C: VLANs isoladas
box(1470, SRC_Y, 300, SRC_H, C["grpbg"], C["wan_st"], sw=2.0)
txt(1484, SRC_Y + 24, "VLANs ISOLADAS", 13, C["wan_st"], weight="bold")
txt(1484, SRC_Y + 41, "sem trânsito para as demais VLANs", 10, C["muted"])
srcC = [("IoT — Lab 04 (isolada)", "VLANs 130 · 131 · 310"),
        ("VISITANTES (isolada)", "VLAN 302 · portal cativo")]
for i, (t, sub) in enumerate(srcC):
    by = SRC_Y + 52 + i * 50
    box(1484, by, 272, 44, C["wan_bg"], C["wan_st"], r=6, sw=1.4)
    txt(1496, by + 18, t, 10, C["wan_st"], weight="bold")
    txt(1496, by + 34, sub, 9, C["muted"])

# =========================== 2. CONTROLE DE ACESSO E SEGMENTACAO
band(30, 292, "CONTROLE DE ACESSO E SEGMENTAÇÃO")
BAR_Y, BAR_H = 302, 88
box(30, BAR_Y, 1740, BAR_H, C["dst_bg"], C["dst_st"], sw=1.8)
txt(48, BAR_Y + 26, "CONTROLE DE ACESSO", 12, C["dst_st"], weight="bold")
txt(48, BAR_Y + 43, "E SEGMENTAÇÃO", 12, C["dst_st"], weight="bold")
txt(48, BAR_Y + 63, "aplica-se aos dois caminhos", 9, C["muted"])
cx = 250
for t in ["802.1X + EAP-TLS", "RADIUS / AAA central", "NAC: perfilamento e VLAN dinâmica",
          "Portal cativo para visitantes", "eduroam / CAFe (federação)", "PKI institucional",
          "Certificado de dispositivo para IoT"]:
    cx = chip(cx, BAR_Y + 12, t, C["bg"], C["dst_st"])
cx = 250
for t in ["31 VLANs mapeadas às 4 Classes de Serviço", "ACLs inter-VLAN nas SVIs de distribuição",
          "Microssegmentação leste-oeste no DC virtualizado", "VLAN 999 blackhole",
          "Gerência VLAN 500 out-of-band", "IoT e visitantes sem trânsito lateral"]:
    cx = chip(cx, BAR_Y + 48, t, C["bg"], C["dst_st"])

# setas origem -> barra
arr([(420, SRC_Y + SRC_H), (420, BAR_Y)], C["l_com"], 3.0)
arr([(1140, SRC_Y + SRC_H), (1140, BAR_Y)], C["l_dmz"], 3.0, dash="9 5")
arr([(1620, SRC_Y + SRC_H), (1620, BAR_Y)], C["l_com"], 3.0)
txt(1632, 296, "→ caminho comum", 10, C["l_com"], weight="bold")

# =========================================== 3. OS DOIS CAMINHOS
band(30, 416, "OS DOIS CAMINHOS DE SAÍDA (R-04)")
PAT_Y, PAT_H = 428, 300
arr([(420, BAR_Y + BAR_H), (420, PAT_Y)], C["l_com"], 3.4)
arr([(1140, BAR_Y + BAR_H), (1140, PAT_Y)], C["l_dmz"], 3.4, dash="9 5")
txt(430, 412, "tráfego comum", 10, C["l_com"], weight="bold")
txt(1150, 412, "Labs 01 · 02 · 03 — desvio", 10, C["l_dmz"], weight="bold")

# --------------------------------- coluna esquerda: caminho comum
box(30, PAT_Y, 780, PAT_H, C["grpbg"], C["cor_st"], sw=2.4)
txt(44, PAT_Y + 24, "CAMINHO COMUM — CADEIA COMPLETA DE INSPEÇÃO EM SÉRIE", 13, C["cor_st"], weight="bold")
txt(44, PAT_Y + 42, "administrativo · acadêmico · biblioteca · Wi-Fi · VoIP · servidores institucionais · IoT · visitantes",
    9.5, C["muted"])
chain = [
    ("1 · ANTI-DDoS", ["depuração volumétrica", "na borda e no upstream", "rate-limit por prefixo", "e por sessão (BGP FS)"]),
    ("2 · IPS EM LINHA", ["assinaturas + detecção", "de anomalia", "bloqueio automático", "feeds atualizados"]),
    ("3 · NGFW COMO VNF", ["inspeção profunda (DPI)", "stateful + controle de", "aplicação · antimalware", "inspeção TLS",
                           "virtualizado no DC (R-06)"]),
    ("4 · WAF", ["protege os serviços", "publicados na DMZ", "institucional", "142.107.194.0/24"]),
]
for i, (t, subs) in enumerate(chain):
    bx = 44 + i * 192
    box(bx, 486, 172, 142, C["cor_bg"], C["cor_st"], r=6, sw=1.6)
    txt(bx + 12, 506, t, 10.5, C["cor_st"], weight="bold")
    lines(bx + 12, 526, subs, 9, C["ink"], dy=15)
    if i < 3:
        arr([(bx + 172, 557), (bx + 192, 557)], C["l_com"], 2.8, hs=9)
lines(44, 658, ["Custo aceito: acrescenta latência e jitter — compatível com as Classes 3 e 4.",
                "Saída única e controlada para a Internet comercial (2 Gbps).",
                "Registro integral de sessões e alertas encaminhado ao SIEM."], 9.5, C["cor_st"], dy=19)

# --------------------------------- coluna direita: Science DMZ
box(830, PAT_Y, 940, PAT_H, C["grpbg"], C["dmz_st"], sw=2.6, dash="10 6")
txt(844, PAT_Y + 24, "CAMINHO SCIENCE DMZ — DESVIA DO FIREWALL STATEFUL (R-04)", 13, C["dmz_st"], weight="bold")
txt(844, PAT_Y + 42, "Labs 01, 02 e 03 · sub-rede 142.107.195.0/24 · dados quânticos, HPC climático, "
                     "vídeo cirúrgico 4K e feedback háptico", 9.5, C["muted"])
txt(844, PAT_Y + 58, "Controles compensatórios substituem o firewall — nenhum deles insere estado ou "
                     "inspeção profunda no caminho de dados.", 9.5, C["dmz_st"], weight="bold")
comp = [
    ("AUTENTICAÇÃO FORTE NO ENDPOINT", ["certificado 802.1X / EAP-TLS por estação",
                                        "MFA e acesso por chave (SSH)",
                                        "identidade federada CAFe / eduroam",
                                        "sem credencial compartilhada"]),
    ("SEGURANÇA NO HOST", ["firewall de host + EDR em cada estação",
                           "hardening e patching contínuos",
                           "allowlist de peers e portas dos parceiros",
                           "cifra fim-a-fim na aplicação (TLS / SSH)"]),
    ("ACL SEM ESTADO EM HARDWARE", ["no roteador de borda, em linha de taxa",
                                    "filtro L3/L4 por prefixo e porta",
                                    "sem tabela de estados → sem gargalo",
                                    "anti-spoofing (uRPF) na entrada"]),
]
for i, (t, subs) in enumerate(comp):
    bx = 844 + i * 314
    box(bx, 498, 284, 98, C["dmz_bg"], C["dmz_st"], r=6, sw=1.6)
    txt(bx + 14, 518, t, 10.5, C["dmz_st"], weight="bold")
    lines(bx + 14, 540, subs, 9, C["ink"], dy=16)
    if i < 2:
        arr([(bx + 284, 550), (bx + 314, 550)], C["l_dmz"], 3.0, dash="7 4", hs=9)

# saida do caminho Science DMZ (segue reto, sem firewall)
poly([(1614, 596), (1614, 840)], C["l_dmz"], 3.6, dash="10 6")

# espelhamento -> IDS passivo (fora do caminho de dados)
add(f'<circle cx="1614" cy="622" r="5.5" fill="{C["bg"]}" stroke="{C["l_tel"]}" stroke-width="2.2"/>')
txt(1348, 616, "espelhamento SPAN / TAP óptico", 9, C["l_tel"], weight="bold")
arr([(1608, 622), (1110, 622), (1110, 632)], C["l_tel"], 2.2, dash="6 4", hs=9)
box(850, 632, 520, 84, C["det_bg"], C["l_tel"], r=6, sw=1.6, dash="6 4")
txt(864, 653, "IDS PASSIVO OUT-OF-BAND — FORA DO CAMINHO DE DADOS", 11, C["det_st"], weight="bold")
lines(864, 672, ["recebe apenas uma cópia do tráfego: atraso zero no fluxo original",
                 "detecta e alerta, não bloqueia · exporta eventos para o SIEM",
                 "complementado por NetFlow / IPFIX no roteador de borda"], 9, C["muted"], dy=16)

# saida do caminho comum
arr([(680, 628), (680, 660), (464, 660), (464, 852)], C["l_com"], 3.4)

# ====================================================== 4. DETECCAO
DET_Y, DET_H = 748, 58
box(500, DET_Y, 800, DET_H, C["det_bg"], C["det_st"], sw=1.8)
txt(518, DET_Y + 24, "DETECÇÃO E RESPOSTA — SIEM · NetFlow / IPFIX", 12, C["det_st"], weight="bold")
txt(518, DET_Y + 43, "correlação dos eventos dos dois caminhos · retenção de logs · baseline e detecção de anomalia · NOC 24 × 7",
    9.5, C["muted"])
arr([(762, 628), (762, DET_Y)], C["l_tel"], 2.2, dash="6 4", hs=9)
txt(772, 700, "logs", 9, C["l_tel"], weight="bold")
arr([(1110, 716), (1110, DET_Y)], C["l_tel"], 2.2, dash="6 4", hs=9)

# ================================================ 5. BORDA DO CAMPUS
band(30, 830, "BORDA DO CAMPUS — DUAS POLÍTICAS DE SAÍDA")
RTR_Y, RTR_H = 840, 84
box(30, RTR_Y, 1740, RTR_H, C["grpbg"], C["grpst"], sw=1.8)
txt(48, RTR_Y + 24, "ROTEADORES DE BORDA", 12.5, C["ink"], weight="bold")
lines(48, RTR_Y + 42, ["CE-LAPA-01 + CE-LAPA-02 (VRRP)", "RTR-INTL-01 · internacional",
                       "encaminhamento em HW · LLQ · dual-stack"],
      9, C["muted"], dy=14)
lines(680, RTR_Y + 28, ["Anti-spoofing uRPF · control-plane policing · ACLs anti-bogon",
                        "NAT64 / DNS64 para a integração IPv4 ↔ IPv6 (R-03)",
                        "Fronteira de confiança DSCP: remarcação na saída para a operadora"],
      10, C["muted"], dy=18)
lines(1090, RTR_Y + 28, ["O Science DMZ não é uma exceção à política:",
                         "é outro conjunto de controles para um",
                         "perfil de tráfego diferente."], 10, C["dmz_st"], dy=18)
box(284, RTR_Y + 12, 360, 60, C["cor_bg"], C["cor_st"], r=6, sw=1.6)
txt(298, RTR_Y + 32, "INTERFACE INTERNA", 10, C["cor_st"], weight="bold")
lines(298, RTR_Y + 48, ["recebe o tráfego já inspecionado",
                        "pela cadeia NGFW / VNF do Data Center"], 9, C["muted"], dy=15)
box(1470, RTR_Y + 12, 290, 60, C["dmz_bg"], C["dmz_st"], r=6, sw=1.6, dash="7 4")
txt(1484, RTR_Y + 32, "INTERFACE SCIENCE DMZ", 10, C["dmz_st"], weight="bold")
lines(1484, RTR_Y + 48, ["somente ACL sem estado em",
                         "hardware · encaminhamento a taxa"], 9, C["muted"], dy=15)

# =========================================================== 6. SAIDAS
DST_Y, DST_H = 948, 64
dests = [
    (30, 420, "Internet comercial — 2 Gbps", ["trânsito BGP multi-homed · contingência por Perdizes"]),
    (470, 400, "Campi Perdizes e Vila Mariana", ["MPLS L3VPN + SD-WAN · IPsec · malha de 3 enlaces"]),
    (890, 380, "DMZ institucional", ["serviços publicados · 142.107.194.0/24", "atrás do WAF"]),
    (1290, 480, "RNP / ANSP → Internet2 · GÉANT — 10 Gbps", ["caminho dedicado dos Labs 02 e 03",
                                                             "parceiros internacionais via eduroam / CAFe"]),
]
for x, w, t, subs in dests:
    box(x, DST_Y, w, DST_H, C["wan_bg"], C["wan_st"], r=6, sw=1.6)
    txt(x + 14, DST_Y + 24, t, 11.5, C["wan_st"], weight="bold")
    lines(x + 14, DST_Y + 42, subs, 9.5, C["muted"], dy=15)
for xc in (240, 670, 1080):
    arr([(xc, RTR_Y + RTR_H), (xc, DST_Y)], C["l_com"], 3.0, hs=9)
arr([(1614, RTR_Y + RTR_H), (1614, 936), (1530, 936), (1530, DST_Y)], C["l_dmz"], 3.2, dash="9 5", hs=9)

# ================================================= 7. CRIPTOGRAFIA + KMS
band(30, 1042, "CRIPTOGRAFIA DOS ENLACES — CHAVES FORNECIDAS PELO LABORATÓRIO 01")
CRY_Y, CRY_H = 1054, 98
box(30, CRY_Y, 320, CRY_H, C["lab_bg"], C["lab_st"], sw=2.8)
txt(46, CRY_Y + 26, "★ KMS — LAB 01 (QKD)", 12.5, C["lab_st"], weight="bold")
lines(46, CRY_Y + 46, ["Distribuição Quântica de Chaves",
                       "cofre de chaves, ciclo de vida e",
                       "API para os equipamentos de rede"], 9.5, C["ink"], dy=16)
arr([(358, CRY_Y + 49), (452, CRY_Y + 49)], C["l_kms"], 5.0, hs=14)
txt(360, CRY_Y + 34, "chaves via API", 9.5, C["l_kms"], weight="bold")
txt(360, CRY_Y + 72, "★ inovação", 9, C["l_kms"], weight="bold")

box(460, CRY_Y, 650, CRY_H, C["bg"], C["lab_st"], sw=2.0, dash="8 5")
txt(474, CRY_Y + 20, "ENLACES CRIPTOGRAFADOS COM CHAVES DO KMS", 11, C["lab_st"], weight="bold")
box(474, CRY_Y + 28, 308, 58, C["lab_bg"], C["lab_st"], r=6, sw=1.4)
txt(486, CRY_Y + 47, "MACsec (802.1AE)", 10.5, C["lab_st"], weight="bold")
lines(486, CRY_Y + 63, ["enlaces de campus e backbone",
                        "criptografia de camada 2, linha a linha"], 9, C["muted"], dy=15)
box(796, CRY_Y + 28, 300, 58, C["lab_bg"], C["lab_st"], r=6, sw=1.4)
txt(808, CRY_Y + 47, "IPsec", 10.5, C["lab_st"], weight="bold")
lines(808, CRY_Y + 63, ["enlaces WAN entre os 3 campi",
                        "sobre MPLS L3VPN + overlay SD-WAN"], 9, C["muted"], dy=15)

box(1130, CRY_Y, 300, CRY_H, C["srv_bg"], C["srv_st"], sw=1.8)
txt(1146, CRY_Y + 26, "TLS 1.3 NAS APLICAÇÕES", 11.5, C["srv_st"], weight="bold")
lines(1146, CRY_Y + 46, ["web institucional, dashboards,",
                         "APIs e transferências de dados",
                         "certificados da PKI institucional"], 9.5, C["muted"], dy=16)

box(1450, CRY_Y, 320, CRY_H, C["lab_bg"], C["lab_st"], sw=2.0, dash="8 5")
txt(1466, CRY_Y + 24, "★ PONTO DE INOVAÇÃO", 11, C["lab_st"], weight="bold")
lines(1466, CRY_Y + 44, ["A pesquisa do Lab 01 vira serviço de",
                         "produção: as chaves QKD passam a",
                         "proteger os enlaces do próprio campus",
                         "(MACsec) e da WAN entre os campi."], 9, C["ink"], dy=15)

# ================================================================ LEGENDA
LY = 1195
leg = [("Caminho comum — cadeia completa de inspeção", C["l_com"], None),
       ("Caminho Science DMZ — sem firewall stateful (R-04)", C["l_dmz"], "9 5"),
       ("Espelhamento e telemetria — fora do caminho de dados", C["l_tel"], "6 4"),
       ("Chaves quânticas (QKD) do KMS do Lab 01", C["l_kms"], None)]
lx = 30
for t, c, d in leg:
    line(lx, LY - 4, lx + 30, LY - 4, c, 3.4, dash=d)
    txt(lx + 38, LY, t, 10.5, C["muted"])
    lx += len(t) * 5.5 + 78
txt(W - 30, LY, "VLANs, sub-redes e decisões conforme 08-parametros-congelados.md §4 e §7",
    10.5, C["faint"], anchor="end")

add("</svg>")

out = "/Users/jpbelga/fun/faculdade/redes/diagramas/arquitetura-seguranca.svg"
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w").write("\n".join(s))
print("ok ->", out)
