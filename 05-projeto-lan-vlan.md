# 05 — Projeto Físico-Lógico da Rede Local (LAN), VLANs, Endereçamento e NFVs

> **Entrega de 14/07/2026** — cobre as partes **3 (a–e)** e **4 (a–b)** do enunciado, mais **NFVs**.
> **Campus:** Lapa · Escola de Engenharia de Computação (EEC) · Universidade com 3 campi.
> **Diagrama topológico único (R-08):** [`diagramas/topologia-campus-lapa.svg`](diagramas/topologia-campus-lapa.svg).
>
> ⛔ **Todos os valores numéricos deste documento vêm de `contexto/08-parametros-congelados.md`**
> (contrato de consistência congelado em 13/08/2026). Nenhum número foi recalculado aqui.
> Divergências detectadas estão registradas na seção **13 — Ressalvas para revisão**.

---

## Índice

| § | Item do enunciado | Conteúdo |
| :-- | :--- | :--- |
| 1 | — | Base física herdada e restrições de projeto |
| 2 | **3a** | Topologia física das redes |
| 3 | **3b** | Definição das tecnologias de rede |
| 4 | **3c-I** | VLANs — tipos de integrantes (usuários, equipamentos, localidades) |
| 5 | **3c-II** | VLANs — classificação de priorização (Classe → DSCP → CoS → fila) |
| 6 | **3d** | Topologia lógica da rede |
| 7 | **3e** | Seleção de equipamentos (com quantidade de portas — R-08) |
| 8 | **4a** | Endereçamento IPv4 `142.107.0.0/16` e IPv6 `20a1:db8::/32` |
| 9 | **4b** | Solução de integração IPv4 ↔ IPv6 |
| 10 | Entrega 14/07 | NFVs — funções de rede virtualizadas e *service chaining* |
| 11 | Premissa 2d / R-04 | Science DMZ — caminho de baixo atraso para os labs críticos |
| 12 | — | Rastreabilidade das restrições e decisões novas |
| 13 | — | Ressalvas para revisão |

---

## 1. Base física herdada e restrições de projeto

O projeto lógico desta etapa **não parte do zero**: ele é a camada ativa que se monta sobre a planta
física já entregue na Etapa 4 (cabeamento estruturado). A tabela abaixo é o conjunto de invariantes.

| Invariante herdada | Valor | Consequência para a Etapa 5 |
| :--- | ---: | :--- |
| Pontos de rede cabeados (base + 20%) | **468** | Teto físico de conectividade cabeada |
| Portas ativas no dia 1 (patcheadas em switch) | **427** | Dimensiona a camada de acesso |
| Portas de switch de acesso instaladas | **536** | Ocupação de **80%** — margem normativa de crescimento |
| Pontos em reserva (terminados em patch panel, sem switch) | **41** | **5** absorvem os gateways LoRaWAN/NB-IoT (1 por prédio); os **36 restantes**, telefones e crescimento |
| Locais técnicos | **18** (5 Adm + 7 Acad1 + 3 Acad2 + 2 Bib + 1 DC) | Define o número de armários de acesso |
| Lances de backbone vertical em fibra OM4 12F | **13** | Uplink andar → térreo, topologia estrela |
| Rotas de backbone de campus em fibra OS2 12F | **4** | Uplink prédio → Data Center, topologia estrela |
| Fibras ativas por lance | **2** (de 12); **4** na rota de campus do Acadêmico 2 | 10 fibras escuras = redundância + escalabilidade (D-06); **8 escuras** no Acadêmico 2, cujo LAG de 2 × 10G exige um par por membro |
| Switches no total | **31** | 20 de acesso + 11 de agregação/núcleo/jardins |
| Access Points 802.11ax | **53** (45 internos + 8 externos) | Cobertura interna + jardins (≈ 6.400 m²) |

### 1.1 Distribuição de pontos ativos por prédio (contrato §1)

| Prédio | Micros | Servidores | APs | Impressoras | **Ativos** | Portas instaladas | Ocupação |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Administrativo | 100 | – | 5 | 5 | **110** | 120 | 92% |
| Acadêmico 1 | 105 | – | 24 | 7 | **136** | 192 | 71% |
| Acadêmico 2 | 100 | 5 | 9 | 3 | **117** | 136 | 86% |
| Biblioteca | 34 | – | 6 | 2 | **42** | 64 | 66% |
| Data Center (CPD) | 20 | – | 1 | 1 | **22** | 24 | 92% |
| **TOTAL** | **359** | **5** | **45** | **18** | **427** | **536** | **80%** |

> **Ponto cabeado ≠ porta ativa.** Os **468** são cabos puxados e terminados em patch panel;
> **427** ficam patcheados em switch no dia 1 e **41** permanecem como reserva imediata no painel.
> É exatamente isso que faz os 468 pontos da Etapa 4 fecharem com a restrição **R-01**
> (switches apenas de 16, 24 ou 48 portas): não existe switch de 468/427 portas, e arredondar
> para cima até 536 portas instaladas mantém a ocupação em 80%, dentro da faixa recomendada
> (ABNT NBR 14565 / TIA-568) de 20–30% de reserva por armário.

### 1.2 Restrições invioláveis aplicáveis

| ID | Restrição | Onde é atendida |
| :--- | :--- | :--- |
| **R-01** | Switches apenas de 16, 24 ou 48 portas, configuráveis e auto-sense | §7 |
| **R-02** | IPv4 só em `142.107.0.0/16`; IPv6 só em `20a1:db8::/32` | §8 |
| **R-03** | Só o Acadêmico 2 (Pesquisa e Extensão) tem IPv6 nativo | §8.3, §9 |
| **R-04** | Labs de banda larga e baixo atraso **não** passam por firewall tradicional | §11 |
| **R-06** | Data Center é vão livre, sem divisórias, **virtualizado** | §2.4, §10 |
| **R-07** | Usar Wi-Fi **e** BT5 quando aplicável | §3.4 |
| **R-08** | Desenho topológico único com tecnologias, velocidades e **nº de portas** | §7 + SVG |

---

## 2. (3a) Topologia física das redes

### 2.1 Modelo escolhido: hierárquico de três camadas

Adota-se o modelo **hierárquico clássico de três camadas — Acesso / Distribuição / Núcleo**,
com **leaf-spine** dentro do Data Center.

A escolha **não é estilística: ela é a leitura direta do que já existe fisicamente**. O projeto de
cabeamento (Etapa 4) construiu duas estrelas encadeadas, e uma estrela de duas etapas **é**, em
termos ativos, uma hierarquia de três camadas:

| Camada | Onde fica fisicamente | Fibra que a materializa | Nº de nós |
| :--- | :--- | :--- | ---: |
| **Acesso** | Os **18 locais técnicos** (1 por andar) | Horizontal CAT 6 / CAT 6A ≤ 100 m | 20 switches |
| **Distribuição** | Sala de equipamentos do **térreo de cada prédio** | **13 lances OM4 12F** verticais (shaft do elevador) | 4 switches L3 |
| **Núcleo** | Sala de equipamentos do **Data Center** | **4 rotas OS2 12F** subterrâneas em estrela | 2 switches L3 |
| **Fábrica do DC** | Vão livre do Data Center (piso elevado) | DAC / fibra intra-sala | 2 spines + 2 leaves |

> Cada lance vertical termina num DIO 12F no rack do andar e num **DIO consolidador** no térreo;
> as 4 rotas de campus terminam num **DIO 48F** no rack 12U dedicado do Data Center. A planta
> óptica, portanto, **já impõe** o ponto de agregação de prédio (térreo) e o ponto de agregação de
> campus (DC). Colapsar a distribuição no núcleo (*collapsed core*) exigiria levar os 13 lances
> verticais diretamente ao Data Center — o que **não existe fisicamente** e violaria as distâncias
> e a contagem de fibras já lançadas.

### 2.2 Justificativa em termos de QoS e de norma

| Critério | Argumento |
| :--- | :--- |
| **Distância / norma** | O par trançado é normativamente limitado a **100 m** (canal TIA-568 / ISO 11801). As 4 rotas de campus medem **30 m, 40 m, 110 m e 160 m** de distância linear, e com subidas, descidas e folga chegam a **55,2 m, 67,2 m, 151,2 m e 211,2 m** de cabo. **Todas excedem os 100 m normativos** → fibra óptica é obrigatória no backbone, e o ponto de conversão fibra↔cobre define fisicamente a fronteira acesso↔distribuição. |
| **Atraso de propagação** | Velocidade na fibra ≈ **2 × 10⁸ m/s**. A rota mais longa do campus (160 m, Biblioteca) adiciona **~0,8 µs**. O trajeto completo estação → acesso → distribuição → núcleo soma **~15–20 µs** (3 saltos de comutação *store-and-forward* a 10 G ≈ 2–5 µs cada + serialização de 1500 B a 10 Gbps = 1,2 µs). Isso é **0,4% do orçamento de 5 ms** da Classe 1 e **~2% do orçamento de 1 ms** do fluxo Lab 02 ↔ cluster HPC. A hierarquia de 3 camadas cabe folgadamente nos requisitos. |
| **Taxa de erro (BER)** | A fibra é dielétrica e imune a EMI e a descargas atmosféricas, com **BER ~10⁻¹²**. Isso é o que sustenta a exigência de **perda zero** das Classes 1 e 3 (controle robótico, alertas V2X, integridade das bases climáticas do Lab 02). Um backbone em cobre em duto subterrâneo, com indução de surtos, não sustentaria esse requisito. |
| **Jitter** | Numa hierarquia rasa e determinística (no máximo 3 saltos até o núcleo, 5 até o cluster), a variação de atraso é dominada pelo enfileiramento, não pela topologia — e o enfileiramento é controlado por DiffServ (§5). Isso viabiliza o **jitter < 1 ms** do controle háptico (Lab 03) e **< 2 ms** do vídeo cirúrgico 4K. |
| **Domínio de falha** | Cada camada isola falhas: um switch de acesso derruba um andar, não o prédio; um switch de distribuição derruba um prédio, não o campus. Sem hierarquia, um domínio de broadcast único de **427 hosts ativos** tornaria qualquer tempestade de broadcast um evento de campus. |
| **Escalabilidade** | 10 das 12 fibras de cada lance ficam escuras (D-06). Duplicar a capacidade de qualquer lance vertical ou de campus é uma **manobra de patch cord no DIO**, sem novo lançamento de cabo — argumento de longevidade além dos 20% de escalabilidade já embutidos nos 468 pontos (D-03). |

### 2.3 Redundância

