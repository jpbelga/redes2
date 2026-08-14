/*
 * Gerador da Apresentação Final — PCS3724 Redes II
 * Campus da Lapa · Escola de Engenharia de Computação (EEC)
 * Saída: Apresentacao-Final-PCS3724.pptx  (11 slides, fundo claro)
 */
const pptxgen = require("pptxgenjs");
const path = require("path");

const DIR = "/Users/jpbelga/fun/faculdade/redes";
const OUT = path.join(DIR, "Apresentacao-Final-PCS3724.pptx");

// ---------------------------------------------------------------- paleta
const C = {
  bg: "FFFFFF",
  ink: "0F172A",
  body: "334155",
  muted: "64748B",
  line: "D7DEE8",
  panel: "F4F7FA",
  panel2: "EEF3F9",
  blue: "1D4ED8",
  sky: "0284C7",
  purple: "6D28D9",
  green: "15803D",
  orange: "B45309",
  orange2: "EA580C",
  red: "B91C1C",
  tintBlue: "EFF5FE",
  tintPurple: "F5F1FE",
  tintGreen: "EFF8F1",
  tintOrange: "FDF4EA",
  tintRed: "FDF1F1",
};

const F = { head: "Cambria", body: "Calibri" };

const W = 13.33, H = 7.5;
const M = 0.55;            // margem lateral
const CW = W - 2 * M;      // largura útil = 12.23

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.author = "Grupo PCS3724 — Campus Lapa";
pres.company = "Escola Politécnica da USP";
pres.subject = "Projeto de Rede do Campus da Lapa";
pres.title = "Apresentação Final — PCS3724 Redes II";

function newSlide() {
  const s = pres.addSlide();
  s.background = { color: C.bg };
  return s;
}

// título padrão (sem barras nem linhas de acento)
function title(s, txt, sub) {
  s.addText(txt, {
    x: M, y: 0.38, w: CW, h: 0.68,
    fontFace: F.head, fontSize: 34, bold: true, color: C.ink,
    align: "left", valign: "middle", margin: 0,
  });
  if (sub) {
    s.addText(sub, {
      x: M, y: 1.05, w: CW, h: 0.32,
      fontFace: F.body, fontSize: 14, color: C.muted,
      align: "left", valign: "middle", margin: 0,
    });
  }
}

// cartão base
function card(s, o) {
  s.addShape(pres.ShapeType.roundRect, {
    x: o.x, y: o.y, w: o.w, h: o.h,
    rectRadius: 0.06,
    fill: { color: o.fill || C.panel },
    line: { color: o.lineColor || C.line, width: 1 },
  });
}

// disco com rótulo curto
function badge(s, o) {
  s.addShape(pres.ShapeType.ellipse, {
    x: o.x, y: o.y, w: o.d, h: o.d,
    fill: { color: o.color },
    line: { color: o.color, width: 1 },
  });
  s.addText(o.text, {
    x: o.x, y: o.y, w: o.d, h: o.d,
    fontFace: F.body, fontSize: o.fs || 12, bold: true, color: "FFFFFF",
    align: "center", valign: "middle", margin: 0,
  });
}

// callout numérico grande
function stat(s, o) {
  card(s, { x: o.x, y: o.y, w: o.w, h: o.h, fill: o.fill || C.panel });
  s.addText(o.value, {
    x: o.x + 0.12, y: o.y + 0.08, w: o.w - 0.24, h: (o.h - 0.16) * 0.55,
    fontFace: F.head, fontSize: o.fs || 30, bold: true, color: o.color || C.blue,
    align: "center", valign: "bottom", margin: 0,
  });
  s.addText(o.label, {
    x: o.x + 0.1, y: o.y + 0.08 + (o.h - 0.16) * 0.55, w: o.w - 0.2, h: (o.h - 0.16) * 0.45,
    fontFace: F.body, fontSize: o.lfs || 11.5, color: C.muted,
    align: "center", valign: "top", margin: 0,
  });
}

// cartão com cabeçalho e corpo
function panel(s, o) {
  card(s, { x: o.x, y: o.y, w: o.w, h: o.h, fill: o.fill || C.panel, lineColor: o.lineColor });
  const px = o.x + 0.22;
  const pw = o.w - 0.44;
  let hy = o.y + 0.16;
  s.addText(o.head, {
    x: px, y: hy, w: pw, h: 0.32,
    fontFace: F.body, fontSize: o.hfs || 15, bold: true, color: o.hcolor || C.ink,
    align: "left", valign: "middle", margin: 0,
  });
  if (o.body) {
    s.addText(o.body, {
      x: px, y: hy + 0.34, w: pw, h: o.h - 0.5 - 0.16,
      fontFace: F.body, fontSize: o.bfs || 13, color: C.body,
      align: "left", valign: "top", margin: 0, lineSpacingMultiple: 1.06,
    });
  }
}

// lista de bullets dentro de uma caixa
function bullets(s, o) {
  const items = o.items.map((t, i) => ({
    text: t,
    options: {
      bullet: { indent: 14 },
      breakLine: i < o.items.length - 1,
      paraSpaceAfter: o.spaceAfter === undefined ? 7 : o.spaceAfter,
    },
  }));
  s.addText(items, {
    x: o.x, y: o.y, w: o.w, h: o.h,
    fontFace: F.body, fontSize: o.fs || 13, color: o.color || C.body,
    align: "left", valign: "top", margin: 0, lineSpacingMultiple: 1.05,
  });
}

// imagem de diagrama com moldura, preservando proporção
function diagram(s, file, box) {
  const AR = { // largura / altura
    "topologia-campus-lapa.png": 3000 / 2200,
    "topologia-man-wan.png": 3000 / 2000,
    "arquitetura-seguranca.png": 3000 / 2042,
  }[file];
  let w = box.w, h = w / AR;
  if (h > box.h) { h = box.h; w = h * AR; }
  const x = box.x + (box.w - w) / 2;
  const y = box.y + (box.h - h) / 2;
  s.addShape(pres.ShapeType.rect, {
    x: x - 0.045, y: y - 0.045, w: w + 0.09, h: h + 0.09,
    fill: { color: "FFFFFF" }, line: { color: C.line, width: 1 },
  });
  s.addImage({ path: path.join(DIR, "diagramas", file), x, y, w, h });
  return { x, y, w, h };
}

/* =====================================================================
   SLIDE 1 — CAPA
   ===================================================================== */
{
  const s = newSlide();
  s.addText("ESCOLA POLITÉCNICA DA USP  ·  PCS3724 — REDES II  ·  2026", {
    x: 0.65, y: 0.72, w: 7.1, h: 0.3,
    fontFace: F.body, fontSize: 12.5, bold: true, color: C.sky,
    charSpacing: 1.4, align: "left", valign: "middle", margin: 0,
  });
  s.addText("Projeto de Rede do\nCampus da Lapa", {
    x: 0.65, y: 1.12, w: 7.1, h: 1.85,
    fontFace: F.head, fontSize: 42, bold: true, color: C.ink,
    align: "left", valign: "middle", margin: 0, lineSpacingMultiple: 1.0,
  });
  s.addText("Escola de Engenharia de Computação (EEC) — apresentação final", {
    x: 0.65, y: 3.05, w: 7.1, h: 0.34,
    fontFace: F.body, fontSize: 16.5, color: C.body, align: "left", valign: "middle", margin: 0,
  });
  s.addText("Cabeamento estruturado · LAN e VLANs · MAN/WAN · segurança · operação e inovação", {
    x: 0.65, y: 3.42, w: 7.1, h: 0.32,
    fontFace: F.body, fontSize: 13, color: C.muted, align: "left", valign: "middle", margin: 0,
  });
  s.addText("São Paulo · agosto de 2026", {
    x: 0.65, y: 3.82, w: 7.1, h: 0.32,
    fontFace: F.body, fontSize: 13, bold: true, color: C.sky, align: "left", valign: "middle", margin: 0,
  });

  // painel de números — 2 colunas × 3 linhas
  const st = [
    ["468", "pontos de rede cabeados", C.blue],
    ["31", "switches de 16/24/48 portas", C.purple],
    ["53", "APs 802.11ax (Wi-Fi 6)", C.green],
    ["31", "VLANs em 4 classes de QoS", C.orange],
    ["13", "lances de backbone vertical", C.sky],
    ["10 Gbps", "caminho internacional dedicado", C.red],
  ];
  const sx = [8.15, 10.45], sy = [1.12, 2.52, 3.92], sw = 2.2, sh = 1.28;
  st.forEach((d, i) => {
    stat(s, {
      x: sx[i % 2], y: sy[Math.floor(i / 2)], w: sw, h: sh,
      value: d[0], label: d[1], color: d[2],
      fs: d[0].length > 3 ? 21 : 30, lfs: 10.5,
    });
  });

  // equipe
  const team = [
    ["Leonardo Dias do Carmo", "NUSP 14588256", "Lab 01 — Redes Quânticas", C.purple],
    ["João Pedro Londe F. Belga", "NUSP 14747260", "Lab 02 — Modelagem Climática", C.green],
    ["Leonardo Santos de Camargo", "NUSP 14615266", "Lab 03 — Telemedicina Robótica", C.red],
    ["Pedro Sarmento Lins", "NUSP 14603627", "Lab 04 — IoT e Cidades Inteligentes", C.orange],
  ];
  const tw = 2.87, tgap = 0.19;
  team.forEach((t, i) => {
    const x = 0.65 + i * (tw + tgap);
    card(s, { x, y: 5.62, w: tw, h: 1.16, fill: C.panel });
    s.addText(t[0], {
      x: x + 0.16, y: 5.74, w: tw - 0.32, h: 0.3,
      fontFace: F.body, fontSize: 12.5, bold: true, color: C.ink, margin: 0, valign: "middle",
    });
    s.addText(t[1], {
      x: x + 0.16, y: 6.04, w: tw - 0.32, h: 0.26,
      fontFace: F.body, fontSize: 11, color: C.muted, margin: 0, valign: "middle",
    });
    s.addText(t[2], {
      x: x + 0.16, y: 6.3, w: tw - 0.32, h: 0.3,
      fontFace: F.body, fontSize: 11, bold: true, color: t[3], margin: 0, valign: "middle",
    });
  });

  s.addNotes(
    "APRESENTA: Leonardo Dias do Carmo (slides 1 a 3 — 5 min).\n\n" +
    "Abertura (30 s): projeto de rede do novo campus da Lapa da Escola de Engenharia de Computação, " +
    "disciplina PCS3724 Redes II. Apresentar os quatro integrantes e dizer que cada um respondeu por um " +
    "laboratório de pesquisa, mas que a apresentação é dividida por PARTE DO PROJETO, não por laboratório.\n\n" +
    "Números da capa (use como fio condutor da apresentação inteira): 468 pontos cabeados (base + 20% de " +
    "escalabilidade), 31 switches restritos a 16/24/48 portas, 53 APs Wi-Fi 6, 31 VLANs mapeadas em 4 classes " +
    "de serviço, 13 lances de backbone vertical e um caminho internacional dedicado de 10 Gbps.\n\n" +
    "Roteiro: laboratórios e QoS (Leonardo Dias), cabeamento (João Pedro), projeto lógico das LANs " +
    "(Leonardo Camargo), MAN/WAN e segurança (Pedro), fechando com modus-operandi e inovação.\n\n" +
    "Tempo total: 20 minutos, 5 minutos por integrante."
  );
}

/* =====================================================================
   SLIDE 2 — VISÃO GERAL DOS LABORATÓRIOS
   ===================================================================== */
{
  const s = newSlide();
  title(s, "Os quatro laboratórios de pesquisa",
    "2º andar do Prédio Acadêmico 2 — Pesquisa e Extensão · 3 locais técnicos · piso elevado · IPv6 nativo · 2 × switch de acesso 48p 10GBASE-T em CAT 6A");

  const labs = [
    {
      n: "01", color: C.purple, tint: C.tintPurple,
      name: "Redes Quânticas",
      resp: "Leonardo Dias do Carmo",
      lines: [
        "QKD — resiliência do protocolo criptográfico conforme distância e atenuação; QBER máximo de 11%.",
        "Roteamento para repetidores quânticos e redes híbridas com SDN sobre WDM: network slicing de bits e qubits na mesma fibra.",
        "Fótons atenuados, detectores SPAD, FPGA, bobinas de fibra escura de 20 a 100 km, PTP e KMS.",
      ],
      intl: false,
    },
    {
      n: "02", color: C.green, tint: C.tintGreen,
      name: "Monitoramento e Modelagem Climática",
      resp: "João Pedro Londe Franco Belga",
      lines: [
        "Telemetria contínua de sensores oceânicos, pré-processada nas estações do laboratório.",
        "Modelos numéricos executados no cluster HPC CPU/GPU do Data Center, a 110 m do prédio; dashboards de séries históricas na intranet.",
        "Estações com IPv6 nativo; exige 10 Gbps e atraso local abaixo de 1 ms, com perda zero.",
      ],
      intl: true,
    },
    {
      n: "03", color: C.red, tint: C.tintRed,
      name: "Telemedicina e Cirurgia Robótica",
      resp: "Leonardo Santos de Camargo",
      lines: [
        "Vídeo cirúrgico UHD 4K/8K de baixíssima latência, 25 a 50 Mbps por câmera (SRT/WebRTC com FEC e ARQ).",
        "Teleoperação háptica intercontinental: comando dos EUA, braço robótico no Brasil, retorno de força.",
        "Multi-homing em cabos submarinos distintos, failover de sessão e borda com LLQ e codificação em FPGA.",
      ],
      intl: true,
    },
    {
      n: "04", color: C.orange, tint: C.tintOrange,
      name: "IoT em Larga Escala e Cidades Inteligentes",
      resp: "Pedro Sarmento Lins",
      lines: [
        "Redes sensoras urbanas densas: bueiros, qualidade do ar, iluminação e integridade estrutural.",
        "ITS e comunicação V2X — semáforos adaptativos e alertas de acidente, com perda zero absoluta; satélites LEO para áreas remotas.",
        "LoRaWAN e NB-IoT nos tetos, fog computing e brokers MQTT/CoAP no edge cloud Kubernetes.",
      ],
      intl: false,
    },
  ];

  const cw = (CW - 0.3) / 2, ch = 2.18;
  labs.forEach((L, i) => {
    const x = M + (i % 2) * (cw + 0.3);
    const y = 1.52 + Math.floor(i / 2) * (ch + 0.22);
    card(s, { x, y, w: cw, h: ch, fill: L.tint, lineColor: L.color });
    badge(s, { x: x + 0.2, y: y + 0.18, d: 0.46, text: L.n, color: L.color, fs: 14 });
    s.addText(`Lab ${L.n} — ${L.name}`, {
      x: x + 0.76, y: y + 0.16, w: cw - 0.96, h: 0.3,
      fontFace: F.body, fontSize: 15, bold: true, color: L.color, margin: 0, valign: "middle",
    });
    s.addText(L.resp + (L.intl ? "   ·   COLABORAÇÃO INTERNACIONAL" : ""), {
      x: x + 0.76, y: y + 0.45, w: cw - 0.96, h: 0.24,
      fontFace: F.body, fontSize: 10.5, bold: L.intl, color: L.intl ? C.orange2 : C.muted,
      margin: 0, valign: "middle",
    });
    bullets(s, {
      x: x + 0.24, y: y + 0.78, w: cw - 0.48, h: ch - 0.92,
      items: L.lines, fs: 11.5, spaceAfter: 4,
    });
  });

  card(s, { x: M, y: 6.2, w: CW, h: 0.78, fill: C.tintBlue, lineColor: C.sky });
  s.addText([
    { text: "Colaboração internacional exigida em pelo menos dois laboratórios: ", options: { bold: true, color: C.ink } },
    { text: "o Lab 02 troca grandes bases climáticas históricas com institutos parceiros no exterior e o Lab 03 opera cirurgia robótica Brasil ↔ EUA — ambos por um caminho acadêmico dedicado de 10 Gbps (RNP/ANSP → Internet2 / GÉANT), separado do trânsito comercial.", options: { color: C.body } },
  ], {
    x: M + 0.22, y: 6.28, w: CW - 0.44, h: 0.62,
    fontFace: F.body, fontSize: 12.5, align: "left", valign: "middle", margin: 0, lineSpacingMultiple: 1.02,
  });

  s.addNotes(
    "APRESENTA: Leonardo Dias do Carmo (slide 2 de 3 dele).\n\n" +
    "Pontos de fala:\n" +
    "1) São QUATRO laboratórios, não cinco: o enunciado dimensionou o 2º andar do Acadêmico 2 para grupos de " +
    "5 alunos, com a regra de 1 laboratório por aluno; este grupo tem 4 integrantes.\n" +
    "2) Todos os quatro ocupam o 2º andar do Prédio Acadêmico 2 (Pesquisa e Extensão) — o único prédio com " +
    "IPv6 NATIVO, com piso elevado e servido por 2 switches de acesso de 48 portas 10GBASE-T sobre CAT 6A.\n" +
    "3) Percorrer os quatro pela frente de pesquisa, em 20 segundos cada. Não ler o slide inteiro.\n" +
    "4) Fechar pelo requisito de colaboração internacional: Labs 02 e 03. É esse requisito que justifica o " +
    "circuito internacional de 10 Gbps e o multi-homing em cabos submarinos distintos, que voltam no slide 8.\n\n" +
    "Se perguntarem: os requisitos de cada laboratório são exatamente o que gera as 4 classes de serviço do " +
    "próximo slide — o QoS não foi escolhido no vazio, ele foi derivado da pesquisa."
  );
}