| Nível | Mecanismo | Justificativa de QoS |
| :--- | :--- | :--- |
| **Acesso → Distribuição** | Lance OM4 12F com 2 fibras ativas; **10 fibras escuras** disponíveis para uplink secundário manobrado no DIO | Rompimento de fibra é remanejado no próprio DIO, sem novo lançamento (D-06). MTTR de horas → minutos. |
| **Distribuição → Núcleo** | Cada prédio entra nos **dois** switches de core (Core #1 e Core #2), que operam com **VRRP + OSPF** | Elimina ponto único de falha no gateway inter-VLAN. A convergência do VRRP é sub-segundo e o OSPF re-converge em poucos segundos — compatível com o limite de **< 60 s** aceitável para transferência de arquivos (tabela ITU) e sem impacto perceptível em VoIP com *fast hello*. |
| **Acadêmico 2 → Núcleo** | **2 × 10G em LAG** (LACP) sobre OS2 | O LAG entrega 20 Gbps para o tráfego HPC do Lab 02 **e** sobrevive à perda de um membro com degradação graciosa (10 Gbps), sem re-convergência de camada 3. |
| **Núcleo** | **2 switches de core** L3 redundantes com VRRP, OSPF e política DiffServ idêntica | O Data Center concentra as 4 rotas de campus; um núcleo simples seria ponto único de falha para 100% do tráfego inter-prédio. |
| **Data Center** | Malha **leaf-spine**: cada leaf conecta-se a **todos** os spines | Qualquer par servidor↔servidor está sempre a 2 saltos (*equidistância*), com múltiplos caminhos ativos por ECMP. |

### 2.4 Topologia interna do Data Center: leaf-spine (R-06)

O Data Center é **vão livre, sem divisórias, com piso elevado e infraestrutura virtualizada** (R-06).
Isso descarta a hierarquia clássica lá dentro e recomenda **leaf-spine**:

| Motivo | Detalhe |
| :--- | :--- |
| **Perfil de tráfego Leste-Oeste** | Com tudo virtualizado, o tráfego dominante é **entre VMs** (estação do Lab 02 → cluster HPC → banco de séries temporais → dashboards), não Norte-Sul. A árvore hierárquica otimiza Norte-Sul; o leaf-spine otimiza Leste-Oeste. |
| **Atraso determinístico** | Todo par de servidores está **sempre a exatamente 2 saltos** (leaf → spine → leaf). Isso remove a variabilidade de caminho e é o que permite prometer **jitter ~nulo** e **< 1 ms** ao fluxo Lab 02 ↔ cluster HPC. |
| **Vazão sem sobre-assinatura relevante** | Enlaces spine-leaf a **40/100 GbE** contra portas de servidor a 10 GbE. |
| **Sem STP bloqueando enlaces** | O leaf-spine opera com todos os caminhos ativos (ECMP), diferente de uma árvore com Spanning Tree, onde metade da capacidade fica bloqueada. |
| **Física do prédio** | Vão livre + piso elevado = cabeamento curto e denso entre racks; **F/UTP CAT 6A blindado** chega até o cluster, sustentando 10GBASE-T com imunidade a EMI num ambiente de altíssima densidade de cabos. |

### 2.5 Cobertura wireless e IoT

- **45 APs internos 802.11ax PoE+** distribuídos pelos prédios, cada um com **rádio BT5 integrado**,
  ligados aos switches de acesso do próprio andar (PoE+ dispensa tomada elétrica no forro).
- **8 APs externos 802.11ax** em postes de 4 m nos jardins (≈ 6.400 m²), alimentados por
  **fibra do Data Center → conversor + injetor PoE em caixa hermética na base do poste → CAT 6A
  blindado com capa UV até o topo**. A fibra é obrigatória porque a distância do DC às pontas do
  jardim excede os 100 m e o meio dielétrico é imune a descargas atmosféricas em área aberta (D-09).
  Esses 8 APs são concentrados por **1 switch de fibra 16p SFP** em rack dedicado no Data Center.
- **5 gateways LoRaWAN/NB-IoT** — um no teto de cada prédio —, com backhaul **Ethernet 1 GbE** para
  o switch de acesso do último andar. Ocupam **5 dos 41 pontos de reserva**, restando **36 livres**;
  não alteram os **427 pontos ativos** nem os **468 cabeados**.

📎 Tudo isso está representado no diagrama único **`diagramas/topologia-campus-lapa.svg`**, que
atende à R-08 (grupos de micros por localidade, tecnologia e velocidade de cada enlace, e número de
portas de cada equipamento ativo).

---

## 3. (3b) Definição das tecnologias de rede

### 3.1 Tabela mestra — tecnologia × segmento × velocidade

| Segmento | Tecnologia | Meio | Justificativa de QoS / norma |
| :--- | :--- | :--- | :--- |
| Acesso ao usuário comum | **1000BASE-T** | UTP CAT 6 | Aplicações de escritório do enunciado consomem 45–60 Kbps (e-mail, arquivos, intranet, ERP) com simultaneidade de 10–40%. Gigabit é ~4 ordens de grandeza acima da demanda por estação; CAT 6 entrega isso em 250 MHz dentro dos 100 m normativos. |
| Acesso aos labs de pesquisa e ao cluster do DC | **10GBASE-T** | **F/UTP CAT 6A blindado** | O fluxo Lab 02 ↔ cluster HPC exige **< 1 ms, jitter ~nulo e perda zero**. CAT 6A entrega 10 Gbps em 500 MHz; a **blindagem (F/UTP)** mitiga EMI e *alien crosstalk* no piso elevado de alta densidade, mantendo a BER baixa o bastante para "perda zero". |
| Backbone vertical (13 lances, andar → térreo) | **10GBASE-SR** | OM4 12F, 2 fibras ativas | Lances curtos (máx. 44 m) — 10GBASE-SR sobre OM4 alcança 400 m, com folga enorme. Transceiver multimodo é mais barato que monomodo (D-05). Agrega andares de até **80 micros** (andar 4 do Acadêmico 1). |
| Backbone de campus (4 rotas, prédio → DC) | **10GBASE-LR** | OS2 12F, 2 fibras ativas (**4 na rota do Acadêmico 2**, LAG de 2 × 10G → **8 fibras escuras**) | Rotas de 55,2 a 211,2 m de cabo, **todas acima dos 100 m do par trançado** → fibra obrigatória. Monomodo por serem rotas externas subterrâneas de até 160 m lineares (D-05). BER ~10⁻¹²; atraso de propagação ~0,8 µs na rota mais longa. |
| **Acadêmico 2 → Data Center** | **2 × 10G em LAG** | OS2 | Carrega o tráfego HPC do **Lab 02** (Classe 3, "altíssima vazão, até 1 Gbps por fluxo, < 1 ms, perda zero") **somado** ao vídeo cirúrgico 4K do Lab 03 (25–50 Mbps/câmera) e ao controle háptico. Um único 10G seria ponto único de falha para os quatro laboratórios de pesquisa. |
| Núcleo do Data Center (leaf-spine) | **40/100GbE** | DAC / fibra | Servidores a 10 GbE agregados em leaves de 48 portas; spines a 40/100 GbE mantêm a sobre-assinatura baixa e o atraso determinístico de 2 saltos. |
| Wireless | **802.11ax (Wi-Fi 6)** + **BT5** | — | Ver §3.4 |
| IoT de longo alcance | **LoRaWAN** e **NB-IoT** | — | Ver §3.4 |

> **Auto-sense (R-01):** todas as portas de acesso são configuráveis e negociam automaticamente
> Ethernet / Fast Ethernet / Gigabit Ethernet, como exige a Premissa 3 do enunciado. Isso permite
> conviver com impressoras e equipamentos legados a 100 Mbps na mesma VLAN de estações a 1 Gbps.

### 3.2 Sobre-assinatura (*oversubscription*) dos uplinks — dimensionamento

O enunciado fornece vazão média por aplicação e grau de simultaneidade em horário de pico. Usando
o pior caso de cada faixa:

| Segmento | Portas de acesso × velocidade | Uplink | Sobre-assinatura nominal | Demanda real estimada no pico |
| :--- | :--- | :--- | ---: | :--- |
| Administrativo (5 andares) | 120 × 1 GbE | 10 GbE | 12:1 | 100 micros × (ERP 60 Kbps × 30% + e-mail 45 Kbps × 25% + intranet 45 Kbps × 40%) ≈ **4,7 Mbps** → 0,05% do uplink |
| Acadêmico 1 | 192 × 1 GbE | 10 GbE | 19,2:1 | Mesmo perfil + videoconferência 256 Kbps nos labs de ensino ≈ **30 Mbps** → 0,3% do uplink |
| Acadêmico 2 | 96 × 10 GbE + 40 × 1 GbE | **2 × 10 GbE (LAG)** | ~48:1 | Dominada pelo Lab 02 (fluxo em rajada até 1 Gbps) e Lab 03 (2 câmeras 4K = 50 Mbps + háptico 1 Mbps) ≈ **1,1 Gbps sustentado**, picos de rajada absorvidos pelo LAG de 20 Gbps |
| Biblioteca | 64 × 1 GbE | 10 GbE | 6,4:1 | 34 estações de consulta/administração ≈ **1,5 Mbps** |
| Data Center (CPD) | 24 × 1 GbE | 10 GbE | 2,4:1 | Operação do CPD |

> **Leitura correta da sobre-assinatura:** o número nominal (12:1, 19,2:1) é irrelevante sozinho.
> O que importa é a demanda estatística real, que fica **duas a três ordens de grandeza abaixo do
> uplink** em todos os prédios administrativos e acadêmicos comuns. O único segmento onde a
> sobre-assinatura é uma decisão de engenharia de verdade é o **Acadêmico 2**, e é exatamente por
> isso que ele recebe **LAG de 2 × 10G** em vez de um enlace simples.

### 3.3 Orçamento de atraso do campus (por que a tecnologia escolhida cabe nos requisitos)

Caminho crítico do Lab 02: **estação (Acad. 2, 2º andar) → switch de acesso → distribuição do
Acadêmico 2 → LAG OS2 110 m → core → leaf → cluster HPC**.

| Componente | Contribuição |
| :--- | ---: |
| PHY 10GBASE-T (LDPC), 2 links de cobre | ~5,2 µs |
| Comutação *store-and-forward*, 5 saltos a 10/40 G | ~10–15 µs |
| Serialização de quadro jumbo 9000 B a 10 Gbps | ~7,2 µs |
| Propagação óptica, 110 m a 2 × 10⁸ m/s | ~0,55 µs |
| **Total do caminho** | **≈ 25–30 µs** |

**Contra um orçamento de 1 ms**, o caminho consome **~3%**. Toda a folga restante fica para o
enfileiramento, que é justamente o que o DiffServ da §5 administra. É esse cálculo que autoriza
prometer "< 1 ms, jitter ~nulo" ao Lab 02 sem depender de nenhuma tecnologia exótica.

### 3.4 Wireless: Wi-Fi 6, BT5, LoRaWAN e NB-IoT (R-07 + Lab 04)

A Premissa 3 do enunciado exige **"redes sem fio: WIFI e BT5"** (R-07), e o **Lab 04** (IoT em
larga escala / cidades inteligentes) exige rádios de longo alcance. As quatro tecnologias coexistem
com papéis distintos e **não competitivos**:

| Tecnologia | Onde | Papel no projeto | Justificativa de QoS |
| :--- | :--- | :--- | :--- |
| **802.11ax (Wi-Fi 6)** | 45 APs internos PoE+ + 8 APs externos nos jardins | Acesso de usuários (corporativo, alunos, visitantes) | **OFDMA** e **MU-MIMO** dividem o canal em unidades de recurso, cortando a latência de contenção em ambientes densos — condição para as **1.350 pessoas** de pico do campus. **TWT (Target Wake Time)** reduz consumo dos dispositivos IoT associados, alinhado ao foco de **Sustentabilidade** da EEC. **BSS Coloring** mitiga a co-canal entre os 45 APs internos. |
| **Bluetooth 5 (BT5)** | Rádio **integrado nos 45 APs internos** | Beacons de localização indoor, sensores de curto alcance e *commissioning* de dispositivos do **Lab 04** | BT5 entrega 2 Mbps (2× o BT4.2) e **4× o alcance** em modo *coded PHY*, com consumo de µW. Perfil de tráfego: poucos bytes, tolerante a atraso de segundos → **Classe 4**. Aproveitar o rádio já presente no AP evita uma infraestrutura paralela — argumento de consolidação e sustentabilidade. |
| **LoRaWAN** | Gateways nos **tetos dos prédios**, backhaul Ethernet 1 GbE | Sensores urbanos densos do **Lab 04** (bueiros, qualidade do ar, iluminação, integridade estrutural) | Modulação **CSS (chirp spread spectrum)**: alcance de quilômetros com poucos mW e sensibilidade de −137 dBm. Vazão individual de **poucos bytes a 5 Kbps**, atraso tolerado **< 1 s** (rotineiros) — casa exatamente com a Classe 4. Não substitui o Wi-Fi: é o oposto dele em vazão e alcance. |
| **NB-IoT** | Gateways nos tetos, backhaul Ethernet 1 GbE | Sensores em cobertura celular licenciada, fora do alcance dos gateways do campus | Espectro **licenciado** → previsibilidade de interferência que o LoRaWAN (ISM não licenciado) não oferece. Suporta os alertas **críticos** do Lab 04 (falha elétrica, colapso estrutural, **< 50 ms**) e, junto com V2X, alimenta a VLAN 131 de **Classe 1**. |

> **Toda a telemetria IoT (LoRaWAN + NB-IoT + BT5) converge para a VLAN 310 (IOT-CAMPUS)**, e os
> fluxos de **segurança de trânsito / V2X** são separados na **VLAN 131 (LAB04-V2X, Classe 1, EF)**
> — porque o requisito de **< 10 ms e 0% de perda absoluta** do V2X é incompatível com a mesma
> fila de um sensor de qualidade do ar que tolera 5% de perda e 1 s de atraso.

---

## 4. (3c-I) VLANs — Tipos de integrantes (usuários, equipamentos, localidades)

### 4.1 Critério de segmentação: **função + localidade**, com isolamento dos labs críticos

O enunciado pede, para cada VLAN, os **tipos de integrantes (usuários, equipamentos, localidades)**.
O critério adotado combina três eixos, nesta ordem de precedência:

1. **Requisito de QoS (função)** — dois grupos com classes de serviço diferentes **nunca** dividem a
   mesma VLAN. Se dividissem, o switch não teria como aplicar filas distintas na porta de saída sem
   inspeção profunda de pacote, e a marcação 802.1p (que é um campo do cabeçalho **802.1Q**, ou seja,
   da própria VLAN) perderia o sentido. **Esta é a razão de existir da §5.**
2. **Localidade (domínio de broadcast e de falha)** — VLANs de usuário são **locais ao prédio** e
   não se estendem pelo campus. Um domínio de broadcast por prédio/função mantém o tamanho de
   domínio na casa de dezenas de hosts (o maior é ACAD1-LABENS, com 80 micros). VLANs esticadas por
   todo o campus transformariam uma tempestade de broadcast num incidente global e alongariam o
   Spanning Tree.
3. **Postura de segurança (isolamento)** — laboratórios críticos, servidores, gerência e visitantes
   ficam em VLANs próprias, com ACL de borda entre elas. Sem isso, não haveria como aplicar a
   **Premissa 2d (R-04)**: só é possível desviar o tráfego dos labs do firewall tradicional se esse
   tráfego for **identificável por VLAN**.

**Exceções deliberadas à regra da localidade** (VLANs de campus): `WIFI-CORP`, `WIFI-ALUNOS`,
`WIFI-VISIT`, `IOT-CAMPUS`, `VOIP` e `GERENCIA`. São serviços cuja identidade acompanha o **usuário
ou o equipamento**, não o prédio: um docente precisa manter o mesmo perfil de acesso ao caminhar do
Acadêmico 2 para a Biblioteca (*roaming* sem re-autenticação, com o AP fazendo *tunneling* para a
controladora). São VLANs de serviço, atribuídas dinamicamente por **802.1X + RADIUS**.

### 4.2 ⛔ Tabela mestra das 31 VLANs

> Valores literais do contrato `08-parametros-congelados.md` §4. `Classe` refere-se às **4 Classes
> de Serviço da EEC** (`04-labs-e-qos.md` §5).

| VLAN | Nome | Tipo de integrante | Localidade | Classe | DSCP | Sub-rede IPv4 | Prefixo IPv6 |
| ---: | :--- | :--- | :--- | :-: | :--- | :--- | :--- |
| 10 | ADM-CORP | Funcionários administrativos | Administrativo, andares 1–5 | 4 | AF11 | `142.107.0.0/24` | `20a1:db8:0:0000::/64` |
| 20 | ACAD1-AULA | Micros das salas de aula | Acadêmico 1, andares 1,2,3,5,6 | 4 | AF11 | `142.107.8.0/26` | `20a1:db8:0:0100::/64` |
| 21 | ACAD1-LABENS | Micros dos labs de ensino | Acadêmico 1, andar 4 | 4 | AF11 | `142.107.9.0/24` | `20a1:db8:0:0101::/64` |
| 22 | ACAD1-POS | Micros de pós-graduação | Acadêmico 1, térreo | 4 | AF11 | `142.107.8.64/27` | `20a1:db8:0:0102::/64` |
| 30 | ACAD2-AULA | Micros das salas de aula | Acadêmico 2, térreo | 4 | AF11 | `142.107.16.0/27` | `20a1:db8:0:0200::/64` |
| 31 | ACAD2-DOC | Micros dos docentes | Acadêmico 2, 1º andar | 4 | AF11 | `142.107.16.32/27` | `20a1:db8:0:0201::/64` |
| 32 | ACAD2-DOC-SRV | Servidores das salas de professor | Acadêmico 2, 1º andar | 3 | AF21 | `142.107.16.64/28` | `20a1:db8:0:0202::/64` |
| **100** | LAB01-QUANT | Estações e instrumentação quântica | Acadêmico 2, 2º andar | **2** | AF41 | `142.107.17.0/26` | `20a1:db8:0:0203::/64` |
| **101** | LAB01-CTRL | PTP + sinalização SDN | Acad. 2, 2º andar + DC | **1** | **EF** | `142.107.17.64/28` | `20a1:db8:0:0204::/64` |
| **110** | LAB02-CLIMA | Estações de modelagem climática | Acadêmico 2, 2º andar | **3** | AF31 | `142.107.18.0/26` | `20a1:db8:0:0205::/64` |
| **120** | LAB03-TELEMED | Vídeo cirúrgico 4K, consoles | Acadêmico 2, 2º andar | **2** | AF41 | `142.107.19.0/26` | `20a1:db8:0:0206::/64` |
| **121** | LAB03-HAPTICO | Controle robótico e feedback háptico | Acad. 2, 2º andar + borda | **1** | **EF** | `142.107.19.64/28` | `20a1:db8:0:0207::/64` |
| **130** | LAB04-IOT | Gateways e estações IoT | Acadêmico 2, 2º andar | 4 | AF11 | `142.107.20.0/26` | `20a1:db8:0:0208::/64` |
| **131** | LAB04-V2X | Alertas de segurança V2X | Acad. 2, 2º andar + borda | **1** | **EF** | `142.107.20.64/28` | `20a1:db8:0:0209::/64` |
| 40 | BIB-ADM | Funcionários da biblioteca | Biblioteca | 4 | AF11 | `142.107.24.0/27` | `20a1:db8:0:0300::/64` |
| 41 | BIB-USER | Baias de consulta (usuários) | Biblioteca | 4 | BE | `142.107.24.32/27` | `20a1:db8:0:0301::/64` |
| 200 | DC-SRV-INTRA | Email, FTP, Web institucional, File System | Data Center | 4 | AF11 | `142.107.32.0/28` | `20a1:db8:0:0400::/64` |
| 201 | DC-SRV-ADM | Sistemas administrativos escolares | Data Center | 4 | AF11 | `142.107.32.16/28` | `20a1:db8:0:0401::/64` |
| 202 | DC-SRV-BD | Bancos de dados | Data Center | 3 | AF21 | `142.107.32.32/28` | `20a1:db8:0:0402::/64` |
| 203 | DC-SRV-DEV | Sistemas de desenvolvimento (alunos) | Data Center | 4 | BE | `142.107.32.48/28` | `20a1:db8:0:0403::/64` |
| **210** | DC-HPC | Cluster CPU/GPU de modelagem climática | Data Center | **3** | AF31 | `142.107.33.0/26` | `20a1:db8:0:0404::/64` |
| 211 | DC-EDGE | Edge Cloud Kubernetes (Lab 04) | Data Center | 4 | AF11 | `142.107.34.0/26` | `20a1:db8:0:0405::/64` |
| 220 | DC-CPD | Micros da operação do CPD | Data Center | 4 | AF11 | `142.107.35.0/27` | `20a1:db8:0:0406::/64` |
| 300 | WIFI-CORP | Wi-Fi de funcionários e docentes | Todo o campus | 4 | AF11 | `142.107.40.0/22` | `20a1:db8:0:0500::/64` |
| 301 | WIFI-ALUNOS | Wi-Fi de alunos | Todo o campus | 4 | BE | `142.107.44.0/21` | `20a1:db8:0:0501::/64` |
| 302 | WIFI-VISIT | Wi-Fi de visitantes (isolada) | Campus + jardins | 4 | BE | `142.107.52.0/23` | `20a1:db8:0:0502::/64` |
| 310 | IOT-CAMPUS | LoRaWAN, NB-IoT, BT5 | Tetos + jardins | 4 | AF11 | `142.107.56.0/22` | `20a1:db8:0:0503::/64` |
| 400 | VOIP | Telefonia IP | Todo o campus | 2 | AF41 | `142.107.54.0/23` | `20a1:db8:0:0504::/64` |
| 410 | IMPRESSORAS | 18 impressoras de rede | Todo o campus | 4 | AF11 | `142.107.61.0/24` | `20a1:db8:0:0506::/64` |
| 500 | GERENCIA | Switches, APs, DIOs, controladoras | Todo o campus (*out-of-band*) | 1 | **CS6** | `142.107.60.0/24` | `20a1:db8:0:0505::/64` |
| 999 | BLACKHOLE | VLAN nativa / portas não usadas | Todo o campus | — | — | — | — |

### 4.3 Leitura por eixo: usuários, equipamentos e localidades

O enunciado pede explicitamente os **tipos de integrantes**. As 31 VLANs se classificam assim:

| Eixo | VLANs | Racional |
| :--- | :--- | :--- |
| **VLANs de USUÁRIO** (pessoas com estação/credencial) | 10, 20, 21, 22, 30, 31, 40, 41, 220, 300, 301 | Perfil de tráfego de escritório/estudo: 45–60 Kbps por aplicação, simultaneidade 10–40%, atraso tolerado de segundos. |
| **VLANs de EQUIPAMENTO** (dispositivos sem usuário interativo) | 32, 200, 201, 202, 203, 210, 211, 310, 400, 410, 500 | Endereçamento determinístico (estático ou DHCP/DHCPv6 *stateful*), essencial para ACL, telemetria e correlação em SIEM. |
| **VLANs de LABORATÓRIO / INSTRUMENTAÇÃO** | 100, 101, 110, 120, 121, 130, 131 | O 2º andar do Acadêmico 2. Cada laboratório é **isolado dos demais** e ainda **subdividido** entre plano de dados e plano de controle crítico (ver §4.4). |
| **VLANs de VISITANTE / NÃO CONFIÁVEL** | 302 | Isolamento total: portal cativo, sem rota para nenhuma VLAN interna, saída direta para a Internet. |
| **VLANs de INFRAESTRUTURA** | 500 (gerência *out-of-band*), 999 (blackhole) | Ver §4.5. |

### 4.4 Por que cada laboratório tem **duas** VLANs (a decisão mais importante da §3c)

Três dos quatro laboratórios são partidos em **plano de dados** e **plano de controle**:

| Lab | VLAN de dados | VLAN de controle | Por quê |
| :--- | :--- | :--- | :--- |
| **Lab 01** — Redes Quânticas | **100** LAB01-QUANT · Classe 2 · AF41 | **101** LAB01-CTRL · **Classe 1 · EF** | O **PTP (Precision Time Protocol)** sincroniza os detectores SPAD em **nanossegundos** e a sinalização SDN orquestra as rotas ópticas. Ambos exigem **< 5 ms e jitter < 500 µs**. Colocá-los na mesma fila da telemetria bruta de QKD (que é vazão, não latência) destruiria a sincronização. |
| **Lab 03** — Telemedicina | **120** LAB03-TELEMED · Classe 2 · AF41 | **121** LAB03-HAPTICO · **Classe 1 · EF** | O vídeo cirúrgico 4K é **25–50 Mbps por câmera** e tolera **< 0,1% de perda** (FEC reconstrói). O controle háptico é **500 Kbps–1 Mbps de pacotes pequenos e frequentes**, com **0% absoluto de perda** e **< 20 ms no campus**. São perfis opostos: um é *elephant flow*, o outro é *mice flow* de suporte à vida. Um pacote de bisturi robótico atrás de um burst de 4K é uma falha de segurança física. |
| **Lab 04** — IoT | **130** LAB04-IOT · Classe 4 · AF11 | **131** LAB04-V2X · **Classe 1 · EF** | A telemetria densa tolera **5% de perda e 1 s de atraso**; o alerta V2X exige **< 10 ms, jitter < 5 ms e 0% de perda**. Sem separação, milhares de sensores MQTT afogariam o alerta de colisão. |
| **Lab 02** — Clima | **110** LAB02-CLIMA · Classe 3 · AF31 | *(não se aplica)* | O Lab 02 tem um perfil único: **altíssima vazão** (até 1 Gbps) com **< 1 ms** e **perda zero** por integridade das bases. Não há plano de controle separado; o par natural é a **VLAN 210 (DC-HPC)** no Data Center, e o fluxo entre elas é o caso de uso que justifica o **LAG de 2 × 10G** e o **CAT 6A blindado**. |

### 4.5 VLANs de infraestrutura

| VLAN | Papel | Justificativa |
| :--- | :--- | :--- |
| **500 — GERENCIA** (Classe 1, **CS6**) | IPs de gerência de todos os switches, APs, controladoras e DIOs inteligentes, em **banda separada (*out-of-band*)** | Se a rede cair, a gerência precisa continuar de pé para diagnosticar. **CS6** é o *codepoint* padrão de tráfego de controle de rede (RFC 4594), fora da hierarquia de classes de usuário, com **2% de banda e sem descarte**. O acesso é restrito por ACL a estações do CPD. |
| **999 — BLACKHOLE** | **VLAN nativa dos troncos 802.1Q** e VLAN de destino de **toda porta de acesso não utilizada** (as 109 portas livres das 536 instaladas) | Duas defesas em uma: (1) desloca a VLAN nativa da default 1, mitigando **VLAN hopping por double tagging**; (2) uma porta livre em que alguém plugue um cabo não alcança nada — a VLAN 999 não tem SVI, não tem sub-rede e não é roteada. |

---

## 5. (3c-II) VLANs — Classificação de priorização

### 5.1 A cadeia completa: Classe → PHB → DSCP → CoS 802.1p → fila

Este é o mecanismo que faz a priorização sair do papel. **Cada VLAN carrega uma das 4 Classes de
Serviço da EEC**, e essa classe é traduzida em três marcações diferentes, cada uma operando numa
camada distinta:

```
  Aplicação
      │
      ▼
  [ CLASSE DE SERVIÇO DA EEC ]     ← definição de negócio (04-labs-e-qos §5)
      │
      ├──▶ DSCP (6 bits do campo DS, cabeçalho IP)   ← sobrevive ao roteamento L3, fim-a-fim
      │        EF 46 · AF41 34 · AF31 26 · AF21 18 · AF11 10 · BE 0 · CS6 48
      │
      ├──▶ CoS 802.1p (3 bits PCP da tag 802.1Q)     ← existe apenas dentro do tronco L2
      │        5 · 4 · 3 · 2 · 1 · 0 · 6
      │
      └──▶ FILA DE SAÍDA (hardware do switch/roteador)
               LLQ · CBWFQ · residual · fila de controle
```

### 5.2 ⛔ Tabela de mapeamento DiffServ das 4 classes

| Classe EEC | PHB | DSCP | CoS 802.1p | Fila | Banda | Descarte |
| :--- | :--- | ---: | :-: | :--- | ---: | :--- |
| **1 — Crítica** | **EF** | 46 | 5 | **LLQ** (*priority*) com *policer* | 5% | sem descarte |
| **2 — Tempo Real** | **AF41** | 34 | 4 | CBWFQ | 30% | WRED |
| **3 — Dados em Lote** | **AF31** / AF21 | 26 / 18 | 3 / 2 | CBWFQ | 38% | WRED |
| **4 — Serviços Gerais** | **AF11** / BE | 10 / 0 | 1 / 0 | banda residual | 25% | WRED agressivo |
| *Gerência* | CS6 | 48 | 6 | fila de controle | 2% | sem descarte |
| | | | | **TOTAL** | **100%** | |

> ⚠️ **Cuidado obrigatório (e pergunta provável na banca):** a Classe 1 é de **baixa vazão (até 2
> Mbps)**. A LLQ é uma fila de **prioridade estrita** — sem um *policer* limitando-a a 5%, um fluxo
> EF mal comportado (ou forjado) consumiria toda a banda do enlace e mataria as demais filas por
> inanição. O *policer* é o que torna a prioridade estrita segura.

### 5.3 Fronteira de confiança (*trust boundary*)

| Ponto da rede | Comportamento |
| :--- | :--- |
| **Porta de acesso** (switch do local técnico) | **A marcação é feita aqui.** A rede **não confia** no DSCP que o host envia — um aluno poderia marcar seu tráfego como EF. A classificação é por VLAN de origem, porta e (para VoIP/labs) ACL de porta L4. |
| **Troncos e núcleo** | A marcação é **confiada** (`trust dscp`). Re-classificar em cada salto custaria CPU e ciclos de ASIC sem ganho. |
| **Saída para a operadora** (roteador de borda) | **Remarcação** conforme o contrato de SLA MPLS L3VPN da Etapa 6 — o conjunto de PHBs interno da EEC não é necessariamente igual ao da concessionária. |

### 5.4 Justificativas de marcação (as três perguntas que a banca faz)

**a) Por que EF é exclusivo da Classe 1?**
Somente as VLANs **101 (LAB01-CTRL)**, **121 (LAB03-HAPTICO)** e **131 (LAB04-V2X)** recebem EF.
São fluxos de **suporte à vida e segurança física** com exigência de **< 5 ms e perda zero**:
comando de parada de um bisturi robótico, sincronização PTP em nanossegundos e alerta de colisão
veicular. EF é uma fila de prioridade estrita e **escassa por definição** — quanto mais tráfego for
admitido nela, menos ela vale.