/* =====================================================================
   SLIDE 3 — TABELA DE QoS
   ===================================================================== */
{
  const s = newSlide();
  title(s, "As 4 Classes de Serviço da EEC",
    "Todo o tráfego do campus — dos laboratórios de pesquisa às demais atividades — foi unificado em quatro classes, da maior para a menor prioridade");

  const hdr = (t) => ({
    text: t,
    options: { bold: true, color: "FFFFFF", fill: { color: C.ink }, fontSize: 13, align: "left", valign: "middle" },
  });
  const cel = (t, o = {}) => ({
    text: t,
    options: Object.assign({ fontSize: 12.5, color: C.body, valign: "middle", align: "left" }, o),
  });

  const rows = [
    [hdr("Classe de serviço"), hdr("Aplicações associadas"), hdr("Vazão"), hdr("Atraso máximo"), hdr("Perda tolerável")],
    [
      cel("1 — Crítica", { bold: true, color: C.red, fontSize: 13.5 }),
      cel("Controle robótico (Lab 03) e alertas de segurança V2X (Lab 04)"),
      cel("Baixa — até 2 Mbps"),
      cel("< 5 ms local  ·  < 80 ms intercontinental"),
      cel("0% — zero tolerância", { bold: true, color: C.red }),
    ],
    [
      cel("2 — Tempo Real", { bold: true, color: C.orange, fontSize: 13.5 }),
      cel("Vídeo cirúrgico 4K (Lab 03) e sincronização/controle SDN (Lab 01)"),
      cel("Alta — 25 a 50 Mbps"),
      cel("< 20 ms local  ·  < 100 ms intercontinental"),
      cel("< 0,1%"),
    ],
    [
      cel("3 — Dados em Lote", { bold: true, color: C.blue, fontSize: 13.5 }),
      cel("Lab ↔ cluster HPC e transferências internacionais (Lab 02); chaves QKD (Lab 01)"),
      cel("Altíssima — até 1 Gbps"),
      cel("< 1 ms local  ·  < 15 s internacional"),
      cel("0% — integridade das bases"),
    ],
    [
      cel("4 — Serviços Gerais", { bold: true, color: C.green, fontSize: 13.5 }),
      cel("Sensores urbanos (Lab 04), dashboards de intranet (Lab 02), web e serviços institucionais"),
      cel("Baixa por dispositivo (Kbps)"),
      cel("< 1 s sensores  ·  < 2 s web"),
      cel("< 5% sensores  ·  < 1% web"),
    ],
  ];

  s.addTable(rows, {
    x: M, y: 1.62, w: CW,
    colW: [2.05, 3.85, 1.95, 2.55, 1.83],
    rowH: [0.4, 0.7, 0.7, 0.7, 0.7],
    border: { type: "solid", color: C.line, pt: 1 },
    fill: { color: "FFFFFF" },
    fontFace: F.body,
    margin: [5, 9, 5, 9],
    autoPage: false,
  });

  const nw = (CW - 0.28) / 2;
  panel(s, {
    x: M, y: 5.22, w: nw, h: 1.72, fill: C.tintRed, lineColor: C.red,
    head: "EF é exclusivo da Classe 1", hcolor: C.red, hfs: 14,
    body: "Só as VLANs 101 (LAB01-CTRL), 121 (LAB03-HAPTICO) e 131 (LAB04-V2X) recebem DSCP EF — tráfego de suporte à vida e de segurança física. O VoIP ficou em AF41: seu limite ITU de 150 ms está duas ordens de grandeza acima dos 5 ms da Classe 1, e em EF ele disputaria fila com o comando de parada de um bisturi robótico.",
    bfs: 12,
  });
  panel(s, {
    x: M + nw + 0.28, y: 5.22, w: nw, h: 1.72, fill: C.tintBlue, lineColor: C.sky,
    head: "Refinamento do Lab 01 em relação à entrega de 16/06", hcolor: C.sky, hfs: 14,
    body: "Ao detalhar as VLANs, separamos o plano de CONTROLE do Lab 01 (PTP e sinalização SDN, VLAN 101, Classe 1) do plano de DADOS (instrumentação quântica, VLAN 100, Classe 2). A especificação original do laboratório já pedia < 5 ms, jitter < 500 µs e perda zero, marcados como EF — é refinamento, não contradição.",
    bfs: 12,
  });

  s.addNotes(
    "APRESENTA: Leonardo Dias do Carmo (slide 3 de 3 dele — fecha os 5 min).\n\n" +
    "Pontos de fala:\n" +
    "1) A tabela é a espinha dorsal do QoS de todo o projeto. Cada classe nasceu de um requisito real de " +
    "laboratório, e a coluna 'aplicações associadas' mostra a origem.\n" +
    "2) A pergunta mais provável da banca: 'por que a Classe 3 exige < 1 ms local, mais estrito que os < 5 ms " +
    "da Classe 1, e mesmo assim tem prioridade menor?'. RESPOSTA: os dois números medem coisas diferentes. " +
    "O < 1 ms do Lab 02 é um enlace LOCAL, curto e dedicado, atendido pela FÍSICA do caminho (10GBASE-T em " +
    "CAT 6A, poucos saltos, 110 m de fibra que custam 0,55 µs). O < 5 ms da Classe 1 é FIM A FIM pelo campus " +
    "inteiro, onde o enfileiramento domina. Prioridade de fila resolve disputa por banda, não encurta caminho: " +
    "o HPC ganha CAMINHO, o controle robótico ganha FILA.\n" +
    "3) Mencionar espontaneamente o refinamento do Lab 01 (cartão da direita) — evita que a diferença em " +
    "relação à entrega de 16/06 pareça descuido.\n" +
    "4) Passar a palavra: 'a próxima pergunta é como o meio físico entrega esses números' — João Pedro."
  );
}

/* =====================================================================
   SLIDE 4 — CABEAMENTO HORIZONTAL
   ===================================================================== */
{
  const s = newSlide();
  title(s, "Cabeamento horizontal",
    "Da tomada de rede ao Local Técnico de cada andar · 18 locais técnicos · método da distância média geométrica com 10% de folga técnica");

  const sw = (CW - 3 * 0.22) / 4;
  [
    ["468", "pontos de rede cabeados", C.blue],
    ["+20%", "de escalabilidade sobre a base", C.purple],
    ["6.746 m", "UTP CAT 6 — 1000BASE-T", C.green],
    ["7.260 m", "F/UTP CAT 6A blindado — 10GBASE-T", C.orange],
  ].forEach((d, i) => {
    stat(s, {
      x: M + i * (sw + 0.22), y: 1.5, w: sw, h: 1.05,
      value: d[0], label: d[1], color: d[2],
      fs: d[0].length > 4 ? 24 : 30, lfs: 10.5,
    });
  });

  const lw = 6.05, rw = CW - lw - 0.28, rx = M + lw + 0.28;

  panel(s, {
    x: M, y: 2.75, w: lw, h: 1.6, fill: C.tintGreen, lineColor: C.green,
    head: "UTP CAT 6 — acesso a 1 Gbps", hcolor: C.green,
    body: "Salas de aula, biblioteca e áreas administrativas. Gigabit Ethernet é suficiente para web, ERPs, e-mail e tráfego de escritório — as aplicações de Classe 4, cujo limite é de 1 a 2 segundos por página.",
    bfs: 12.5,
  });
  panel(s, {
    x: M, y: 4.5, w: lw, h: 2.4, fill: C.tintOrange, lineColor: C.orange,
    head: "F/UTP CAT 6A blindado — acesso a 10 Gbps", hcolor: C.orange,
    body: "Cluster do Data Center e laboratórios do 2º andar do Acadêmico 2.\n\nJUSTIFICATIVA DE QoS: a blindagem mitiga interferência eletromagnética num ambiente de altíssima densidade de cabos, e o cabo entrega 10 Gbps em 500 MHz. É o que sustenta o fluxo Lab 02 ↔ cluster HPC, cujo requisito é atraso da ordem de microssegundos e perda ZERO — a Classe 3 do slide anterior.",
    bfs: 12.5,
  });

  panel(s, {
    x: rx, y: 2.75, w: rw, h: 1.6, fill: C.panel,
    head: "Rotas de passagem", hcolor: C.ink,
    body: "Administrativo, Biblioteca e Acadêmico 1: eletrocalhas suspensas no teto com canaletas aparentes descendo pelas paredes.\nData Center e 2º andar do Acadêmico 2: piso elevado — alta densidade de cabos e resfriamento.",
    bfs: 12.5,
  });

  card(s, { x: rx, y: 4.5, w: rw, h: 2.4, fill: C.panel });
  s.addText("Resumo de materiais", {
    x: rx + 0.22, y: 4.66, w: rw - 0.44, h: 0.3,
    fontFace: F.body, fontSize: 15, bold: true, color: C.ink, margin: 0, valign: "middle",
  });
  const mat = [
    ["Patch panels CAT 6", "17"],
    ["Patch panels CAT 6A blindado", "9"],
    ["Conectores keystone", "394"],
    ["Patch cords", "936"],
    ["Espelhos duplos", "234"],
    ["Eletrocalhas e canaletas", "1.543 m"],
  ];
  const matRows = mat.map(([a, b]) => ([
    { text: a, options: { fontSize: 12, color: C.body, valign: "middle" } },
    { text: b, options: { fontSize: 12, bold: true, color: C.blue, align: "right", valign: "middle" } },
  ]));
  s.addTable(matRows, {
    x: rx + 0.22, y: 5.02, w: rw - 0.44,
    colW: [(rw - 0.44) * 0.68, (rw - 0.44) * 0.32],
    rowH: 0.28,
    border: [
      { type: "none" }, { type: "none" },
      { type: "solid", color: C.line, pt: 1 }, { type: "none" },
    ],
    fontFace: F.body, margin: [2, 2, 2, 2], autoPage: false,
  });

  s.addNotes(
    "APRESENTA: João Pedro Londe Franco Belga (slides 4 a 6 — 5 min).\n\n" +
    "Pontos de fala:\n" +
    "1) 468 pontos = base de usuários e estações mais 20% de escalabilidade. A norma admite de 10 a 30%; " +
    "adotamos 20% por ser um campus novo com crescimento previsto.\n" +
    "2) Distinção que a banca costuma cobrar: PONTO CABEADO não é PORTA ATIVA. Os 468 são cabos puxados e " +
    "terminados em patch panel; 427 ficam patcheados em switch no dia 1 e 41 permanecem como reserva imediata " +
    "no painel. É isso que faz os 468 fecharem com a restrição de switches de 16, 24 ou 48 portas.\n" +
    "3) A decisão central do slide é a DUALIDADE DE MÍDIA, e ela é justificada por QoS, não por preço: CAT 6 " +
    "onde basta 1 Gbps; CAT 6A blindado apenas onde existe requisito de 10 Gbps com atraso em microssegundos " +
    "e perda zero — o cluster do Data Center e os laboratórios do 2º andar.\n" +
    "4) Método de cálculo, se perguntarem: distância média geométrica a partir do Local Técnico, " +
    "((cabo mais longo + cabo mais curto) / 2) × número de pontos × 1,1, com 10% de folga para descidas, " +
    "curvas e acomodação em rack. Tudo termina consolidado no Local Técnico do andar."
  );
}

/* =====================================================================
   SLIDE 5 — CABEAMENTO VERTICAL
   ===================================================================== */
{
  const s = newSlide();
  title(s, "Cabeamento vertical — backbone intra-prédio",
    "Estrela em dois níveis: Local Técnico de cada andar → sala de equipamentos do térreo · fibra OM4 multimodo 12F com 10GBASE-SR");

  const lw = 4.3, rx = M + lw + 0.3, rw = CW - lw - 0.3;

  card(s, { x: M, y: 1.55, w: lw, h: 2.3, fill: C.tintBlue, lineColor: C.sky });
  s.addText("13", {
    x: M + 0.2, y: 1.62, w: 1.5, h: 1.0,
    fontFace: F.head, fontSize: 60, bold: true, color: C.blue, margin: 0, align: "center", valign: "middle",
  });
  s.addText("lances de backbone\nvertical", {
    x: M + 1.72, y: 1.7, w: lw - 1.92, h: 0.85,
    fontFace: F.body, fontSize: 14, bold: true, color: C.ink, margin: 0, valign: "middle", lineSpacingMultiple: 1.0,
  });
  s.addText([
    { text: "4 ", options: { bold: true, color: C.blue } }, { text: "Administrativo   ·   ", options: { color: C.body } },
    { text: "6 ", options: { bold: true, color: C.blue } }, { text: "Acadêmico 1\n", options: { color: C.body } },
    { text: "2 ", options: { bold: true, color: C.blue } }, { text: "Acadêmico 2   ·   ", options: { color: C.body } },
    { text: "1 ", options: { bold: true, color: C.blue } }, { text: "Biblioteca", options: { color: C.body } },
  ], {
    x: M + 0.22, y: 2.68, w: lw - 0.44, h: 0.56,
    fontFace: F.body, fontSize: 12.5, margin: 0, valign: "middle", align: "left", lineSpacingMultiple: 1.05,
  });
  s.addText("O Data Center é vão livre de pavimento único — não possui cabeamento vertical.", {
    x: M + 0.22, y: 3.26, w: lw - 0.44, h: 0.5,
    fontFace: F.body, fontSize: 11.5, italic: true, color: C.muted, margin: 0, valign: "top",
  });

  panel(s, {
    x: M, y: 4.05, w: lw, h: 2.95, fill: C.panel,
    head: "Rota, terminação e materiais", hcolor: C.ink,
    body: "Shaft junto à área do elevador, adjacente ao Local Técnico em todos os andares, em eletrocalha vertical dedicada.\n\nTerminação por fusão em pigtails LC nos DIOs: 1 DIO 12F por rack de andar e 1 DIO consolidador no térreo de cada prédio.\n\nOM4 12F LSZH 382,8 m  ·  13 DIOs de andar  ·  4 DIOs consolidadores  ·  408 fusões e pigtails LC  ·  68 cordões LC-LC  ·  348 m de eletrocalha de shaft.",
    bfs: 12.5,
  });

  const qos = [
    ["Vazão", C.blue, "Os lances agregam andares inteiros — até 80 micros num andar de laboratório. A fibra permite uplinks em 10GBASE-SR sem trocar o meio quando a demanda dobrar."],
    ["Taxa de erro", C.purple, "A fibra é imune a interferência eletromagnética e opera com BER da ordem de 10 elevado a -12, o que leva a perda de pacotes praticamente nula — condição das Classes 1 e 3."],
    ["Latência", C.green, "Velocidade de propagação de 2 × 10⁸ m/s: um lance vertical típico custa cerca de 0,22 µs e a maior rota do campus, 160 m, cerca de 0,8 µs — desprezível frente aos limites da tabela ITU."],
  ];
  qos.forEach((q, i) => {
    const y = 1.55 + i * 1.5;
    card(s, { x: rx, y, w: rw, h: 1.34, fill: C.panel });
    s.addText(q[0], {
      x: rx + 0.24, y: y + 0.14, w: 1.9, h: 0.3,
      fontFace: F.body, fontSize: 15, bold: true, color: q[1], margin: 0, valign: "middle",
    });
    s.addText("justificativa de QoS", {
      x: rx + 2.1, y: y + 0.16, w: 2.2, h: 0.26,
      fontFace: F.body, fontSize: 10, color: C.muted, margin: 0, valign: "middle",
    });
    s.addText(q[2], {
      x: rx + 0.24, y: y + 0.47, w: rw - 0.48, h: 0.8,
      fontFace: F.body, fontSize: 12.5, color: C.body, margin: 0, valign: "top", lineSpacingMultiple: 1.04,
    });
  });

  card(s, { x: rx, y: 6.05, w: rw, h: 0.95, fill: C.tintOrange, lineColor: C.orange });
  s.addText([
    { text: "12 fibras por lance, apenas 2 ativas.  ", options: { bold: true, color: C.orange } },
    { text: "As 10 fibras escuras são escalabilidade acima dos 20% do projeto e redundância manobrável no próprio DIO: um rompimento é resolvido por patch cord, sem novo lançamento de cabo.", options: { color: C.body } },
  ], {
    x: rx + 0.24, y: 6.13, w: rw - 0.48, h: 0.79,
    fontFace: F.body, fontSize: 12.5, margin: 0, valign: "middle", lineSpacingMultiple: 1.02,
  });

  s.addNotes(
    "APRESENTA: João Pedro Londe Franco Belga (slide 5 de 6 dele).\n\n" +
    "Pontos de fala:\n" +
    "1) A topologia é estrela em dois níveis. Este slide é o primeiro nível: andar → térreo, 13 lances. " +
    "O Data Center não aparece porque é vão livre de pavimento único.\n" +
    "2) Fibra e não cobre, e a justificativa é inteiramente de QoS — os três cartões da direita: VAZÃO " +
    "(agregar andares inteiros), TAXA DE ERRO (imunidade a EMI e BER de 10^-12) e LATÊNCIA (0,22 µs por " +
    "lance, desprezível).\n" +
    "3) OM4 multimodo, e não monomodo, porque os lances são curtos — máximo de 44 m — e os transceivers " +
    "multimodo custam menos. Monomodo fica para as rotas externas do próximo slide.\n" +
    "4) O argumento das 10 fibras escuras é o mais forte do slide: escalabilidade E disponibilidade a custo " +
    "zero de obra, porque o duto e as fusões já foram pagos. Cada duplicação de capacidade consome só mais " +
    "um par — cabem até cinco duplicações sucessivas por lance.\n" +
    "5) Cálculo do lance, se perguntarem: (pé-direito de 4 m × número de pavimentos + 2 × 5 m de horizontal " +
    "+ 2 × 3 m de sobra de rack) × 1,1."
  );
}