**b) Por que VoIP ficou em AF41 e não em EF?** *(o contra-intuitivo — VoIP é o exemplo canônico de EF)*
A voz é sensível a jitter, mas seu limite ITU é de **< 150 ms de atraso fim-a-fim** e **< 1 ms de
jitter**, com **< 3% de perda tolerada**. São **duas ordens de grandeza acima** dos 5 ms e da perda
zero da Classe 1. Colocar a telefonia do campus em EF significaria **disputar a fila de prioridade
com o comando de parada de um bisturi robótico**. AF41 (Classe 2, CBWFQ com 30% de banda garantida)
atende folgadamente os 8 Kbps por chamada da tabela do enunciado, com garantia de banda e WRED.

**c) Por que Gerência em CS6 e BE só para alunos e visitantes?**
CS6 é o *codepoint* padronizado para tráfego de controle de rede, deliberadamente **fora** da
hierarquia de classes de usuário — a gerência não compete com aplicação, ela sobrevive a ela.
E **BE (DSCP 0)** fica restrito a **BIB-USER (41), DC-SRV-DEV (203), WIFI-ALUNOS (301) e
WIFI-VISIT (302)**: tráfego que o projeto define explicitamente como **melhor esforço**, consumindo
banda residual sob WRED agressivo.

### 5.5 Consolidação: VLANs por classe de serviço

| Classe | VLANs | Fila | Requisito dominante |
| :--- | :--- | :--- | :--- |
| **1 — Crítica** | 101, 121, 131, *500 (CS6)* | LLQ + *policer* / fila de controle | < 5 ms local · perda **0%** |
| **2 — Tempo Real** | 100, 120, 400 | CBWFQ 30% + WRED | < 20 ms local · < 100 ms intercontinental · perda < 0,1% |
| **3 — Dados em Lote** | 32, 110, 202, 210 | CBWFQ 38% + WRED | Vazão até 1 Gbps · < 1 ms local · perda **0%** (integridade) |
| **4 — Serviços Gerais** | 10, 20, 21, 22, 30, 31, 40, 41, 130, 200, 201, 203, 211, 220, 300, 301, 302, 310, 410 | Residual 25% + WRED agressivo | < 1 s (sensores) / < 2 s (web) · perda < 5% / < 1% |

---

## 6. (3d) Topologia lógica da rede

### 6.1 Onde mora cada função lógica

| Camada | Função lógica | Protocolos |
| :--- | :--- | :--- |
| **Acesso** (20 switches, L2) | Terminação das VLANs de usuário; **classificação e marcação** QoS; **802.1X + RADIUS** com VLAN dinâmica; PoE+; *port security*; portas livres em VLAN 999 | 802.1Q, 802.1p, 802.1X, RSTP/MSTP |
| **Distribuição** (4 switches L3, 24p SFP+) | **Roteamento inter-VLAN por SVI**; agregação dos lances verticais do prédio; fronteira L2↔L3; ACL entre VLANs do prédio; raiz do Spanning Tree | SVI, 802.1Q, **OSPF**, ACL |
| **Núcleo** (2 switches L3, 24p SFP+) | Roteamento entre prédios; **VRRP** para redundância de gateway; **política DiffServ**; ponto de entrada das 4 rotas de campus | **OSPF**, **VRRP**, DiffServ |
| **Fábrica do DC** (2 spines + 2 leaves) | Comutação Leste-Oeste entre VMs, cluster HPC, edge cloud | ECMP, 40/100 GbE |
| **Borda** (3 roteadores: **CE-LAPA-01**, **CE-LAPA-02** e **RTR-INTL-01**) | Saída WAN/MAN e Internet, NAT/PAT, dual-stack, **ACL sem estado em hardware** para a Science DMZ, **LLQ**. Os dois CEs são redundantes (malha MAN e trânsito comercial); o RTR-INTL-01 é dedicado ao caminho internacional. Roteadores **não** estão sujeitos a R-01, que restringe apenas switches a 16/24/48 portas — os **31 switches** permanecem inalterados. | BGP, DiffServ, NAT64 (via VNF) |

### 6.2 Roteamento inter-VLAN por SVI na distribuição

**Decisão:** o gateway padrão de cada VLAN de usuário é uma **SVI (Switched Virtual Interface) no
switch de distribuição do próprio prédio** — não no núcleo.

| Alternativa | Por que foi rejeitada / aceita |
| :--- | :--- |
| *Router-on-a-stick* (roteador externo com subinterfaces) | ❌ Todo tráfego inter-VLAN faria *hairpin* por um único enlace, criando gargalo e somando latência de software. |
| Roteamento centralizado no núcleo | ❌ Tráfego entre duas VLANs do **mesmo prédio** (ex.: docente na VLAN 31 acessando o servidor da sala na VLAN 32) atravessaria 110 m de fibra até o DC e voltaria — **duplicando desnecessariamente o atraso e consumindo o uplink de campus**. |
| **SVI na distribuição** ✅ | O roteamento é feito **em ASIC, à velocidade do fio** (~microssegundos), no ponto mais próximo dos dois extremos. Tráfego intra-prédio nunca sai do prédio. O uplink de campus fica reservado para tráfego que realmente vai ao Data Center. |

**Consequência para os labs:** o SVI da distribuição do **Acadêmico 2** é o gateway das VLANs 100,
101, 110, 120, 121, 130 e 131. É esse switch que aplica a ACL de isolamento entre laboratórios —
**LAB02-CLIMA não enxerga LAB03-TELEMED**, embora estejam no mesmo andar e no mesmo switch físico
de 48 portas.

### 6.3 Troncos 802.1Q

| Enlace | Modo | VLANs permitidas |
| :--- | :--- | :--- |
| Acesso → Distribuição (13 lances OM4, 10GBASE-SR) | **Tronco 802.1Q**, VLAN nativa **999** | Somente as VLANs presentes naquele andar + 300, 301, 302, 310, 400, 410, 500 (*pruning* manual) |
| Distribuição → Núcleo (4 rotas OS2, 10GBASE-LR; Acad. 2 em LAG 2×10G) | **Tronco 802.1Q**, VLAN nativa **999** | VLANs do prédio + VLANs de campus |
| Núcleo ↔ Leaf-Spine | Tronco / ECMP L3 | VLANs 200–220 |
| Porta de acesso com telefone IP + micro | **Porta de acesso + voice VLAN** | VLAN de dados do local (sem tag) + **VLAN 400** (com tag) |

> **Por que *pruning* manual e não VTP:** propagação automática de VLANs é uma fonte clássica de
> incidente (um switch com número de revisão alto apaga o banco de VLANs do domínio inteiro).
> Com 31 VLANs e 31 switches, a configuração manual é gerenciável e determinística — e limita o
> **escopo do domínio de broadcast** exatamente ao que cada tronco precisa carregar, reduzindo o
> tráfego de inundação nos uplinks.

### 6.4 OSPF como IGP

| Item | Decisão | Justificativa |
| :--- | :--- | :--- |
| Protocolo | **OSPF** (contrato §7: "OSPF interno") | Padrão aberto (RFC 2328), estado de enlace, convergência rápida e suporte nativo a **múltiplos caminhos de custo igual (ECMP)** — necessário para aproveitar os dois cores e a malha leaf-spine. Um protocolo vetor-distância não daria convergência nem visibilidade de topologia adequadas a uma rede de 31 nós L2/L3. |
| Estrutura de áreas | **Área 0 (backbone) = núcleo + Data Center**; **uma área não-backbone por prédio**, com o switch de distribuição como ABR | Sumarização na fronteira de cada prédio: uma instabilidade de enlace num andar do Acadêmico 1 **não gera recálculo de SPF** nos demais prédios. Isso protege o tempo de convergência visto pelos fluxos de Classe 1. *(Decisão nova — ver §12.2, D-14.)* |
| Métrica | Custo inversamente proporcional à largura de banda | Faz o LAG de 2×10G do Acadêmico 2 ser naturalmente preferido. |
| Autenticação | Autenticação criptográfica das adjacências | Impede injeção de rotas falsas a partir de uma porta de acesso comprometida. |
| Redistribuição | BGP ↔ OSPF apenas no roteador de borda, com filtros | Detalhado na Etapa 6. |

### 6.5 VRRP nos cores

Os **dois switches de core** compartilham um **endereço IP virtual por VLAN roteada no núcleo**,
que é o *next-hop* visto pelos switches de distribuição.

| Aspecto | Configuração |
| :--- | :--- |
| Papéis | Core #1 **mestre** para as VLANs de numeração par, Core #2 mestre para as ímpares (balanceamento de carga por VRRP group) — ambos ativos, nenhum ocioso. |
| *Failover* | Sub-segundo com temporizadores agressivos. Contra o limite ITU de **< 150 ms** para voz, uma comutação sub-segundo causa no máximo uma micro-interrupção; contra o limite de **< 60 s** de transferência de arquivos, é imperceptível. |
| *Tracking* | O VRRP acompanha o estado dos uplinks: se o Core #1 perde a conexão com a fábrica leaf-spine, ele **rebaixa sua prioridade** e entrega a mestria, evitando o clássico *blackhole* de "gateway ativo mas isolado". |
| Coerência com OSPF | Ambos os cores rodam OSPF na área 0 com custos idênticos → ECMP a partir da distribuição. VRRP resolve o **gateway L2**; OSPF resolve o **caminho L3**. |

### 6.6 Spanning Tree e estabilidade L2

| Item | Configuração | Justificativa |
| :--- | :--- | :--- |
| Protocolo | **RSTP / MSTP** por grupo de VLANs | Convergência em segundos (contra ~50 s do STP clássico). |
| Raiz | Fixada no **switch de distribuição de cada prédio** | Impede que um switch de acesso (ou um switch pirata plugado numa sala de aula) vire raiz e inverta a topologia lógica. |
| Portas de acesso | *Edge port* / PortFast + **BPDU Guard** | A porta entra em *forwarding* imediatamente (sem 30 s de *listening/learning*, o que quebraria DHCP e 802.1X) e é desativada se receber BPDU. |
| Proteção adicional | *Root Guard* nos troncos descendentes, *Storm Control* em broadcast/multicast/unknown-unicast | Limita o impacto de uma tempestade de broadcast ao andar de origem. |

### 6.7 Serviços de rede que sustentam a topologia lógica

| Serviço | Onde roda | Papel |
| :--- | :--- | :--- |
| **DHCP / DHCPv6** | VNF no Data Center, com *relay* nas SVIs da distribuição | Pools por VLAN, a partir do 20º endereço (§8.4). |
| **DNS / DNS64** | VNF no Data Center | Resolução interna + síntese AAAA (§9). |
| **RADIUS** | VNF no Data Center | 802.1X com **atribuição dinâmica de VLAN** — é o que permite que WIFI-CORP, WIFI-ALUNOS, VOIP e IOT-CAMPUS sejam VLANs de campus sem configuração por porta. |
| **Controladora Wi-Fi (WLC)** | VNF no Data Center | Gerencia os 53 APs, faz *roaming* entre prédios, aplica a VLAN e o DSCP corretos ao tráfego wireless (mapeamento **WMM ↔ DSCP**). |
| **NTP / PTP** | Núcleo + VLAN 101 | PTP para o Lab 01 (sincronização em nanossegundos); NTP para os demais (correlação de log e SIEM). |

📎 O diagrama **`diagramas/topologia-campus-lapa.svg`** representa esta topologia lógica sobreposta
à física, indicando as SVIs de distribuição, os dois cores em VRRP, a malha leaf-spine e o desvio
da Science DMZ.

---

## 7. (3e) Seleção de equipamentos

> **R-08 cobra nominalmente a quantidade de portas de cada equipamento ativo.** Ela está em
> **negrito** em todas as tabelas desta seção e reproduzida no diagrama topológico.
> **R-01 restringe os switches a 16, 24 ou 48 portas** — nenhum equipamento abaixo foge disso.

### 7.1 Camada de acesso — 20 switches

| Local | Qtd | Modelo/porte | **Portas** | Tecnologia | Uplink |
| :--- | ---: | :--- | :-: | :--- | :--- |
| Administrativo, andares 1–5 | 5 | Switch acesso PoE+ | **24p** | 1000BASE-T | 10GBASE-SR (OM4) |
| Acadêmico 1, térreo (pós-graduação) | 1 | Switch acesso PoE+ | **16p** | 1000BASE-T | 10GBASE-SR (OM4) |
| Acadêmico 1, andares 1,2,3,5,6 | 5 | Switch acesso PoE+ | **16p** | 1000BASE-T | 10GBASE-SR (OM4) |
| Acadêmico 1, andar 4 (labs de ensino) | 2 | Switch acesso PoE+ | **48p** | 1000BASE-T | 10GBASE-SR (OM4) |
| Acadêmico 2, térreo | 1 | Switch acesso PoE+ | **16p** | 1000BASE-T | 10GBASE-SR (OM4) |
| Acadêmico 2, 1º andar (docentes) | 1 | Switch acesso PoE+ | **24p** | 1000BASE-T | 10GBASE-SR (OM4) |
| **Acadêmico 2, 2º andar (labs de pesquisa)** | **2** | **Switch acesso** | **48p** | **10GBASE-T · F/UTP CAT 6A** | 10GBASE-SR (OM4) |
| Biblioteca, térreo | 1 | Switch acesso PoE+ | **48p** | 1000BASE-T | 10GBASE-SR (OM4) |
| Biblioteca, 1º andar | 1 | Switch acesso PoE+ | **16p** | 1000BASE-T | 10GBASE-SR (OM4) |
| Data Center, CPD | 1 | Switch acesso | **24p** | 1000BASE-T | 10 GbE ao core |
| **Total de portas de acesso instaladas** | **20** | | **536** | | |

**Verificação da restrição R-01 e do fechamento com a Etapa 4:**

| Prédio | Cálculo | Portas | Ativos | Folga |
| :--- | :--- | ---: | ---: | ---: |
| Administrativo | 5 × 24 | 120 | 110 | 10 |
| Acadêmico 1 | 1×16 + 5×16 + 2×48 | 192 | 136 | 56 |
| Acadêmico 2 | 16 + 24 + 2×48 | 136 | 117 | 19 |
| Biblioteca | 48 + 16 | 64 | 42 | 22 |
| Data Center (CPD) | 1 × 24 | 24 | 22 | 2 |
| **TOTAL** | | **536** | **427** | **109 (20%)** |

> ✅ **536 portas instaladas, 427 ativas, ocupação de 80%** — os 41 pontos cabeados em reserva no
> patch panel absorvem os **5 gateways LoRaWAN/NB-IoT** dos tetos (restando 36) e a folga de portas
> comporta telefones IP
> adicionais e o crescimento previsto. Fecha com os **468 pontos** e os **26 patch panels** da
> Etapa 4.

### 7.2 Por que 16 / 24 / 48 e não "o número exato de portas"

A restrição R-01 é do enunciado, mas ela é também **boa engenharia**, e a justificativa é o que a
banca vai cobrar:

| Argumento | Detalhe |
| :--- | :--- |
| **Padronização e sobressalente** | Três SKUs para 20 switches significam **um sobressalente por porte** cobrindo todo o campus. Com portes arbitrários, o estoque de peças seria proibitivo e o MTTR (tempo de reparo) subiria de horas para dias. |
| **Densidade × domínio de falha** | Onde a densidade é alta e o tráfego é crítico, o projeto usa **2 × 48p** em vez de um único chassi maior: o andar 4 do Acadêmico 1 (80 micros) e o 2º andar do Acadêmico 2 (4 laboratórios). Dois switches significam que **uma falha derruba metade do andar**, não o andar todo. Nos labs de pesquisa isso é a diferença entre suspender dois laboratórios e suspender quatro. |
| **Ajuste ao ponto de demanda** | Andares de baixa densidade (salas de aula do Acadêmico 1 com 1 micro/sala, 1º andar da Biblioteca) recebem **16p** — pagar por 48 portas ociosas contraria o foco de **Sustentabilidade** da EEC (consumo elétrico permanente por porta) e a economia do projeto. |
| **Escalabilidade normativa** | Ocupação de **80%** deixa 20% de folga por armário, dentro da faixa recomendada pela norma para crescimento sem re-lançamento de infraestrutura. É a mesma escalabilidade de 20% adotada em D-03 no cabeamento. |
| **PoE+** | Todos os switches que alimentam APs 802.11ax e telefones IP são **PoE+ (802.3at, 30 W/porta)**. A exceção é o 2º andar do Acadêmico 2 (10GBASE-T, instrumentação alimentada localmente) e o switch do CPD. |

### 7.3 Camadas superiores — 11 switches

| Função | Qtd | **Portas** | Porte | Observação |
| :--- | ---: | :-: | :--- | :--- |
| **Distribuição** (térreo de cada prédio) | 4 | **24p SFP+** | L3 | Roteamento inter-VLAN por **SVI**, 802.1Q, **OSPF** (ABR de área). Agrega os lances verticais do prédio e sobe ao núcleo. |
| **Core** (Data Center) | 2 | **24p SFP+** | L3 | Redundantes, **VRRP + OSPF**, aplicação da **política DiffServ**. Concentram as 4 rotas de campus. |
| **Spine** (Data Center) | 2 | **16p 40/100GbE** | L2/L3 | Malha **leaf-spine**; todo par de servidores a 2 saltos. |
| **Leaf** (Data Center) | 2 | **48p 10GBASE-T/SFP+** | L2/L3 | Cluster HPC e servidores virtualizados; **F/UTP CAT 6A** até o cluster. |
| **Fibra dos jardins** | 1 | **16p SFP** | L2 | Rack dedicado no DC; alimenta os **8 APs externos** por fibra + conversor + PoE. |

**Dimensionamento de portas da distribuição (exemplo, prédio Acadêmico 1 — o mais exigente):**