/* =====================================================================
   SLIDE 6 — CABEAMENTO DE CAMPUS
   ===================================================================== */
{
  const s = newSlide();
  title(s, "Cabeamento de campus — 4 rotas em estrela",
    "Do DIO do térreo de cada prédio ao rack consolidador no Data Center · fibra monomodo OS2 12F com 10GBASE-LR · rota inteiramente subterrânea");

  const sw = (CW - 3 * 0.22) / 4;
  [
    ["4", "rotas subterrâneas em estrela", C.blue],
    ["484,8 m", "de cabo óptico OS2 12F", C.purple],
    ["340 m", "de duto de PEAD corrugado", C.green],
    ["9", "caixas de passagem em alvenaria", C.orange],
  ].forEach((d, i) => {
    stat(s, {
      x: M + i * (sw + 0.22), y: 1.5, w: sw, h: 0.95,
      value: d[0], label: d[1], color: d[2],
      fs: d[0].length > 3 ? 22 : 28, lfs: 10.5,
    });
  });

  const lw = 6.35, rx = M + lw + 0.3, rw = CW - lw - 0.3;

  const th = (t, al) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: C.ink }, fontSize: 12.5, align: al || "left", valign: "middle" } });
  const tc = (t, o = {}) => ({ text: t, options: Object.assign({ fontSize: 12.5, color: C.body, valign: "middle" }, o) });
  const routes = [
    [th("Origem (térreo)"), th("Distância linear", "right"), th("Metragem final", "right")],
    [tc("Prédio Administrativo"), tc("30 m", { align: "right" }), tc("55,2 m", { align: "right", bold: true, color: C.blue })],
    [tc("Prédio Acadêmico 1"), tc("40 m", { align: "right" }), tc("67,2 m", { align: "right", bold: true, color: C.blue })],
    [tc("Prédio Acadêmico 2", { bold: true, color: C.orange }), tc("110 m", { align: "right", bold: true, color: C.orange }), tc("151,2 m", { align: "right", bold: true, color: C.orange })],
    [tc("Biblioteca"), tc("160 m", { align: "right", bold: true, color: C.orange }), tc("211,2 m", { align: "right", bold: true, color: C.blue })],
  ];
  s.addTable(routes, {
    x: M, y: 2.55, w: lw,
    colW: [3.05, 1.7, 1.6],
    rowH: [0.42, 0.46, 0.46, 0.46, 0.46],
    border: { type: "solid", color: C.line, pt: 1 },
    fill: { color: "FFFFFF" },
    fontFace: F.body, margin: [3, 9, 3, 9], autoPage: false,
  });

  panel(s, {
    x: M, y: 5.2, w: lw, h: 1.75, fill: C.panel,
    head: "Infraestrutura da rota", hcolor: C.ink,
    body: "Rota inteiramente subterrânea, saindo dos shafts e cruzando os jardins internos. Dutos de PEAD corrugado protegem contra esmagamento, umidade e roedores; caixas de passagem em alvenaria a cada 40 m ou nas curvas — 9 caixas para 340 m de linha.\n\nCálculo: (distância linear + 10 m de subida e descida + 6 m de sobra no rack) × 1,2.",
    bfs: 12,
  });

  panel(s, {
    x: rx, y: 2.55, w: rw, h: 2.4, fill: C.tintBlue, lineColor: C.sky,
    head: "Por que OS2 monomodo — justificativa de QoS", hcolor: C.sky, hfs: 14.5,
    body: "VAZÃO E DISTÂNCIA: duas rotas ultrapassam os 100 m normativos do par trançado (Biblioteca 160 m, Acadêmico 2 110 m). O OS2 garante uplinks de 10 Gbps ou mais.\n\nIMUNIDADE: meio dielétrico, imune a EMI e a descargas atmosféricas — mandatório em rota externa. BER da ordem de 10 elevado a -12.\n\n2 fibras ativas por rota; 4 na do Acadêmico 2, que usa LAG de 2 × 10G para o Lab 02.",
    bfs: 11.5,
  });

  panel(s, {
    x: rx, y: 5.2, w: rw, h: 1.75, fill: C.tintGreen, lineColor: C.green,
    head: "8 APs 802.11ax nos jardins", hcolor: C.green, hfs: 14.5,
    body: "Jardim central de cerca de 6.400 m², cobertos por 8 APs externos em postes de 4 m. Fibra monomodo sai do Data Center até a base de cada poste; na base, uma caixa hermética converte para cobre e injeta PoE, e um lance de CAT 6A blindado com capa UV sobe até o AP. Rack e switch de fibra de 16 portas SFP dedicados no Data Center.",
    bfs: 12,
  });

  s.addNotes(
    "APRESENTA: João Pedro Londe Franco Belga (slide 6 de 6 dele — fecha os 5 min).\n\n" +
    "Pontos de fala:\n" +
    "1) Segundo nível da estrela: térreo de cada prédio → Data Center, 4 rotas. O Data Center é o centro " +
    "da estrela, e isso já antecipa a topologia lógica do slide 7.\n" +
    "2) Ler a tabela pelas duas linhas que importam: Acadêmico 2 a 110 m e Biblioteca a 160 m. As duas " +
    "ultrapassam o limite normativo de 100 m do par trançado — é isso, e não preferência, que obriga a fibra.\n" +
    "3) OS2 monomodo aqui, OM4 multimodo lá dentro: distância e lançamento externo. Meio dielétrico é " +
    "requisito de segurança elétrica em rota que cruza área aberta.\n" +
    "4) Detalhe que costuma render pergunta: a rota do Acadêmico 2 tem 4 fibras ativas, não 2, porque o LAG " +
    "de 2 × 10G para o tráfego HPC do Lab 02 exige um par por membro. Sobram 8 fibras escuras em vez de 10 — " +
    "ainda muito acima da margem de 20%, e sem lançar cabo adicional.\n" +
    "5) Fechar com os 8 APs dos jardins: fibra até o poste porque a distância passa de 100 m, conversão para " +
    "cobre só nos 5 m finais dentro da caixa hermética.\n" +
    "6) Passar a palavra para Leonardo Camargo: 'sobre esse meio físico, o projeto lógico'."
  );
}

/* =====================================================================
   SLIDE 7 — PROJETO LÓGICO DAS REDES LOCAIS
   ===================================================================== */
{
  const s = newSlide();
  s.addText("Projeto lógico das redes locais — topologia e VLANs", {
    x: M, y: 0.32, w: CW, h: 0.6,
    fontFace: F.head, fontSize: 30, bold: true, color: C.ink, align: "left", valign: "middle", margin: 0,
  });

  const box = diagram(s, "topologia-campus-lapa.png", { x: M, y: 0.98, w: 8.5, h: 6.0 });

  const rx = box.x + box.w + 0.42;
  const rw = W - M - rx;

  const items = [
    ["31 VLANs em 4 classes", C.blue,
      "Segmentadas por tipo de integrante, prédio e classe de serviço. Roteamento inter-VLAN por SVI nos 4 switches de distribuição L3, com 802.1Q e OSPF."],
    ["Endereçamento IPv4 e IPv6", C.purple,
      "142.107.0.0/18 no campus Lapa, um /21 por prédio. O Acadêmico 2 é IPv6 nativo; a integração com o mundo IPv4 é feita por NAT64 e DNS64 no Data Center."],
    ["10 VNFs e a Science DMZ", C.orange,
      "O Data Center virtualizado hospeda NGFW, NAT64/DNS64, IDS/IPS, WLC, SDN e o KMS do Lab 01. As 6 VLANs de baixo atraso desviam a cadeia por PBR."],
  ];
  let y = 1.05;
  items.forEach((it, i) => {
    const h = 1.55;
    card(s, { x: rx, y, w: rw, h, fill: C.panel });
    badge(s, { x: rx + 0.2, y: y + 0.15, d: 0.34, text: String(i + 1), color: it[1], fs: 10.5 });
    s.addText(it[0], {
      x: rx + 0.64, y: y + 0.13, w: rw - 0.84, h: 0.38,
      fontFace: F.body, fontSize: 13.5, bold: true, color: it[1], margin: 0, valign: "middle",
    });
    s.addText(it[2], {
      x: rx + 0.22, y: y + 0.55, w: rw - 0.44, h: h - 0.68,
      fontFace: F.body, fontSize: 11.5, color: C.body, margin: 0, valign: "top", lineSpacingMultiple: 1.03,
    });
    y += h + 0.18;
  });
  card(s, { x: rx, y: y, w: rw, h: 0.85, fill: C.tintBlue, lineColor: C.sky });
  s.addText("536 portas de acesso instaladas, 427 ativas no dia 1 e 41 em reserva no patch panel — 80% de ocupação.", {
    x: rx + 0.2, y: y + 0.05, w: rw - 0.4, h: 0.75,
    fontFace: F.body, fontSize: 11.5, bold: true, color: C.ink, margin: 0, valign: "middle", lineSpacingMultiple: 1.02,
  });

  s.addNotes(
    "APRESENTA: Leonardo Santos de Camargo (slide 7 — 5 min, este slide sozinho).\n\n" +
    "É o coração do trabalho: o desenho topológico único exigido pelo enunciado, mostrando de onde vem cada " +
    "grupo de micros, as tecnologias, as velocidades e a QUANTIDADE DE PORTAS por equipamento ativo.\n\n" +
    "Percorrer o diagrama DE CIMA PARA BAIXO, sem ler caixa por caixa:\n" +
    "1) ACESSO — um switch por local técnico, 18 no total, sempre de 16, 24 ou 48 portas. Destacar em " +
    "laranja o 2º andar do Acadêmico 2: 2 switches de 48 portas 10GBASE-T sobre CAT 6A, os únicos assim.\n" +
    "2) DISTRIBUIÇÃO — 1 switch L3 de 24 portas SFP+ no térreo de cada prédio, fazendo roteamento inter-VLAN " +
    "por SVI, 802.1Q e OSPF. É aqui que a VLAN vira rota.\n" +
    "3) NÚCLEO — 2 switches core L3 redundantes com VRRP e OSPF, malha leaf-spine de 40/100GbE no Data " +
    "Center e as 10 VNFs. Mostrar o LAG de 2 × 10G do Acadêmico 2, que é o caminho do HPC.\n" +
    "4) A LINHA TRACEJADA LARANJA — Science DMZ: os Labs 01, 02 e 03 desviam do firewall stateful e vão " +
    "direto ao roteador de borda. É a resposta à premissa 2d, detalhada no slide 9.\n\n" +
    "Endereçamento, se sobrar tempo ou se perguntarem: 142.107.0.0/16 dividido em quatro /18, um por campus; " +
    "dentro da Lapa um /21 por prédio. IPv6 20a1:db8::/32, hierarquia /48 por campus, /56 por prédio e /64 " +
    "por VLAN, sem exceção. O Acadêmico 2 é IPv6 puro e o Data Center é dual-stack; os demais prédios têm " +
    "prefixo reservado para migrar sem renumerar.\n\n" +
    "Dimensionamento do Wi-Fi de alunos: 1.350 alunos × 1,5 dispositivos ≈ 2.025 endereços, o que exige um " +
    "/21 — um /22 não caberia."
  );
}