| Uso | Portas |
| :--- | ---: |
| Uplinks dos 7 switches de acesso (13 lances verticais no campus, 6 neste prédio + térreo local) | 7 |
| Uplinks ao Core #1 e ao Core #2 | 2 |
| Reserva para segundo uplink por andar (fibras escuras) | 7 |
| Gerência / *stacking* / expansão | 8 |
| **Total ocupado / disponível** | **16 / 24** |

> As **24 portas SFP+** da distribuição não são excesso: elas comportam o **uplink duplo por andar**
> (usando as fibras escuras do lance) e a subida **dupla ao núcleo**, que é o que materializa a
> redundância da §2.3 sem trocar de equipamento.

### 7.4 Demais equipamentos ativos

| Equipamento | Qtd | **Portas / Rádios** | Papel |
| :--- | ---: | :--- | :--- |
| **AP 802.11ax interno PoE+** | **45** | 1 porta 1 GbE PoE+ · rádios 2,4/5 GHz + **BT5 integrado** | Cobertura Wi-Fi 6 interna de todos os prédios; BT5 para beacons e sensores do Lab 04 (R-07) |
| **AP 802.11ax externo** | **8** | 1 porta 1 GbE PoE · postes de 4 m | Jardins internos (≈ 6.400 m²); alimentados por fibra + conversor + injetor PoE em caixa hermética |
| **Gateways LoRaWAN/NB-IoT** | **5** (1 por teto de prédio) | Backhaul **Ethernet 1 GbE** | Estações base do Lab 04; conectam-se ao switch de acesso do último andar, VLAN 310. Ocupam **5 dos 41 pontos de reserva** (restam 36), sem alterar os 427 ativos nem os 468 cabeados |
| **Roteadores de borda** | **3** | Encaminhamento **em hardware** + **LLQ** | **CE-LAPA-01** e **CE-LAPA-02** redundantes (malha MAN e trânsito comercial) + **RTR-INTL-01** dedicado ao caminho internacional. Saída WAN/MAN e Internet; **ACL sem estado em hardware** para a Science DMZ (§11); requisito explícito do Lab 03. **Roteadores não estão sujeitos a R-01**, que vale só para switches de 16/24/48 portas |
| **Controladora Wi-Fi (WLC)** | 1 | — | **Virtualizada como VNF** no Data Center (§10) |
| **TOTAL DE SWITCHES** | **31** | 20 acesso + 4 distribuição + 2 core + 2 spine + 2 leaf + 1 jardins | |

> **Por que encaminhamento em hardware nos roteadores de borda:** o Lab 03 exige **< 20 ms no campus**
> e **jitter < 1 ms** para o controle háptico, com **0% absoluto de perda**. Um roteador com
> encaminhamento em software introduz variabilidade de atraso proporcional à carga de CPU —
> exatamente o tipo de jitter que a teleoperação não tolera. O encaminhamento em ASIC entrega
> atraso determinístico independente da carga. A **LLQ** no mesmo equipamento é o que garante que
> o tráfego EF saia primeiro na porta de saída para a WAN.

### 7.5 Requisitos funcionais comuns a todos os switches

| Requisito | Onde é usado neste projeto |
| :--- | :--- |
| **802.1Q** (VLAN tagging) | Todos os troncos (§6.3) |
| **802.1p** (CoS) | Marcação e enfileiramento L2 (§5.1) |
| **802.1X + RADIUS** | Autenticação e **VLAN dinâmica** em todas as portas de acesso e no Wi-Fi |
| **Auto-sense / auto-MDIX** | Exigência literal de R-01 (Ethernet / Fast / Gigabit) |
| **PoE+ (802.3at)** | APs 802.11ax e telefones IP |
| **DiffServ (múltiplas filas por porta, LLQ/CBWFQ/WRED)** | §5.2 |
| **LACP** | LAG de 2 × 10G do Acadêmico 2 |
| **MACsec** | Criptografia dos enlaces de campus (chaves fornecidas pelo **KMS do Lab 01** — amarração de inovação) |
| **NetFlow / IPFIX + SPAN** | Telemetria para SIEM e **espelhamento para o IDS passivo** da Science DMZ (§11) |
| **Fonte redundante** | Distribuição, núcleo e fábrica do Data Center |

---

## 8. (4a) Endereçamento IPv4 e IPv6

### 8.1 ⛔ Plano IPv4 — `142.107.0.0/16`

> **Princípio:** o `/16` é a faixa de **toda a universidade**, não só da Lapa. Reservar espaço para
> Perdizes, Vila Mariana e a infraestrutura comum **agora** é o que permite que a Etapa 6 (MAN/WAN)
> use o mesmo `/16` sem renumeração — e é o que torna possível **sumarizar rotas** no BGP e no OSPF,
> reduzindo a tabela de roteamento e o tempo de convergência.

#### Nível 1 — por campus

| Bloco | Destino | Endereços |
| :--- | :--- | ---: |
| `142.107.0.0/18` | **Campus Lapa (EEC)** | 16.384 |
| `142.107.64.0/18` | Campus Perdizes (Adm. e Economia) | 16.384 |
| `142.107.128.0/18` | Campus Vila Mariana (Artes e Design) | 16.384 |
| `142.107.192.0/18` | Infraestrutura comum e WAN | 16.384 |

#### Nível 2 — dentro do campus Lapa

| Bloco | Destino | Endereços |
| :--- | :--- | ---: |
| `142.107.0.0/21` | Prédio Administrativo | 2.048 |
| `142.107.8.0/21` | Prédio Acadêmico 1 | 2.048 |
| `142.107.16.0/21` | Prédio Acadêmico 2 | 2.048 |
| `142.107.24.0/21` | Biblioteca | 2.048 |
| `142.107.32.0/21` | Data Center (inclui `142.107.36.0/24` = **pool NAT64**) | 2.048 |
| `142.107.40.0/22` | Wi-Fi corporativo (VLAN 300) | 1.024 |
| `142.107.44.0/21` | Wi-Fi de alunos (VLAN 301) | 2.048 |
| `142.107.52.0/23` | Wi-Fi de visitantes (VLAN 302) | 512 |
| `142.107.54.0/23` | VoIP (VLAN 400) | 512 |
| `142.107.56.0/22` | IoT de campus (VLAN 310) | 1.024 |
| `142.107.60.0/24` | Gerência *out-of-band* (VLAN 500) | 256 |
| `142.107.61.0/24` | Impressoras (VLAN 410) | 256 |
| `142.107.62.0/23` | Reserva de expansão do campus Lapa | 512 |

#### Nível 3 — infraestrutura comum

| Bloco | Destino |
| :--- | :--- |
| `142.107.192.0/24` | Enlaces WAN ponto-a-ponto (`/30` por circuito) |
| `142.107.193.0/24` | Loopbacks de roteadores e switches L3 (`/32`) |
| `142.107.194.0/24` | DMZ institucional (serviços publicados) |
| `142.107.195.0/24` | **Science DMZ** (caminho de baixo atraso) |
| `142.107.196.0/24` | **Pool PAT** de saída para Internet dos prédios IPv4 |
| `142.107.197.0/24` – `142.107.199.0/24` | Reserva |

> **Por que um `/21` por prédio e não um `/24`:** um `/21` (2.048 endereços) permite aplicar **VLSM**
> internamente com blocos alinhados por VLAN (`/26`, `/27`, `/28`) **sem fragmentar** e mantendo a
> rota do prédio **sumarizável numa única entrada** anunciada pelo ABR de OSPF. Isso é o que faz uma
> instabilidade de VLAN dentro de um prédio não propagar recálculo de SPF para o resto do campus.
>
> **Por que VLSM e não `/24` para tudo:** a VLAN 32 (ACAD2-DOC-SRV) tem 5 servidores. Um `/24`
> desperdiçaria 249 endereços **e**, mais importante, criaria um **domínio de broadcast
> desnecessariamente grande** — em segmentos de servidor, o dimensionamento apertado (`/28`) é uma
> medida de segurança e de higiene de ARP, não só de economia de endereços.

### 8.2 ⛔ Plano IPv6 — `20a1:db8::/32`

Hierarquia: **`/32` → `/48` por campus → `/56` por prédio → `/64` por VLAN**.

| Prefixo | Destino |
| :--- | :--- |
| `20a1:db8:0::/48` | **Campus Lapa** |
| `20a1:db8:1::/48` | Campus Perdizes |
| `20a1:db8:2::/48` | Campus Vila Mariana |
| `20a1:db8:ffff::/48` | Enlaces WAN e loopbacks |

#### Dentro do campus Lapa

| Prefixo | Prédio | Estado |
| :--- | :--- | :--- |
| `20a1:db8:0:0000::/56` | Administrativo | *reservado — IPv4 hoje* |
| `20a1:db8:0:0100::/56` | Acadêmico 1 | *reservado — IPv4 hoje* |
| **`20a1:db8:0:0200::/56`** | **Acadêmico 2** | **IPv6 NATIVO em produção (R-03)** |
| `20a1:db8:0:0300::/56` | Biblioteca | *reservado — IPv4 hoje* |
| `20a1:db8:0:0400::/56` | Data Center | **dual-stack** |
| `20a1:db8:0:0500::/56` | Serviços de campus | dual-stack conforme migração |

> **R-03 na prática:** o enunciado determina que **só o Prédio de Pesquisa e Extensão (Acadêmico 2)
> tem IPv6 num primeiro momento**. O projeto **reserva o espaço de todos os prédios desde já**
> (custo zero, já que o `/32` comporta 65.536 `/48`) para que a migração futura seja uma mudança de
> configuração, **não uma renumeração**. Renumerar IPv6 depois significaria refazer ACLs, regras de
> firewall, registros de DNS e políticas de QoS — exatamente o tipo de dívida técnica que um plano
> hierárquico bem-feito evita.

**Por que `/64` em todo segmento final, sem exceção:** o **SLAAC (RFC 4862)** e a formação de
endereços por EUI-64 **exigem** prefixo `/64`. Usar `/126` ou `/112` em segmento de host quebraria a
autoconfiguração e algumas implementações de descoberta de vizinhos. Um `/56` por prédio entrega
**256 sub-redes `/64`** — folga de duas ordens de grandeza sobre as 7 VLANs do Acadêmico 2.

#### Método de atribuição por tipo de segmento

| Segmento | Método | Justificativa |
| :--- | :--- | :--- |
| VLANs de **usuário** (30, 31, e as demais na migração) | **SLAAC + RDNSS** (RFC 8106) | Zero estado no servidor, zero configuração no cliente. RDNSS entrega o DNS no próprio Router Advertisement, dispensando DHCPv6 só para isso. |
| VLANs de **servidor e de laboratório** (32, 100, 101, 110, 120, 121, 130, 131, 200–220) | **DHCPv6 *stateful*** | **Endereçamento determinístico** — é a condição para escrever ACL por host, correlacionar telemetria e auditar o SIEM. Um endereço SLAAC com *privacy extensions* (RFC 8981) muda ao longo do dia e tornaria a ACL da Science DMZ impossível de manter. |
| **Infraestrutura** (SVIs, loopbacks, enlaces) | **Estático** | Previsibilidade absoluta para roteamento e gerência. |
| Todos | **Link-local `fe80::/10`** | Obrigatório; usado por OSPFv3 e ND. |
| ULA (`fc00::/7`) | **Não utilizada** | O `20a1:db8::/32` já é o bloco atribuído à universidade; introduzir ULA em paralelo criaria seleção de endereço de origem ambígua (RFC 6724) sem benefício. |

**Prefixo NAT64:** `64:ff9b::/96` (*well-known*, RFC 6052) · **Pool IPv4 de tradução:**
`142.107.36.0/24` (dentro do `/21` do Data Center). Ver §9.

### 8.3 ⛔ Tabela de endereçamento por VLAN

**Convenção do projeto:** o **gateway é sempre o primeiro endereço útil** (`.1` do bloco); a **faixa
DHCP começa no 20º endereço** do bloco — os 19 primeiros são reservados a infraestrutura estática
(gateway VRRP, SVIs físicas dos dois cores, controladoras, impressoras, gateways IoT, sondas).