/* =====================================================================
   SLIDE 8 — PROJETO LÓGICO DA REDE MAN/WAN
   ===================================================================== */
{
  const s = newSlide();
  s.addText("Projeto lógico da rede MAN / WAN", {
    x: M, y: 0.32, w: CW, h: 0.6,
    fontFace: F.head, fontSize: 30, bold: true, color: C.ink, align: "left", valign: "middle", margin: 0,
  });

  const box = diagram(s, "topologia-man-wan.png", { x: M, y: 0.98, w: 8.5, h: 6.0 });

  const rx = box.x + box.w + 0.42;
  const rw = W - M - rx;

  const items = [
    ["Malha completa em triângulo", C.red,
      "Lapa, Perdizes e Vila Mariana ligados por 3 circuitos. Com três sites a malha custa o mesmo que o anel e elimina o ponto único de falha."],
    ["EVPL + MPLS L3VPN + SD-WAN", C.purple,
      "Metro Ethernet da concessionária, MPLS L3VPN com SLA por classe e overlay SD-WAN com IPsec. BGP com as operadoras, OSPF interno."],
    ["Bandas e caminho internacional", C.blue,
      "1 Gbps para Perdizes e para Vila Mariana, 500 Mbps entre elas, 2 Gbps de Internet e 10 Gbps dedicados via RNP/ANSP para Internet2 e GÉANT."],
  ];
  let y = 1.05;
  items.forEach((it) => {
    const h = 1.55;
    card(s, { x: rx, y, w: rw, h, fill: C.panel });
    s.addText(it[0], {
      x: rx + 0.22, y: y + 0.13, w: rw - 0.44, h: 0.4,
      fontFace: F.body, fontSize: 13.5, bold: true, color: it[1], margin: 0, valign: "middle",
    });
    s.addText(it[2], {
      x: rx + 0.22, y: y + 0.55, w: rw - 0.44, h: h - 0.68,
      fontFace: F.body, fontSize: 11.5, color: C.body, margin: 0, valign: "top", lineSpacingMultiple: 1.03,
    });
    y += h + 0.18;
  });
  card(s, { x: rx, y: y, w: rw, h: 0.85, fill: C.tintRed, lineColor: C.red });
  s.addText("DiffServ fim a fim: EF em LLQ com policer (5%), AF41 (30%), AF31/AF21 (38%), AF11/BE (25%) e CS6 (2%).", {
    x: rx + 0.2, y: y + 0.05, w: rw - 0.4, h: 0.75,
    fontFace: F.body, fontSize: 11.5, bold: true, color: C.ink, margin: 0, valign: "middle", lineSpacingMultiple: 1.02,
  });

  s.addNotes(
    "APRESENTA: Pedro Sarmento Lins (slides 8 e 9 — 5 min).\n\n" +
    "Pontos de fala:\n" +
    "1) TOPOLOGIA — malha completa entre os três campi. Justificativa: com 3 sites, a malha custa 3 circuitos, " +
    "exatamente o mesmo que um anel, e elimina o ponto único de falha. O requisito que força isso é a sessão " +
    "cirúrgica do Lab 03, que não pode cair.\n" +
    "2) TECNOLOGIA — a premissa exige serviço de concessionária: Metro Ethernet EVPL como transporte, MPLS " +
    "L3VPN com SLA contratado POR CLASSE e um overlay SD-WAN com IPsec por cima. As três camadas se " +
    "complementam: o EVPL dá o meio, o L3VPN dá o SLA contratual e a SD-WAN dá a decisão em tempo real, com " +
    "comutação abaixo de 150 ms usando BFD.\n" +
    "3) BANDAS — 1 G, 1 G e 500 M no triângulo; 2 Gbps de Internet centralizados na Lapa com contingência por " +
    "Perdizes; e o número que importa: 10 Gbps acadêmicos dedicados via RNP/ANSP para Internet2 e GÉANT, em " +
    "caminho FÍSICO E LÓGICO separado do trânsito comercial.\n" +
    "4) MULTI-HOMING — dois provedores de trânsito internacional em cabos submarinos DISTINTOS (Monet e " +
    "EllaLink). É descorrelação de risco geográfico, não redundância de fachada.\n" +
    "5) A tabela DiffServ no rodapé do diagrama é o item 5c, cobrado nominalmente: as 4 classes mapeadas em " +
    "PHB, DSCP, CoS 802.1p, fila, banda e política de descarte, somando 100%.\n\n" +
    "Cuidado obrigatório se perguntarem: a Classe 1 é de baixa vazão, até 2 Mbps, e a LLQ PRECISA de policer " +
    "para que o EF não consuma a banda das outras filas."
  );
}

/* =====================================================================
   SLIDE 9 — SOLUÇÃO DE SEGURANÇA
   ===================================================================== */
{
  const s = newSlide();
  s.addText("Solução de segurança — dois caminhos de saída", {
    x: M, y: 0.32, w: CW, h: 0.6,
    fontFace: F.head, fontSize: 30, bold: true, color: C.ink, align: "left", valign: "middle", margin: 0,
  });

  const box = diagram(s, "arquitetura-seguranca.png", { x: M, y: 0.98, w: 8.5, h: 6.0 });

  const rx = box.x + box.w + 0.42;
  const rw = W - M - rx;

  const items = [
    ["A exceção é cirúrgica", C.blue,
      "24 das 31 VLANs (77%) mantêm inspeção stateful completa: anti-DDoS, IPS em linha, NGFW como VNF e WAF. Só 6 VLANs desviam a cadeia."],
    ["O que substitui o firewall", C.orange,
      "ACL sem estado em hardware na borda, IDS passivo out-of-band por espelhamento, 802.1X com EAP-TLS, segurança no host e TLS na aplicação."],
    ["Chaves quânticas nos enlaces", C.purple,
      "MACsec no campus e IPsec na WAN, com chaves fornecidas por API pelo KMS de distribuição quântica do Lab 01."],
  ];
  let y = 1.05;
  items.forEach((it) => {
    const h = 1.55;
    card(s, { x: rx, y, w: rw, h, fill: C.panel });
    s.addText(it[0], {
      x: rx + 0.22, y: y + 0.13, w: rw - 0.44, h: 0.4,
      fontFace: F.body, fontSize: 13.5, bold: true, color: it[1], margin: 0, valign: "middle",
    });
    s.addText(it[2], {
      x: rx + 0.22, y: y + 0.55, w: rw - 0.44, h: h - 0.68,
      fontFace: F.body, fontSize: 11.5, color: C.body, margin: 0, valign: "top", lineSpacingMultiple: 1.03,
    });
    y += h + 0.18;
  });
  card(s, { x: rx, y: y, w: rw, h: 0.85, fill: C.tintOrange, lineColor: C.orange });
  s.addText("Um firewall stateful é UM mecanismo de segurança, não A segurança: tirá-lo do caminho não remove o controle, transfere-o.", {
    x: rx + 0.2, y: y + 0.05, w: rw - 0.4, h: 0.75,
    fontFace: F.body, fontSize: 11, bold: true, color: C.ink, margin: 0, valign: "middle", lineSpacingMultiple: 1.0,
  });

  s.addNotes(
    "APRESENTA: Pedro Sarmento Lins (slide 9 de 2 dele — fecha os 5 min).\n\n" +
    "ESTE SLIDE ENFRENTA A PREMISSA 2d DE FRENTE. Não passar por cima.\n\n" +
    "1) A TENSÃO — o enunciado diz ao mesmo tempo 'há grande preocupação com segurança' e 'os laboratórios de " +
    "banda larga e baixo atraso NÃO poderão estar ligados a firewalls tradicionais'. Parece contradição; não é.\n" +
    "2) POR QUE O FIREWALL É INCOMPATÍVEL, tecnicamente: a latência de um NGFW com DPI VARIA com a ocupação " +
    "da tabela de estado — e é a variabilidade (jitter), não a média, que mata o comando háptico, cujo " +
    "requisito é jitter < 1 ms e perda 0% absoluto. Para o vídeo 4K a inspeção é inútil, porque o fluxo é " +
    "criptografado ponta a ponta. Para o HPC do Lab 02, o NGFW descarta em micro-rajada e colapsa a janela " +
    "de congestionamento do TCP de alto produto banda-atraso. E, em série, o firewall é mais um ponto único " +
    "de falha numa sessão cirúrgica.\n" +
    "3) A SOLUÇÃO — Science DMZ, arquitetura de referência da ESnet: ACL SEM ESTADO em hardware a taxa de " +
    "linha (custo zero de latência), IDS PASSIVO out-of-band que analisa uma cópia espelhada, autenticação " +
    "forte no endpoint com 802.1X/EAP-TLS e certificado, segurança no host e criptografia fim a fim.\n" +
    "4) O NÚMERO QUE FECHA O ARGUMENTO: a exceção cobre 6 de 31 VLANs, 19%. Vinte e quatro VLANs, 77%, " +
    "continuam com inspeção stateful completa. É o princípio do menor privilégio aplicado à própria exceção, " +
    "registrado como exceção formal EXC-01 na política de segurança.\n" +
    "5) Fechar com o ponto de inovação: as chaves do MACsec e do IPsec vêm do KMS de QKD do Lab 01 — a " +
    "pesquisa do campus protege a rede do campus."
  );
}

/* =====================================================================
   SLIDE 10 — MODUS-OPERANDI
   ===================================================================== */
{
  const s = newSlide();
  title(s, "Modus-operandi — como a rede opera",
    "Operação centralizada no NOC/SOC do Data Center e o percurso verificável de um pacote, salto a salto");

  const ow = (CW - 2 * 0.25) / 3;
  const ops = [
    ["NOC no Data Center", C.blue, "20 operadores do CPD: N1 de vigilância 24×7 em 3 turnos, N2 especialista com sobreaviso e N3 de engenharia e capacidade."],
    ["Gerência out-of-band", C.purple, "VLAN 500 marcada CS6, com 2% de banda garantida e sem descarte: o NOC continua enxergando os 31 switches mesmo com a rede de dados congestionada."],
    ["Severidade pela classe", C.orange, "S1 é definido pelo DSCP afetado, não pelo volume de reclamações: 1 Mbps háptico na VLAN 121 vale S1; 300 alunos sem Wi-Fi na VLAN 301 vale S4."],
  ];
  ops.forEach((o, i) => {
    const x = M + i * (ow + 0.25);
    card(s, { x, y: 1.5, w: ow, h: 1.12, fill: C.panel });
    s.addText(o[0], {
      x: x + 0.2, y: 1.58, w: ow - 0.4, h: 0.3,
      fontFace: F.body, fontSize: 13.5, bold: true, color: o[1], margin: 0, valign: "middle",
    });
    s.addText(o[2], {
      x: x + 0.2, y: 1.9, w: ow - 0.4, h: 0.65,
      fontFace: F.body, fontSize: 11.5, color: C.body, margin: 0, valign: "top", lineSpacingMultiple: 1.03,
    });
  });

  s.addText("PERCURSO A  —  estação IPv6-only do Lab 02  →  cluster HPC no Data Center   ·   requisito: atraso local < 1 ms, jitter nulo, perda zero", {
    x: M, y: 2.76, w: CW, h: 0.3,
    fontFace: F.body, fontSize: 12.5, bold: true, color: C.ink, charSpacing: 0.3, margin: 0, valign: "middle",
  });

  const hops = [
    ["Estação de modelagem", C.green, "VLAN 110 · IPv6 nativo por DHCPv6 stateful · autenticada por 802.1X/EAP-TLS, VLAN atribuída pelo RADIUS"],
    ["Switch de acesso 48p", C.blue, "10GBASE-T sobre F/UTP CAT 6A · fronteira de confiança: classifica e MARCA AF31 / CoS 3 · MTU 9000"],
    ["Vertical + campus", C.purple, "OM4 10GBASE-SR (44 m) e OS2 em LAG 2 × 10GBASE-LR (151,2 m) · MACsec com chave do KMS/QKD"],
    ["Distribuição e core L3", C.orange, "OSPFv3 e VRRP · confia o DSCP · ACL sem estado em hardware · cópia espelhada para o IDS passivo"],
    ["Spine, leaf e cluster", C.red, "Malha 40/100GbE com ECMP · entrega na VLAN 210 (DC-HPC), sub-rede 20a1:db8:0:0404::/64"],
  ];
  const hw = 2.28, gap = 0.17, pitch = hw + gap;
  hops.forEach((h, i) => {
    const x = M + i * pitch;
    card(s, { x, y: 3.12, w: hw, h: 1.68, fill: C.panel2 });
    badge(s, { x: x + 0.14, y: 3.22, d: 0.32, text: String(i + 1), color: h[1], fs: 10 });
    s.addText(h[0], {
      x: x + 0.52, y: 3.2, w: hw - 0.66, h: 0.36,
      fontFace: F.body, fontSize: 12, bold: true, color: h[1], margin: 0, valign: "middle",
    });
    s.addText(h[2], {
      x: x + 0.16, y: 3.62, w: hw - 0.32, h: 1.08,
      fontFace: F.body, fontSize: 10.5, color: C.body, margin: 0, valign: "top", lineSpacingMultiple: 1.02,
    });
    if (i < hops.length - 1) {
      s.addShape(pres.ShapeType.rightArrow, {
        x: x + hw + 0.025, y: 3.86, w: 0.12, h: 0.2,
        fill: { color: C.muted }, line: { color: C.muted, width: 0.5 },
      });
    }
  });

  const bw = (CW - 3 * 0.22) / 4;
  [
    ["≈ 1,1 µs", "propagação óptica total", C.sky],
    ["≈ 6 µs", "serialização em 5 enlaces a 10 G", C.purple],
    ["≈ 25 µs", "comutação em 5 elementos ativos", C.orange],
    ["≈ 30–35 µs", "TOTAL contra um requisito de 1 ms", C.green],
  ].forEach((d, i) => {
    stat(s, {
      x: M + i * (bw + 0.22), y: 4.96, w: bw, h: 0.98,
      value: d[0], label: d[1], color: d[2], fs: 21, lfs: 10.5,
    });
  });

  card(s, { x: M, y: 6.08, w: CW, h: 0.88, fill: C.tintGreen, lineColor: C.green });
  s.addText([
    { text: "Margem de mais de uma ordem de grandeza, e ela não vem de mágica: ", options: { bold: true, color: C.green } },
    { text: "vem de CAT 6A e 10GBASE-T até a estação, de apenas 5 elementos ativos entre a estação e o cluster, da fila CBWFQ com banda garantida e da ausência de firewall stateful no caminho — que sozinho acrescentaria dezenas a centenas de microssegundos e, pior, jitter variável com a carga da tabela de estado.", options: { color: C.body } },
  ], {
    x: M + 0.22, y: 6.15, w: CW - 0.44, h: 0.74,
    fontFace: F.body, fontSize: 12, align: "left", valign: "middle", margin: 0, lineSpacingMultiple: 1.02,
  });

  s.addNotes(
    "APRESENTA: fecho a quatro — sugestão de 30 s por integrante, ou quem abriu fecha (Leonardo Dias).\n\n" +
    "ESCOPO: modus-operandi NÃO é o método de trabalho do grupo. É como a rede opera em regime depois de " +
    "construída: quem a opera, com quais ferramentas, sob quais processos e por qual caminho um pacote " +
    "efetivamente trafega.\n\n" +
    "1) OPERAÇÃO — 20 funcionários do CPD, que é o número do enunciado, organizados em N1 24×7 (o pico de " +
    "usuários é diurno, mas os fluxos de pesquisa são noturnos, por causa do fuso dos parceiros), N2 " +
    "especialista com sobreaviso e N3 de engenharia.\n" +
    "2) MONITORAMENTO — a stack Grafana/Prometheus que o Lab 01 já usa para medir QBER foi PROMOVIDA a " +
    "sistema institucional, com Prometheus e gNMI para dispositivos, NetFlow/IPFIX para fluxos, TWAMP e " +
    "Y.1731 para verificar SLA POR CLASSE e PTP como relógio comum — sem relógio comum não existe medida " +
    "honesta de atraso unidirecional.\n" +
    "3) O PERCURSO É A DEMONSTRAÇÃO DE QUE O PROJETO FECHA. Percorrer os 5 blocos apontando: cada salto " +
    "referencia um equipamento, uma VLAN, uma sub-rede e uma marcação que já existem no projeto — nada foi " +
    "inventado para a apresentação.\n" +
    "4) O ORÇAMENTO DE ATRASO é o argumento final: 30 a 35 µs contra um requisito de 1 ms.\n\n" +
    "Se perguntarem pelo percurso internacional (Lab 03): 70 a 80 ms totais contra um requisito háptico de " +
    "80 ms, dos quais 60 a 70 ms são a luz atravessando o Atlântico. Só menos de 20 ms estão sob controle do " +
    "projeto — e é por isso que cada milissegundo de fila ou de firewall é um milissegundo roubado da margem " +
    "clínica.\n\n" +
    "Gatilhos objetivos de capacidade, se perguntarem: 80% de ocupação de portas aciona os 41 pontos de " +
    "reserva; P95 acima de 50% num uplink aciona uma fibra escura; qualquer descarte no policer do EF é S1."
  );
}