| VLAN | Nome | Sub-rede IPv4 | Máscara | Gateway | Faixa DHCP | Broadcast | Hosts úteis | Prefixo IPv6 |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- |
| 10 | ADM-CORP | `142.107.0.0/24` | 255.255.255.0 | `142.107.0.1` | `.0.20` – `.0.254` | `142.107.0.255` | 254 | `20a1:db8:0:0000::/64` |
| 20 | ACAD1-AULA | `142.107.8.0/26` | 255.255.255.192 | `142.107.8.1` | `.8.20` – `.8.62` | `142.107.8.63` | 62 | `20a1:db8:0:0100::/64` |
| 21 | ACAD1-LABENS | `142.107.9.0/24` | 255.255.255.0 | `142.107.9.1` | `.9.20` – `.9.254` | `142.107.9.255` | 254 | `20a1:db8:0:0101::/64` |
| 22 | ACAD1-POS | `142.107.8.64/27` | 255.255.255.224 | `142.107.8.65` | `.8.84` – `.8.94` | `142.107.8.95` | 30 | `20a1:db8:0:0102::/64` |
| 30 | ACAD2-AULA | `142.107.16.0/27` | 255.255.255.224 | `142.107.16.1` | `.16.20` – `.16.30` | `142.107.16.31` | 30 | `20a1:db8:0:0200::/64` |
| 31 | ACAD2-DOC | `142.107.16.32/27` | 255.255.255.224 | `142.107.16.33` | `.16.52` – `.16.62` | `142.107.16.63` | 30 | `20a1:db8:0:0201::/64` |
| 32 | ACAD2-DOC-SRV | `142.107.16.64/28` | 255.255.255.240 | `142.107.16.65` | *estático / DHCPv6 stateful* | `142.107.16.79` | 14 | `20a1:db8:0:0202::/64` |
| **100** | LAB01-QUANT | `142.107.17.0/26` | 255.255.255.192 | `142.107.17.1` | *DHCPv6 stateful* | `142.107.17.63` | 62 | `20a1:db8:0:0203::/64` |
| **101** | LAB01-CTRL | `142.107.17.64/28` | 255.255.255.240 | `142.107.17.65` | *estático* | `142.107.17.79` | 14 | `20a1:db8:0:0204::/64` |
| **110** | LAB02-CLIMA | `142.107.18.0/26` | 255.255.255.192 | `142.107.18.1` | *DHCPv6 stateful* | `142.107.18.63` | 62 | `20a1:db8:0:0205::/64` |
| **120** | LAB03-TELEMED | `142.107.19.0/26` | 255.255.255.192 | `142.107.19.1` | *DHCPv6 stateful* | `142.107.19.63` | 62 | `20a1:db8:0:0206::/64` |
| **121** | LAB03-HAPTICO | `142.107.19.64/28` | 255.255.255.240 | `142.107.19.65` | *estático* | `142.107.19.79` | 14 | `20a1:db8:0:0207::/64` |
| **130** | LAB04-IOT | `142.107.20.0/26` | 255.255.255.192 | `142.107.20.1` | *DHCPv6 stateful* | `142.107.20.63` | 62 | `20a1:db8:0:0208::/64` |
| **131** | LAB04-V2X | `142.107.20.64/28` | 255.255.255.240 | `142.107.20.65` | *estático* | `142.107.20.79` | 14 | `20a1:db8:0:0209::/64` |
| 40 | BIB-ADM | `142.107.24.0/27` | 255.255.255.224 | `142.107.24.1` | `.24.20` – `.24.30` | `142.107.24.31` | 30 | `20a1:db8:0:0300::/64` |
| 41 | BIB-USER | `142.107.24.32/27` | 255.255.255.224 | `142.107.24.33` | `.24.52` – `.24.62` | `142.107.24.63` | 30 | `20a1:db8:0:0301::/64` |
| 200 | DC-SRV-INTRA | `142.107.32.0/28` | 255.255.255.240 | `142.107.32.1` | *estático* | `142.107.32.15` | 14 | `20a1:db8:0:0400::/64` |
| 201 | DC-SRV-ADM | `142.107.32.16/28` | 255.255.255.240 | `142.107.32.17` | *estático* | `142.107.32.31` | 14 | `20a1:db8:0:0401::/64` |
| 202 | DC-SRV-BD | `142.107.32.32/28` | 255.255.255.240 | `142.107.32.33` | *estático* | `142.107.32.47` | 14 | `20a1:db8:0:0402::/64` |
| 203 | DC-SRV-DEV | `142.107.32.48/28` | 255.255.255.240 | `142.107.32.49` | *estático* | `142.107.32.63` | 14 | `20a1:db8:0:0403::/64` |
| **210** | DC-HPC | `142.107.33.0/26` | 255.255.255.192 | `142.107.33.1` | *estático* | `142.107.33.63` | 62 | `20a1:db8:0:0404::/64` |
| 211 | DC-EDGE | `142.107.34.0/26` | 255.255.255.192 | `142.107.34.1` | *orquestrado (K8s)* | `142.107.34.63` | 62 | `20a1:db8:0:0405::/64` |
| 220 | DC-CPD | `142.107.35.0/27` | 255.255.255.224 | `142.107.35.1` | `.35.20` – `.35.30` | `142.107.35.31` | 30 | `20a1:db8:0:0406::/64` |
| 300 | WIFI-CORP | `142.107.40.0/22` | 255.255.252.0 | `142.107.40.1` | `.40.20` – `.43.254` | `142.107.43.255` | 1.022 | `20a1:db8:0:0500::/64` |
| 301 | WIFI-ALUNOS | `142.107.44.0/21` | 255.255.248.0 | `142.107.44.1` | `.44.20` – `.51.254` | `142.107.51.255` | 2.046 | `20a1:db8:0:0501::/64` |
| 302 | WIFI-VISIT | `142.107.52.0/23` | 255.255.254.0 | `142.107.52.1` | `.52.20` – `.53.254` | `142.107.53.255` | 510 | `20a1:db8:0:0502::/64` |
| 310 | IOT-CAMPUS | `142.107.56.0/22` | 255.255.252.0 | `142.107.56.1` | `.56.20` – `.59.254` | `142.107.59.255` | 1.022 | `20a1:db8:0:0503::/64` |
| 400 | VOIP | `142.107.54.0/23` | 255.255.254.0 | `142.107.54.1` | `.54.20` – `.55.254` | `142.107.55.255` | 510 | `20a1:db8:0:0504::/64` |
| 410 | IMPRESSORAS | `142.107.61.0/24` | 255.255.255.0 | `142.107.61.1` | *reserva DHCP estática* | `142.107.61.255` | 254 | `20a1:db8:0:0506::/64` |
| 500 | GERENCIA | `142.107.60.0/24` | 255.255.255.0 | `142.107.60.1` | *estático* | `142.107.60.255` | 254 | `20a1:db8:0:0505::/64` |
| 999 | BLACKHOLE | — (sem SVI, sem rota) | — | — | — | — | — | — |

> **Nota sobre o gateway:** em VLANs cujo SVI está nos **cores** (200–220 e VLANs de campus), o
> endereço `.1` é o **IP virtual do VRRP**; os endereços físicos do Core #1 e do Core #2 ocupam `.2`
> e `.3`, dentro dos 19 reservados. Nas VLANs de prédio, `.1` é o SVI do switch de distribuição.

### 8.4 Verificação de dimensionamento (hosts previstos × hosts úteis)

| VLAN | Hosts previstos (contrato §1) | Hosts úteis | Ocupação |
| ---: | :--- | ---: | ---: |
| 10 ADM-CORP | 100 micros | 254 | 39% |
| 20 ACAD1-AULA | 20 micros | 62 | 32% |
| 21 ACAD1-LABENS | 80 micros | 254 | 31% |
| 22 ACAD1-POS | 5 micros | 30 | 17% |
| 30 ACAD2-AULA | 5 micros | 30 | 17% |
| 31 ACAD2-DOC | 15 micros | 30 | 50% |
| 32 ACAD2-DOC-SRV | 5 servidores | 14 | 36% |
| 100/110/120/130 (labs) | ~20 pontos por laboratório (80 pontos ÷ 4 labs) | 62 cada | ~32% |
| 101/121/131 (controle) | Poucos nós de sinalização/instrumentação | 14 cada | — |
| 40 BIB-ADM | 14 funcionários | 30 | 47% |
| 41 BIB-USER | 20 baias de consulta | 30 | 67% |
| 200–203 (servidores) | 4 + 3 + 2 + 5 = **14 VMs institucionais** | 14 cada | ≤ 36% |
| 220 DC-CPD | 20 micros | 30 | 67% |
| 300 WIFI-CORP | 95 professores + 134 administrativos, ~2 dispositivos/pessoa = 458 | 1.022 | 45% |
| 301 WIFI-ALUNOS | **1.350 alunos** × ~1,5 dispositivos ≈ 2.025 | 2.046 | 99% |
| 410 IMPRESSORAS | **18 impressoras** de rede | 254 | 7% |
| 500 GERENCIA | 31 switches + 53 APs + 3 roteadores de borda + 5 gateways IoT + DIOs + controladoras ≈ 105 | 254 | 41% |

> Todas as VLANs cabeadas operam **abaixo de 70% de ocupação**, o que preserva a margem de
> escalabilidade de 20% (D-03) coerentemente entre o plano de endereçamento e o plano de portas.
> As **18 impressoras têm VLAN própria** desde a atualização do contrato em 13/08: a **VLAN 410
> (IMPRESSORAS)**, `142.107.61.0/24`, de campus, Classe 4 / AF11, com **reserva DHCP estática** por
> MAC. Isso isola dispositivos que não fazem 802.1X (entram por **MAB**) das VLANs de usuário, sem
> custo de QoS — o perfil de tráfego continua sendo o da Classe 4.

---

## 9. (4b) Solução de integração IPv4 ↔ IPv6

### 9.1 O problema criado pela R-03

A Premissa 2c do enunciado determina: **o único prédio com endereçamento IPv6 num primeiro momento
é o de Pesquisa e Extensão (Acadêmico 2); os demais operam com IPv4**. Isso cria uma
**heterogeneidade obrigatória**, não acidental:

| Origem | Destino | Problema |
| :--- | :--- | :--- |
| Estação **IPv6-only** do Acadêmico 2 | Servidor **IPv4-only** do Data Center (intranet, e-mail, FTP, ERP) | Sem tradução, **não há comunicação**: IPv6 e IPv4 não são interoperáveis no nível do cabeçalho. |
| Estação IPv6-only do Acadêmico 2 | Serviço IPv4-only na Internet | Idem, agravado por ser tráfego que sai do campus. |

### 9.2 Solução adotada: **dual-stack no núcleo + NAT64/DNS64 na borda de tradução**

A solução tem duas camadas, e é importante entender que **elas não competem — elas se completam**:

| Camada | Onde | O que resolve |
| :--- | :--- | :--- |
| **1. Dual-stack** | Núcleo, distribuição, Data Center e servidores institucionais | Todo recurso **compartilhado** ganha endereço IPv4 **e** IPv6. Um servidor dual-stack é alcançado nativamente pelo Acadêmico 2 (via IPv6) **e** pelos demais prédios (via IPv4), **sem nenhuma tradução**. Este é o caminho preferencial: tradução é sempre a segunda melhor opção. |
| **2. NAT64 + DNS64** | **VNF no Data Center** (§10) | Cobre o que **sobra**: sistemas legados IPv4-only que não podem ser migrados (ERP escolar, appliances antigos) e a Internet IPv4. |

> **Por que dual-stack primeiro:** cada pacote que passa pelo tradutor paga latência de tradução,
> perde a semântica fim-a-fim e quebra aplicações que carregam literais IP no *payload*. Fazendo
> dual-stack no Data Center, **a maioria esmagadora do tráfego do Acadêmico 2 nunca toca o NAT64.**
> O tradutor fica reservado para a exceção — e, sendo exceção, seu dimensionamento (e seu custo de
> latência) deixa de ser crítico. **Note que os fluxos de Classe 1 e 3 dos laboratórios são
> internos e dual-stack: eles nunca atravessam o tradutor.**

### 9.3 ⭐ Fluxo passo a passo — estação IPv6-only do Acadêmico 2 → servidor IPv4 do campus

**Cenário:** uma estação do **Lab 02 (VLAN 110, `20a1:db8:0:0205::/64`)** precisa acessar o
**servidor de arquivos institucional legado**, que só tem IPv4 — endereço `142.107.32.10`
(VLAN 200, DC-SRV-INTRA).

| # | Passo | Detalhe técnico |
| :-: | :--- | :--- |
| **1** | A estação faz uma consulta DNS por `arquivos.eec.usp.br`, pedindo o registro **AAAA** (IPv6) | O resolvedor configurado por **DHCPv6 stateful** é o **DNS64 (VNF no Data Center)**. |
| **2** | O DNS64 consulta o DNS autoritativo e **não encontra registro AAAA** — só o **A** `142.107.32.10` | O servidor é IPv4-only; ele não tem AAAA e não vai ter. |
| **3** | O DNS64 **sintetiza um registro AAAA** embutindo o endereço IPv4 no prefixo NAT64 | `64:ff9b::` + `142.107.32.10` (0x8E6B200A) → **`64:ff9b::8e6b:200a`**. Isso é a codificação da **RFC 6052** para o prefixo *well-known* `64:ff9b::/96`. |
| **4** | A estação recebe esse AAAA e **acha que está falando IPv6 nativo** | ⭐ **Ponto-chave: a estação não sabe que existe tradução.** Nenhum software, agente ou configuração especial é instalado nela. |
| **5** | A estação envia o pacote para `64:ff9b::8e6b:200a` | O SVI do switch de distribuição do Acadêmico 2 é seu gateway IPv6. |
| **6** | O roteamento entrega o pacote ao **NAT64 (VNF no Data Center)** | A rota para `64:ff9b::/96` é anunciada por **OSPFv3** apontando para a VNF NAT64. É roteamento normal — nenhuma mágica. |
| **7** | O **NAT64 traduz o cabeçalho** (RFC 6146 — NAT64 *stateful*) | Extrai `142.107.32.10` dos 32 bits finais do destino IPv6 → vira o destino IPv4. Aloca um IP+porta do **pool `142.107.36.0/24`** como origem IPv4 e grava a **sessão na tabela de estado**. |
| **8** | O pacote IPv4 chega ao servidor `142.107.32.10` | Do ponto de vista do servidor, é um cliente IPv4 comum vindo de `142.107.36.x`. **⭐ O servidor legado também não sabe que existe tradução.** |
| **9** | A resposta volta para `142.107.36.x` | O roteamento entrega ao NAT64, que consulta a tabela de estado. |
| **10** | O NAT64 traduz de volta para IPv6 e entrega à estação | Destino: o endereço IPv6 real da estação no `20a1:db8:0:0205::/64`. |

```
  Estação IPv6-only              DNS64 (VNF)           NAT64 (VNF)         Servidor IPv4-only
  Lab 02 · VLAN 110                  DC                    DC              VLAN 200 · DC
  20a1:db8:0:0205::x                                                       142.107.32.10
        │                              │                     │                     │
        │──(1) AAAA? arquivos.eec ────▶│                     │                     │
        │                              │──(2) só existe A ───┼─────────────────────│
        │◀─(3) AAAA sintetizado ───────│                     │                     │
        │      64:ff9b::8e6b:200a      │                     │                     │
        │                                                    │                     │
        │──(5,6) pacote IPv6 dst 64:ff9b::8e6b:200a ────────▶│                     │
        │              (rota /96 anunciada por OSPFv3)       │                     │
        │                                                    │──(7,8) IPv4 ───────▶│
        │                                                    │  src 142.107.36.x   │
        │                                                    │  dst 142.107.32.10  │
        │                                                    │◀─(9) resposta ──────│
        │◀─(10) pacote IPv6 traduzido ───────────────────────│                     │
```

**Custo de QoS da tradução:** a VNF NAT64 opera sobre a infraestrutura virtualizada do Data Center,
a **1 salto da fábrica leaf-spine**. A tradução é uma reescrita de cabeçalho **sem inspeção de
payload**, com custo da ordem de **dezenas de microssegundos**. Contra o orçamento de **< 2 s por
página** de web-browsing e **< 15 s** para transferência de arquivos (tabela ITU do enunciado), é
irrelevante. **É por isso que nenhum fluxo de Classe 1 ou 2 foi colocado nesse caminho.**

### 9.4 Comparação com as alternativas (e por que foram descartadas)

| Alternativa | Como funciona | Por que **não** foi escolhida aqui |
| :--- | :--- | :--- |
| **464XLAT** (RFC 6877) | Adiciona um **CLAT no cliente**, permitindo que aplicações IPv4-only (com literais IPv4 hard-coded, ex.: Skype legado) rodem sobre rede IPv6-only. | ✅ Tecnicamente superior ao NAT64 puro, **mas exige software CLAT em cada estação**. O parque do Acadêmico 2 é de **estações de pesquisa gerenciadas**, cujas aplicações (SSH, MPI para o cluster HPC, WebRTC, MQTT, HTTPS) são todas **agnósticas de família de endereço** e usam nomes, não literais. O CLAT resolveria um problema que este ambiente não tem, ao custo de um agente a manter em cada máquina. **Mantido como plano B documentado** caso apareça aplicação com literal IPv4. |
| **6rd / 6in4 (tunelamento)** | Encapsula IPv6 dentro de IPv4 para atravessar uma infraestrutura que só fala IPv4. | ❌ **Resolve o problema inverso ao nosso.** O 6rd serve para dar IPv6 a ilhas isoladas sobre um núcleo IPv4. Aqui o **núcleo e o Data Center são dual-stack**, e o que falta é falar com *hosts* IPv4 — tunelar não traduz. Além disso, o encapsulamento **reduz a MTU efetiva** (fragmentação, PMTUD quebrado) e **adiciona jitter**, o que é inaceitável nos enlaces que carregam Classe 1 e 2 dos laboratórios. |
| **SIIT / NAT64 sem estado** (RFC 7915) | Tradução **1:1 sem estado** entre IPv6 e IPv4. | ❌ Exige **um endereço IPv4 público por host IPv6** — não economiza IPv4 e obriga a mapear cada estação do Acadêmico 2 num IPv4 dedicado. ✅ **Porém**, é a escolha certa para o caminho inverso e para os **servidores** (SIIT-DC): tem **latência menor e sem tabela de estado** — logo **sem ponto único de falha de sessão**. **Adotado como complemento** para publicar servidores IPv6-only do Acadêmico 2 a clientes IPv4 dos demais prédios, quando necessário. |
| **Dual-stack em tudo** | Todo host recebe IPv4 e IPv6. | ❌ **Proibido por R-03** — a Premissa 2c determina explicitamente que os demais prédios operem com IPv4 e só o de Pesquisa e Extensão tenha IPv6. Aplicá-lo aos *hosts* violaria o enunciado. ✅ Aplicado **onde é permitido e útil**: núcleo, distribuição e Data Center. |

**Decisão final:** **dual-stack no núcleo/DC + NAT64 *stateful* (RFC 6146) com DNS64 (RFC 6147)
sobre o prefixo `64:ff9b::/96` (RFC 6052)**, com pool de tradução `142.107.36.0/24`, complementado
por SIIT para publicação de serviços. O critério decisivo é **transparência total para o
*endpoint***: nem a estação de pesquisa nem o servidor legado precisam de qualquer alteração.

### 9.5 Onde o tradutor roda: **VNF no Data Center**

| Aspecto | Decisão | Justificativa |
| :--- | :--- | :--- |
| **Forma** | **VNF (Virtual Network Function)** sobre a infraestrutura virtualizada do DC | R-06 manda virtualizar o Data Center. Um *appliance* NAT64 físico dedicado contrariaria a premissa e ocuparia espaço/energia num prédio de vão livre projetado para densidade virtual. |
| **Localização** | **Data Center**, a 1 salto da fábrica leaf-spine | É onde estão **todos os destinos IPv4-only relevantes** (VLANs 200–203). Pôr o tradutor em qualquer outro lugar criaria *hairpin*: o pacote sairia do DC para traduzir e voltaria ao DC para ser entregue. |
| **Âncora de projeto** | O **Lab 01** já previa um "**Gateway de acesso NAT64/DNS64**" na sua carga do Data Center | A solução de integração **não é uma peça nova inventada na Etapa 5** — ela já estava na especificação do Lab 01 desde a Atividade 4. Coerência entre etapas. |
| **Elasticidade** | Escalável horizontalmente pelo orquestrador | O NAT64 *stateful* é o componente com maior chance de virar gargalo em pico. Como VNF, ganha instâncias sob demanda em vez de exigir troca de hardware. |
| **Alta disponibilidade** | Instâncias ativas em **hipervisores distintos**, com sincronismo de tabela de estado e IP virtual anunciado por OSPFv3 | Elimina o ponto único de falha inerente ao NAT *stateful*. |

---

## 10. NFVs — Funções de Rede Virtualizadas

> Cobrado explicitamente na entrega de 14/07 ("Seleção de equipamentos de rede, VLANs **e NFVs**")
> e consequência direta de **R-06** (Data Center virtualizado).

### 10.1 Catálogo de VNFs

| # | VNF | Substitui | VLANs / tráfego que atende | Por que virtualizada |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **NGFW / vFirewall** | Firewall de perímetro físico | Todo o tráfego administrativo e acadêmico comum (10, 20–22, 30, 31, 40, 41, 200–203, 211, 220, 300–302) | Escala com a carga (pico letivo × recesso). **Explicitamente NÃO está no caminho dos labs de baixo atraso — R-04.** |
| 2 | **Gateway NAT64 + DNS64** | *Appliance* de tradução | Acadêmico 2 (IPv6-only) → recursos IPv4 | §9.5. Já previsto como carga do **Lab 01**. |
| 3 | **IDS / IPS virtualizado** | Sonda IDS física em linha | Espelhamento (SPAN/ERSPAN) de todas as VLANs, **inclusive as dos labs** | ⭐ Operado em **modo passivo *out-of-band*** para os labs críticos: analisa uma **cópia** do tráfego, **sem estar no caminho de dados**. É isto que reconcilia a exigência de segurança com a **R-04**. |
| 4 | **vRouter** | Roteadores de serviço internos | Roteamento entre segmentos virtuais do DC, terminação de VPN | Instanciação por demanda para novos serviços, sem novo hardware. |
| 5 | **vLoad Balancer** | Balanceador físico | Brokers MQTT/CoAP (Lab 04), clusters web da intranet, réplicas do NAT64 | O Lab 04 fala em "milhões de conexões" — elasticidade é requisito, não conveniência. |
| 6 | **Controladora Wi-Fi (WLC)** | Controladora física | 53 APs (45 internos + 8 externos), VLANs 300, 301, 302, 310 | *Roaming* entre prédios, mapeamento **WMM ↔ DSCP**, aplicação de política por SSID. |
| 7 | **Controlador SDN** (ONOS / OpenDaylight) | — | **VLAN 101** — orquestração de rotas ópticas e *network slicing* do **Lab 01** | Já previsto na Atividade 4. Habilita a coexistência de tráfego clássico e quântico na mesma fibra. |
| 8 | **DHCP / DNS / RADIUS** | Servidores dedicados | Todas as VLANs | RADIUS é o motor do **802.1X com VLAN dinâmica** — sem ele, VLANs de campus exigiriam configuração porta a porta em 536 portas. |
| 9 | **Coletor NetFlow/IPFIX + SIEM** | *Appliance* de telemetria | Todas | Correlação de eventos e base da detecção da Etapa 6. |
| 10 | **KMS do Lab 01 (QKD)** | — | Fornece chaves ao **MACsec** dos enlaces de campus e ao **IPsec** da WAN | ⭐ **Amarração de inovação:** a pesquisa quântica do Lab 01 vira **serviço de segurança do próprio campus**. |

### 10.2 Ganho justificado

| Eixo | Argumento |
| :--- | :--- |
| **Elasticidade** | Cargas do campus são **fortemente sazonais e em rajada**: pico de matrícula no ERP, transferências internacionais do Lab 02 concentradas em janelas, milhões de conexões MQTT do Lab 04 durante campanhas de medição. Um *appliance* físico é dimensionado para o pico e fica ocioso o resto do ano; uma VNF ganha vCPU/vRAM sob demanda e devolve depois. |
| **Consolidação de hardware** | **10 funções de rede** que seriam 10 *appliances* (10 chassis, 10 pares de fontes, 10 contratos de suporte, 10 ciclos de RMA) passam a rodar sobre o **mesmo cluster virtualizado** que já existe por exigência da R-06. Menos hardware = menos MTBF agregado a gerenciar. |
| **Sustentabilidade** ⭐ | A EEC tem foco declarado em **Tecnologias Digitais e Sustentabilidade**. Consolidar 10 *appliances* em VMs reduz consumo elétrico, carga térmica e, por consequência, a carga de climatização do Data Center — que num prédio de vão livre é a maior parcela do consumo. **Esta é a justificativa que amarra a arquitetura de rede ao propósito institucional do campus**, e não deve faltar na apresentação. |
| **Tempo de provisionamento** | Uma nova função de rede (ex.: um segundo NAT64 para um segundo prédio migrado a IPv6) é um *deploy*, não uma compra. De meses para minutos. |
| **Continuidade** | *Snapshots*, migração ao vivo entre hipervisores e recuperação por *template* — inviáveis com hardware dedicado. |

### 10.3 *Service chaining* — e como os labs críticos o **desviam**

O *service chaining* encadeia VNFs na ordem em que o tráfego deve atravessá-las. **Existem duas
cadeias no campus, e essa dualidade é a resposta arquitetural direta à Premissa 2d.**

**Cadeia A — tráfego geral (administrativo, acadêmico comum, Wi-Fi, visitantes):**

```
  Estação → Switch de acesso (marcação DSCP/CoS)
          → SVI da distribuição (roteamento inter-VLAN + ACL de prédio)
          → Core (VRRP + política DiffServ)
          → [ vFirewall / NGFW  →  IPS em linha  →  vLoad Balancer ]   ← cadeia de VNFs
          → Roteador de borda → Internet / WAN
```

**Cadeia B — laboratórios de baixo atraso (Labs 01, 02 e 03) — Science DMZ:**

```
  Estação do lab → Switch de acesso 48p 10GBASE-T (CAT 6A)
                 → SVI da distribuição do Acadêmico 2
                 → LAG 2 × 10G (OS2)
                 → Core → Roteador de borda com ACL SEM ESTADO em hardware
                 → Internet / RNP-ANSP → Internet2 / GÉANT
                      │
                      └──▶ (cópia espelhada) → IDS passivo out-of-band  ← FORA do caminho de dados
```

| Aspecto | Cadeia A | **Cadeia B (Science DMZ)** |
| :--- | :--- | :--- |
| Firewall *stateful* no caminho | ✅ Sim (NGFW) | ❌ **Não** (R-04) |
| Inspeção | Profunda, em linha | **ACL sem estado em ASIC** + IDS por espelhamento |
| VLANs | 10, 20–22, 30, 31, 40, 41, 200–203, 211, 220, 300–302, 310 | **100, 101, 110, 120, 121, 131** e o par **210 (DC-HPC)** |
| Atraso adicionado | Milissegundos (aceitável para web/e-mail) | **Microssegundos** |
| Como o desvio é implementado | — | **Classificação por VLAN de origem + PBR (Policy-Based Routing) no core**, encaminhando os prefixos dos labs por um caminho que não inclui a cadeia de VNFs |

> **É a VLAN que torna o desvio possível.** Sem a segmentação da §4, não haveria como identificar
> "tráfego de laboratório crítico" com granularidade suficiente para desviá-lo da cadeia de VNFs
> sem abrir um buraco genérico na segurança. **A §4c e a Premissa 2d são o mesmo problema visto de
> dois ângulos.**

---

## 11. Science DMZ — caminho de baixo atraso para os labs críticos (Premissa 2d / R-04)

### 11.1 O que o enunciado exige

> *"Há grande preocupação com segurança. Contudo, **os laboratórios de pesquisa com requisito de
> banda larga e baixo atraso NÃO poderão estar ligados a firewalls tradicionais** devido à perda de
> desempenho."* — Premissa 2d

Isso **não é permissão para abrir mão de segurança**. É a exigência de uma arquitetura em que a
segurança seja obtida **sem um dispositivo com estado no caminho de dados**.

### 11.2 Por que um firewall *stateful* é incompatível com esses fluxos

| Mecanismo do firewall | Efeito nos labs |
| :--- | :--- |
| **Tabela de conexões (estado)** | Cada pacote exige consulta e atualização de estado. Sob transferências maciças do Lab 02, a tabela satura e o firewall vira o gargalo — **exatamente o oposto do requisito de "altíssima vazão"**. |
| **Inspeção profunda de pacote (DPI)** | Adiciona **milissegundos** e, pior, **jitter variável com a carga**. O controle háptico do Lab 03 exige **jitter < 1 ms**; o PTP do Lab 01 exige **< 500 µs**. Um dispositivo cuja latência depende da carga instantânea é incompatível com esses números **por construção**. |
| **Buffers profundos e *bufferbloat*** | Firewalls tendem a *bufferizar* para absorver rajadas. Isso protege a vazão média e **destrói a latência de cauda** — que é justamente a métrica que importa para Classe 1. |
| **Fluxos longos e de alta vazão (*elephant flows*)** | O firewall é otimizado para muitas conexões curtas de escritório, não para poucos fluxos de 1 Gbps sustentados por horas. A transferência internacional de bases climáticas é o pior caso possível para ele. |

### 11.3 A solução: padrão **Science DMZ**

Um **caminho de rede dedicado, arquitetonicamente separado da rede corporativa**, do 2º andar do
Acadêmico 2 e do cluster HPC do Data Center **direto ao roteador de borda**, com a segurança
reimplantada por outros meios.

| Componente substituto | O que faz | Por que preserva o desempenho |
| :--- | :--- | :--- |
| **ACL sem estado em hardware** no roteador de borda | Filtra por 5-tupla (IP origem/destino, protocolo, portas) **em ASIC/TCAM**, à velocidade do fio | **Sem tabela de estado, sem inspeção de payload** → latência determinística de **nanossegundos**, independente da carga. Permite apenas os prefixos dos parceiros internacionais conhecidos (Internet2 / GÉANT) e as portas dos protocolos de transferência de dados. |
| **IDS passivo *out-of-band*** (VNF) | Recebe uma **cópia espelhada** (SPAN/ERSPAN) do tráfego e analisa em paralelo | **Não está no caminho de dados.** Se o IDS travar, saturar ou for reiniciado, **o tráfego do laboratório não é afetado** — o pior caso é perder visibilidade, nunca perder o fluxo. Detecta, alerta e aciona bloqueio na ACL de borda **a posteriori**. |
| **Segurança no host** (*host-based*) | *Hardening*, EDR, firewall local, cifra em repouso nas estações e nos nós do cluster HPC | Move o controle para onde ele não custa latência de rede: **o próprio endpoint**. O número de máquinas é pequeno e conhecido (as do 2º andar do Acadêmico 2 + o cluster), o que torna esse controle gerenciável — diferente de aplicá-lo a 1.579 usuários. |
| **Autenticação forte no endpoint** | 802.1X + certificados de máquina, MFA para acesso remoto aos DTNs, **federação eduroam / CAFe** para parceiros internacionais | A confiança é estabelecida **na admissão**, não pacote a pacote. |
| **Criptografia fim-a-fim** | **MACsec** nos enlaces de campus (chaves do **KMS do Lab 01/QKD**), **IPsec** na WAN, TLS nas aplicações | Confidencialidade e integridade **sem inspeção intermediária** — que é justamente o que o firewall faria e não pode. MACsec opera na camada 2 em hardware, com impacto de latência desprezível. |
| **Segmentação por VLAN + PBR** | VLANs 100, 101, 110, 120, 121, 131 e 210 identificam o tráfego elegível | Só o que é reconhecidamente de laboratório entra na Science DMZ. Um micro administrativo **não tem como** entrar nesse caminho. |
| **Endereçamento próprio** | Bloco **`142.107.195.0/24` — Science DMZ** | A separação é também de endereçamento, o que torna as ACLs simples, curtas e auditáveis. |

### 11.4 ⭐ O *trade-off* segurança × desempenho, explicitado