/* =====================================================================
   SLIDE 11 — PONTOS DE INOVAÇÃO
   ===================================================================== */
{
  const s = newSlide();
  title(s, "Sete pontos de inovação",
    "Cada ponto amarrado ao foco declarado da EEC — Tecnologias Digitais e Sustentabilidade");

  const inn = [
    ["I-1", "QKD como serviço de segurança do campus", C.purple,
      "O KMS do Lab 01 fornece por API as chaves do MACsec de campus e do IPsec da WAN; o QBER vira métrica de disponibilidade vigiada no NOC.",
      "Reuso do ativo de pesquisa, sem um segundo parque."],
    ["I-2", "Network slicing SDN sobre WDM", C.blue,
      "Controladores SDN orquestram rotas ópticas e fatiam a mesma fibra entre tráfego clássico (bits) e quântico (qubits).",
      "Capacidade lógica extraída da fibra existente, sem lançar duto novo."],
    ["I-3", "Science DMZ com IDS passivo out-of-band", C.orange,
      "Dissolve o falso dilema entre segurança e desempenho: ACL sem estado em silício no caminho, inspeção profunda fora dele.",
      "Menos appliances em série no caminho de dados."],
    ["I-4", "Data Center virtualizado e NFV", C.green,
      "Dez funções de rede que seriam dez appliances rodam como VNFs sobre o cluster que já existe por exigência do projeto.",
      "Menos consumo elétrico, menos carga térmica, menos e-waste."],
    ["I-5", "Borda computacional e não-terrestre", C.red,
      "Fog computing nos gateways do Lab 04 filtra e agrega antes de transportar; satélites LEO cobrem sensores em áreas remotas.",
      "Bytes que não precisam existir no backbone não são transportados."],
    ["I-6", "Continuidade intercontinental de missão crítica", C.sky,
      "SD-WAN multi-homed em cabos submarinos distintos, mais o gêmeo digital cirúrgico que prediz a posição do robô e compensa o atraso da luz.",
      "Menos deslocamento humano para procedimentos de alta complexidade."],
    ["I-7", "IPv6 nativo com NAT64 e DNS64", C.body,
      "O Acadêmico 2 é IPv6 puro e serve de piloto de migração para a universidade, com a coexistência concentrada em duas VNFs.",
      "Endereçamento que não será refeito na próxima década."],
  ];

  const colW = (CW - 0.33) / 2;
  const rowH = 1.02, pitch = 1.12;
  inn.forEach((it, i) => {
    const col = i < 4 ? 0 : 1;
    const row = i < 4 ? i : i - 4;
    const x = M + col * (colW + 0.33);
    const y = 1.5 + row * pitch;
    card(s, { x, y, w: colW, h: rowH, fill: C.panel });
    badge(s, { x: x + 0.17, y: y + 0.3, d: 0.44, text: it[0], color: it[2], fs: 11 });
    s.addText(it[1], {
      x: x + 0.72, y: y + 0.08, w: colW - 0.9, h: 0.3,
      fontFace: F.body, fontSize: 13, bold: true, color: it[2], margin: 0, valign: "middle",
    });
    s.addText(it[3], {
      x: x + 0.72, y: y + 0.36, w: colW - 0.9, h: 0.4,
      fontFace: F.body, fontSize: 10.5, color: C.body, margin: 0, valign: "top", lineSpacingMultiple: 1.0,
    });
    s.addText("SUSTENTABILIDADE:  " + it[4], {
      x: x + 0.72, y: y + 0.76, w: colW - 0.9, h: 0.22,
      fontFace: F.body, fontSize: 9.5, italic: true, color: C.muted, margin: 0, valign: "middle",
    });
  });

  const qx = M + colW + 0.33, qy = 1.5 + 3 * pitch;
  card(s, { x: qx, y: qy, w: colW, h: rowH, fill: C.tintBlue, lineColor: C.sky });
  s.addText([
    { text: "Fio condutor\n", options: { bold: true, color: C.sky, fontSize: 12.5 } },
    { text: "“A pesquisa da EEC não é hóspede da rede — ela é fornecedora de infraestrutura.” O que se produz no 2º andar do Acadêmico 2 volta como serviço operacional para o campus inteiro.", options: { color: C.ink, fontSize: 11.5, italic: true } },
  ], {
    x: qx + 0.22, y: qy + 0.06, w: colW - 0.44, h: rowH - 0.12,
    fontFace: F.body, align: "left", valign: "middle", margin: 0, lineSpacingMultiple: 1.02,
  });

  card(s, { x: M, y: 6.12, w: CW, h: 0.85, fill: C.tintGreen, lineColor: C.green });
  s.addText([
    { text: "Tecnologias Digitais e Sustentabilidade não foi tratado como slogan de abertura, e sim como critério de decisão recorrente:  ", options: { bold: true, color: C.green } },
    { text: "reusar o ativo de pesquisa em vez de comprar o segundo parque · extrair capacidade lógica da fibra existente em vez de lançar duto novo · consolidar funções em software em vez de enfileirar appliances · processar na borda para não transportar o que não precisa existir.", options: { color: C.body } },
  ], {
    x: M + 0.22, y: 6.19, w: CW - 0.44, h: 0.71,
    fontFace: F.body, fontSize: 11.5, align: "left", valign: "middle", margin: 0, lineSpacingMultiple: 1.02,
  });

  s.addNotes(
    "APRESENTA: fecho a quatro (slide final). Critério de avaliação explícito: Criatividade e Inovação.\n\n" +
    "NÃO LER OS SETE. Enunciar a tese e desenvolver dois ou três com profundidade.\n\n" +
    "A TESE (dizer com estas palavras): os sete pontos não são uma lista de tecnologias da moda. Eles " +
    "compartilham uma afirmação — a pesquisa da EEC não é hóspede da rede, ela é fornecedora de " +
    "infraestrutura. Uma escola de engenharia que pesquisa redes e opera a própria rede com o que pesquisa " +
    "fecha um ciclo que poucas instituições fecham.\n\n" +
    "OS DOIS MAIS FORTES:\n" +
    "· I-1 (QKD como serviço) — a maioria dos projetos trata QKD como item de vitrine numa bancada. Aqui há " +
    "acoplamento operacional real: um indicador de física experimental, o QBER com teto de 11%, vira métrica " +
    "de disponibilidade de um serviço de rede. Se o QBER degrada, o KMS para de emitir chaves novas e a rede " +
    "cai graciosamente para rotação clássica, com alarme. Essa degradação graciosa PROJETADA é o que separa " +
    "integração de encenação.\n" +
    "· I-3 (Science DMZ) — transforma a restrição mais dura do enunciado em decisão de arquitetura defensável.\n\n" +
    "FECHAMENTO EM TRÊS AFIRMAÇÕES VERIFICÁVEIS:\n" +
    "1. A rede tem dono e tem processo — 20 operadores, 4 níveis de severidade derivados das 4 classes, " +
    "gatilhos numéricos que dizem quando acionar os 41 pontos de reserva e as 10 fibras escuras.\n" +
    "2. A rede entrega o que prometeu, salto a salto — 30 a 35 µs até o cluster contra um requisito de 1 ms; " +
    "70 a 80 ms até os EUA contra um requisito de 80 ms, com 60 a 70 deles sendo a velocidade da luz.\n" +
    "3. A rede é uma consequência da escola que a abriga.\n\n" +
    "Agradecer e abrir para perguntas — lembrando que qualquer integrante responde por qualquer parte."
  );
}

pres.writeFile({ fileName: OUT }).then(() => console.log("OK →", OUT));