**Esta é a discussão que a Premissa 2d provoca e que a banca vai cobrar.** A resposta honesta é que
**existe uma perda real de segurança**, e o projeto a assume conscientemente, compensando-a:

| O que se perde | Por que é aceitável **neste** contexto | Como é compensado |
| :--- | :--- | :--- |
| **Inspeção com estado** (só passa o que pertence a uma sessão estabelecida) | Os fluxos da Science DMZ são **poucos, conhecidos e de longa duração**, entre parceiros institucionais previamente identificados — não é tráfego arbitrário de usuário final | ACL sem estado com **prefixos de origem/destino restritos** (allow-list de instituições parceiras), não `any-any` |
| **DPI / detecção de malware em linha** | O parque é **pequeno, gerenciado e homogêneo** (estações de laboratório, não notebooks pessoais de 1.350 alunos) | **EDR no host** + **IDS passivo** com as mesmas assinaturas, atuando em detecção e resposta em vez de prevenção em linha |
| **Bloqueio automático imediato** | O IDS *out-of-band* detecta em segundos e aciona a ACL; a janela de exposição é curta | Resposta automatizada (SOAR) escrevendo na ACL de borda + **quarentena por 802.1X** na porta de acesso |
| **Superfície de ataque exposta** | Restringida a um **conjunto pequeno e enumerável de máquinas** | Segmentação por VLAN + ACL entre laboratórios: **um lab comprometido não alcança os demais nem a rede corporativa** |

**O argumento de fecho:** a alternativa — colocar o firewall no caminho — **não é "mais seguro":
é inviável**. Um firewall que introduz jitter no comando de parada de um bisturi robótico
(Lab 03, **0% de perda, < 20 ms**) transforma um controle de segurança de rede numa **fonte de
risco de segurança física**. O projeto troca *inspeção em linha* por *defesa em profundidade no
endpoint com detecção paralela* — que é precisamente o padrão consagrado pelo modelo **Science DMZ**
(ESnet / Department of Energy) em redes de e-Ciência no mundo todo. **O tráfego administrativo,
acadêmico comum e de visitantes continua integralmente atrás do NGFW.** A rede tem duas posturas
de segurança porque tem dois perfis de risco e de requisito.

📎 O desvio da Science DMZ está representado no diagrama `diagramas/topologia-campus-lapa.svg`,
como caminho paralelo ao "Roteador de Borda + NGFW", ligando os Labs 02 e 03 diretamente à saída
RNP/ANSP → Internet2.

---

## 12. Rastreabilidade e decisões novas

### 12.1 Checklist de aceitação da Etapa 5

| Critério | Onde é atendido | ✔ |
| :--- | :--- | :-: |
| Sub-partes 3a, 3b, 3c-I, 3c-II, 3d, 3e, 4a, 4b têm seção própria | §2, §3, §4, §5, §6, §7, §8, §9 | ✅ |
| Nenhum switch fora de 16/24/48 portas (**R-01**) | §7.1, §7.3 — 20 switches de acesso e 11 superiores, todos em 16/24/48 | ✅ |
| Todo IPv4 em `142.107.0.0/16` e todo IPv6 em `20a1:db8::/32` (**R-02**) | §8.1, §8.2, §8.3 | ✅ |
| Solução de integração IPv4/IPv6 **desenhada**, não só citada (**R-03**) | §9.3 (fluxo em 10 passos + diagrama) | ✅ |
| Caminho explícito sem firewall tradicional para os labs (**R-04**) | §10.3 (Cadeia B) e §11 | ✅ |
| Data Center virtualizado com NFVs (**R-06**) | §2.4, §10 | ✅ |
| Wi-Fi **e** BT5 aparecem no projeto (**R-07**) | §3.4, §7.4 — BT5 integrado nos 45 APs internos | ✅ |
| Desenho topológico com tecnologias, velocidades e nº de portas (**R-08**) | `diagramas/topologia-campus-lapa.svg` + §3.1 + §7 | ✅ |
| Cada VLAN carrega uma das 4 Classes de Serviço | §4.2, §5.5 | ✅ |
| Total de portas conversa com os 468 pontos da Etapa 4 | §1.1, §7.1 — 536 instaladas / 427 ativas / 41 em reserva = 468 | ✅ |
| NFVs especificadas (entrega de 14/07) | §10 | ✅ |

### 12.2 Decisões novas a registrar em `06-decisoes-e-premissas.md`

Estas decisões foram tomadas **nesta etapa** e não constam do contrato congelado. Devem ser
registradas como `D-nn` antes da entrega.

| ID proposto | Decisão | Justificativa |
| :--- | :--- | :--- |
| **D-14** | **OSPF com área 0 no núcleo/Data Center e uma área não-backbone por prédio**, com o switch de distribuição atuando como ABR. | Sumarização na fronteira do prédio: uma instabilidade de enlace num andar não dispara recálculo de SPF nos demais prédios, protegendo o tempo de convergência visto pelos fluxos de Classe 1. |
| **D-15** | **VLAN 999 (BLACKHOLE) como VLAN nativa de todos os troncos 802.1Q** e destino de toda porta de acesso não utilizada. | Mitiga *VLAN hopping* por *double tagging* (deslocando a nativa da VLAN 1) e garante que uma porta livre plugada indevidamente não alcance nenhum recurso. |
| **D-16** | **Raiz do Spanning Tree (RSTP/MSTP) fixada no switch de distribuição de cada prédio**, com BPDU Guard e PortFast nas portas de acesso. | Impede que um switch de acesso (ou não autorizado) assuma a raiz e inverta a topologia lógica; PortFast evita os 30 s de convergência que quebrariam DHCP e 802.1X. |
| **D-17** | **VTP desabilitado; VLANs configuradas manualmente com *pruning* explícito por tronco.** | Elimina a classe de incidente em que um switch com número de revisão alto apaga o banco de VLANs do domínio; limita o escopo de inundação de broadcast em cada uplink. |
| **D-18** | **VRRP com balanceamento por paridade de VLAN** entre Core #1 e Core #2, com *tracking* de uplink. | Mantém os dois cores ativos (nenhum ocioso) e evita o *blackhole* de "gateway ativo mas isolado". |
| **D-19** | **SIIT (RFC 7915) adotado como complemento ao NAT64** para publicar serviços IPv6-only do Acadêmico 2 a clientes IPv4 dos demais prédios; **464XLAT mantido como plano B documentado**. | SIIT é sem estado (sem ponto único de falha de sessão, menor latência) e adequado ao sentido servidor→cliente; 464XLAT só se justificaria se surgisse aplicação com literal IPv4 no payload. |
| **D-20** | **As 18 impressoras residem na VLAN 410 (IMPRESSORAS)**, `142.107.61.0/24`, de campus, Classe 4 / AF11, com **reserva DHCP estática** por MAC e admissão por **MAB**. | ✅ *Resolvido no contrato em 13/08*: a tabela mestra passou a incluir a VLAN 410 (total de **31 VLANs**). Isolar dispositivos incapazes de 802.1X numa VLAN própria é ganho de segurança sem custo de QoS — o perfil de tráfego continua sendo o da Classe 4. |
| **D-21** | A rota de campus do **Acadêmico 2 usa 4 fibras ativas** (2 pares) da OS2 12F, ficando com **8 fibras escuras**; as outras três rotas seguem com 2 ativas e 10 escuras. | ✅ *Resolvido no contrato em 13/08*: um LAG de 2 × 10G exige um par por membro, e o contrato passou a declarar explicitamente as 4 fibras ativas nessa rota. Sem lançamento adicional de cabo e ainda muito acima da margem de 20% (D-06). |

---

## 13. Ressalvas para revisão

> Itens em que o contrato `08-parametros-congelados.md` foi seguido **literalmente**, mas que a
> equipe deve revisar antes da apresentação — todos são pontos em que uma banca atenta pode
> perguntar. **Nenhum valor foi alterado neste documento**: os itens marcados com ✅ foram
> **resolvidos na atualização do contrato de 13/08** e este documento já reflete os novos valores.

| # | Ressalva | Valor congelado usado | Observação |
| :-: | :--- | :--- | :--- |
| **1** | **Classe 3 exige "< 1 ms local", que é mais estrito que os "< 5 ms" da Classe 1**, mas está numa fila de prioridade inferior (CBWFQ 38% vs. LLQ). | Mantidos Classe 1 = LLQ e Classe 3 = CBWFQ 38% | A defesa é coerente: o requisito de < 1 ms do Lab 02 é **intra-Data-Center / Acadêmico 2 ↔ DC**, atendido pelo caminho curto (§3.3, ~25–30 µs) e pela banda dedicada do LAG, **não** por prioridade de fila — enquanto a Classe 1 precisa de prioridade estrita porque seus pacotes competem em enlaces congestionados até a borda. 📌 **O contrato já traz a resposta pronta** na seção *"As duas perguntas mais prováveis da banca sobre esta tabela"* (`08-parametros-congelados.md` §4, pergunta 1) — usar aquela formulação. |
| **2** | **`04-labs-e-qos.md` §5 coloca "Sincronização/Controle SDN (Lab 01)" na Classe 2 e "Chaves Quânticas" na Classe 3**; o contrato congelado promoveu **LAB01-CTRL (101) à Classe 1/EF** e colocou **LAB01-QUANT (100) na Classe 2/AF41**. | Seguido o contrato (101 = Classe 1/EF; 100 = Classe 2/AF41) | A justificativa do contrato diz que "EF é exclusivo da Classe 1 — tráfego de suporte à vida e segurança física", mas o PTP/SDN do Lab 01 **não é de suporte à vida** — é de sincronização em nanossegundos. A promoção é defensável pelo requisito (**jitter < 500 µs**, mais estrito que qualquer outro do projeto), mas o **texto da justificativa deveria ser ajustado** para "suporte à vida, segurança física **ou sincronização sub-milissegundo**". |
| **3** | ✅ **RESOLVIDO no contrato em 13/08.** A soma das bandas por fila era de 102%. | Classe 3 passou de 40% para **38%** | A tabela agora fecha em **exatamente 100%** (5 + 30 + 38 + 25 + 2). Não há mais nada a "reconciliar" no slide. |
| **4** | ✅ **RESOLVIDO no contrato em 13/08.** A VLAN 301 (WIFI-ALUNOS) era um `/22` (1.022 úteis) para 1.350 alunos. | Passou a `142.107.44.0/21` (**2.046 úteis**) | Dimensionamento explícito do contrato: 1.350 alunos × ~1,5 dispositivos ≈ 2.025 endereços. Um `/22` não caberia. |
| **5** | ✅ **RESOLVIDO no contrato em 13/08.** Havia conflito entre "2 fibras ativas" por rota e "2 × 10G em LAG" no Acadêmico 2. | Rota do Acadêmico 2: **4 fibras ativas / 8 escuras** | Um LAG de dois membros exige um par por membro. As outras três rotas seguem com 2 ativas e 10 escuras. Ver **D-21**. |
| **6** | ✅ **RESOLVIDO no contrato em 13/08.** Não existia VLAN para as **18 impressoras**. | Criada a **VLAN 410 (IMPRESSORAS)**, `142.107.61.0/24` | Total passou de 30 para **31 VLANs**. Ver **D-20**. |
| **7** | ✅ **RESOLVIDO no contrato em 13/08.** Os gateways LoRaWAN / NB-IoT não tinham quantidade definida. | **5 gateways**, 1 no teto de cada prédio | Ocupam **5 dos 41 pontos de reserva**, restando **36 livres**. Não alteram os 427 pontos ativos nem os 468 cabeados. |
| **8** | **A tabela mestra atribui prefixo IPv6 `/64` a TODAS as 31 VLANs**, embora **R-03** determine que só o Acadêmico 2 tenha IPv6 num primeiro momento. | Mantidos todos os prefixos | Não é contradição se lida como **reserva de plano de endereçamento** (é assim que este documento a apresenta, §8.2). Vale deixar essa distinção **explícita no slide**: prefixos *atribuídos no plano* vs. prefixos *ativos em produção* (só `20a1:db8:0:0200::/56` e o `/56` do Data Center). |
| **9** | **O contrato não define números de área OSPF, política de STP, VTP nem esquema de VRRP.** | Propostos em **D-14, D-16, D-17, D-18** | São decisões novas desta etapa. **Precisam ser registradas em `06-decisoes-e-premissas.md`** para manter a regra do projeto ("toda decisão nova vira D-nn"). |
| **10** | ✅ **RESOLVIDO no contrato em 13/08.** A VLAN 300 (WIFI-CORP) ficava em ~90% de ocupação. | Passou de `/23` para `142.107.40.0/22` (**1.022 úteis**) | Os 458 dispositivos previstos (229 pessoas × 2) ocupam **45%**, com folga confortável de crescimento. |
| **11** | ✅ **RESOLVIDO no contrato em 13/08.** O inventário previa **um único roteador de borda**, que reintroduzia o ponto único de falha que a malha em triângulo e o multi-homing do Lab 03 existem para eliminar. | **3 roteadores**: `CE-LAPA-01`, `CE-LAPA-02` e `RTR-INTL-01` | Os dois CEs são redundantes (malha MAN e trânsito comercial); o RTR-INTL-01 é dedicado ao caminho internacional. Roteadores **não** estão sujeitos a **R-01** (que vale só para switches de 16/24/48 portas), e o total de **31 switches não muda**. |

---

### Referências normativas e de padrão citadas

| Referência | Onde é usada |
| :--- | :--- |
| **ABNT NBR 14565 / TIA-568 / ISO 11801** | Limite de 100 m do canal de par trançado; folga de 20–30% por armário |
| **IEEE 802.1Q / 802.1p / 802.1X / 802.3at** | VLAN tagging, CoS, autenticação, PoE+ |
| **IEEE 802.11ax** | Wi-Fi 6 (OFDMA, MU-MIMO, TWT, BSS Coloring) |
| **IEEE 802.1AE (MACsec)** | Criptografia dos enlaces de campus, com chaves do KMS/QKD do Lab 01 |
| **RFC 2328 / 5340** | OSPF / OSPFv3 |
| **RFC 5798** | VRRP |
| **RFC 2474 / 2597 / 3246 / 4594** | DiffServ, AF PHB, EF PHB, diretrizes de configuração de classes |
| **RFC 4862 / 8106 / 8981** | SLAAC, RDNSS, *privacy extensions* |
| **RFC 6052 / 6146 / 6147 / 6877 / 7915** | NAT64 (prefixo, *stateful*, DNS64, 464XLAT, SIIT) |
| **RFC 6724** | Seleção de endereço de origem (motivo de não usar ULA) |
| **Modelo Science DMZ (ESnet / US DoE)** | Arquitetura do caminho de baixo atraso da §11 |
| **ITU-T G.1010 / Y.1541** | Tabela de requisitos de QoS por tipo de aplicação (reproduzida no enunciado) |
