# 04 — Laboratórios de Pesquisa e Requisitos de QoS (consolidado)

> **Fonte:** `Atividade 4 - Redes de Computadores.md` (Partes 1 e 2) + `Redes.pptx`.
> Corresponde às **entregas de 09/06/2026 e 16/06/2026** — ✅ concluídas.
> Este arquivo é o insumo direto para: **VLANs e priorização (Etapa 5)**, **parametrização DiffServ (Etapa 6)** e **slides 2 e 3 da apresentação final (Etapa 7)**.

---

## 0. Responsabilidade por laboratório

| Membro | NUSP | Laboratório |
| :--- | :--- | :--- |
| Leonardo Dias do Carmo | 14588256 | **Lab 01** — Redes Quânticas |
| **João Pedro Londe Franco Belga** | 14747260 | **Lab 02** — Monitoramento e Modelagem Climática |
| Leonardo Santos de Camargo | 14615266 | **Lab 03** — Telemedicina e Cirurgia Robótica |
| Pedro Sarmento Lins | 14603627 | **Lab 04** — IoT em Larga Escala / Cidades Inteligentes |

✅ **São 4 laboratórios, não 5.** O enunciado dimensionou o 2º andar do Acadêmico 2 para grupos de **5 alunos** (regra: 1 laboratório por aluno); este grupo tem **4 membros**. A 5ª sala não existe no escopo do projeto — ver D-12/D-13 em `06-decisoes-e-premissas.md`.

✅ **Colaboração internacional** (exigida em ≥ 2 labs): **Lab 02** (troca de bases históricas com institutos parceiros no exterior) e **Lab 03** (cirurgia robótica Brasil ↔ EUA via ANSP/RNP ↔ Internet2). Requisito atendido.

---

## 1. Lab 01 — Pesquisa em Redes Quânticas

### Frentes de pesquisa
- **QKD (Distribuição Quântica de Chaves):** resiliência do protocolo criptográfico conforme distância e atenuação do canal aumentam.
- **Protocolos de roteamento para repetidores quânticos:** eficácia de algoritmos de roteamento quântico e impacto do *entanglement swapping*.
- **Redes híbridas com SDN:** controladores SDN para gerenciar multiplexação óptica (WDM) e aplicar *network slicing*, permitindo coexistência de tráfego clássico (bits) e quântico (qubits) na mesma fibra.

### Infraestrutura
- **Componentes quânticos:** geradores de fótons (lasers atenuados), detectores SPAD, módulos FPGA para processamento de sinal em baixo nível.
- **Meio de transmissão:** bobinas de fibra escura (20–100 km), atenuadores ópticos variáveis.
- **Equipamentos de rede:** switches ópticos e elétricos, multiplexadores WDM, roteadores com **PTP (Precision Time Protocol)** para sincronização em nanossegundos.
- **Monitoramento:** analisador de espectro óptico de bancada.

### Aplicações e serviços
- **KMS (Key Management System)** — cofre de chaves, ciclo de vida, API para equipamentos de rede.
- **Controlador SDN** (ONOS/OpenDaylight) — orquestração de rotas ópticas e network slicing.
- **Simuladores NetSquid** — emulação de repetidores quânticos.
- **Stack de telemetria** Grafana/Prometheus — QBER, vazão criptografada, integridade.
- **Gateway de acesso NAT64/DNS64** — ponte entre rede de pesquisa (IPv6 nativo) e campus (IPv4). ⭐ *Insumo direto da Etapa 5, item 4b do enunciado.*

### QoS
| Classe | Aplicações | Requisitos | Marcação |
| :--- | :--- | :--- | :--- |
| **Crítica (controle e sinalização)** | PTP, mensagens de controle SDN | Latência < 5 ms, jitter < 500 µs, perda zero | **DSCP EF** |
| **Pesquisa (dados quânticos/QKD)** | Chaves entre nós, telemetria bruta | Banda garantida 1 Gbps, prioridade estrita | **DSCP AF41** |
| **Acadêmica (simulações e acesso)** | Usuários, containers de simulação, videocolaboração | Latência < 100 ms, best-effort com *policing* | **DSCP Default (0)** |

- **Métrica de fidelidade primária: QBER máximo de 11%.**

---

## 2. Lab 02 — Monitoramento e Modelagem Climática

### Frentes de pesquisa
Recepção, processamento e modelagem preditiva de dados climáticos: telemetria contínua de sensores oceânicos → pré-processamento nas estações locais → acionamento de modelos de simulação numérica. Inclui **colaboração internacional** com troca periódica de grandes volumes de bases históricas.

### Aplicações e serviços
- **Ingestão e Tratamento** — recebe, filtra e normaliza o fluxo bruto dos sensores remotos (roda nas máquinas do lab).
- **Computação de Modelos** — transfere matrizes preparadas das estações do lab para o **cluster HPC** no Data Center.
- **Dashboards de Séries Históricas (Intranet)** — visualização web interna.
- **Transferência Internacional** — exportação maciça de bases e resultados para universidades parceiras.

### Infraestrutura
- **No laboratório** (Acadêmico 2, 2º andar): estações de trabalho com **IPv6 nativo**.
- **No Data Center:** cluster com CPUs e GPUs sobre a infraestrutura virtualizada do campus.
- **Backbone Lab ↔ Data Center:** tráfego crítico entre Acadêmico 2 e Data Center (110 m).

### QoS
| Fluxo | Vazão | Atraso | Jitter | Perda |
| :--- | :--- | :--- | :--- | :--- |
| **Lab ↔ Data Center (HPC)** | Altíssima | **< 1 ms** (microssegundos) | ~nulo | **Zero** |
| **Dashboards (Intranet Web)** | 45 Kbps/estação | Preferido < 2 s/pág., aceitável < 4 s/pág. | N.A. | Zero |
| **Colaboração Internacional** | 10 Kbps a 100 Mbps | Preferido < 15 s, aceitável < 60 s | N.A. | **Zero** (integridade das bases) |

⭐ **É este fluxo (Lab ↔ Cluster) que justifica o CAT 6A blindado / 10 GbE e o *bypass* de firewall tradicional (premissa 2d).**

---

## 3. Lab 03 — Telemedicina Avançada e Cirurgia Robótica de Longa Distância

### Frentes de pesquisa
- **Vídeo cirúrgico UHD (4K/8K) com baixíssima latência** — codecs compressivos e protocolos de transporte, feed estereoscópico/3D Brasil → EUA.
- **Teleoperação háptica intercontinental** — comandos de movimento (EUA) → braços robóticos (Brasil) + retorno de feedback de força; mitigação do atraso de propagação.
- **Redundância crítica e failover de sessão** — *multi-homing* com múltiplos provedores de trânsito internacional e cabos submarinos distintos, comutação em nanossegundos.

### Aplicações e serviços
- **Streaming médico (WebRTC / SRT modificado)** — 4K a 60 fps sobre UDP com **ARQ e FEC** customizados.
- **Middleware de teleoperação de missão crítica** — criptografia leve de fluxo + carimbo de tempo de alta precisão.
- **Console de simulação e gêmeo digital cirúrgico** — prediz a posição do robô milissegundos à frente.

### Infraestrutura
- **Hospital/laboratório:** conexão direta ao core de rede acadêmica de alta performance (**ANSP/RNP ↔ Internet2**); roteadores de borda com *hardware-based packet forwarding* e **LLQ (Low Latency Queuing)**; servidores com placas de captura de grau cirúrgico e codificação em **FPGA**.
- **Edge cloud:** PoPs internacionais nas capitais e nos pontos de ancoragem dos cabos submarinos.

### QoS — *Life-Critical Traffic*
| Fluxo | Vazão | Atraso | Jitter | Perda |
| :--- | :--- | :--- | :--- | :--- |
| **Vídeo cirúrgico 4K UHD** | 25–50 Mbps por câmera | **< 100 ms** intercontinental (total percebido < 150 ms; luz na fibra BR–EUA já consome 60–70 ms) | **< 2 ms** | **< 0,1%** (FEC reconstrói) |
| **Controle robótico e feedback háptico** | 500 Kbps–1 Mbps, alta frequência de pacotes pequenos | **< 20 ms** no campus / **< 80 ms** internacional | **< 1 ms** | **0% absoluto** |

⭐ **Justifica a MAN/WAN multi-homed com failover e o DiffServ EF estrito da Etapa 6.**

---

## 4. Lab 04 — IoT em Larga Escala e Infraestruturas Urbanas Inteligentes

### Frentes de pesquisa
- **Cidades inteligentes e redes sensoras densas** — agregação de dados e roteamento eficiente para milhares de sensores urbanos (bueiros, qualidade do ar, iluminação, integridade estrutural de pontes).
- **ITS e comunicação V2X** — veículos autônomos ↔ sinalização urbana (semáforos adaptativos, alertas de acidente).
- **Redes Não-Terrestres (NTN) com satélites LEO** — cobertura para sensores em áreas remotas.

### Aplicações e serviços
- **Brokers de mensageria massiva** (MQTT / CoAP clusterizado, publish-subscribe, milhões de conexões).
- **Bancos de séries temporais** (TimescaleDB / InfluxDB).
- **CEP — Complex Event Processing** (Apache Flink) para alertas automáticos.

### Infraestrutura
- **No campus:** estações base **LoRaWAN** e **NB-IoT** nos tetos dos prédios; gateways industriais com **Fog Computing**; antenas de rastreamento satelital.
- **No Data Center / edge cloud:** cluster **Kubernetes** escalando réplicas dos servidores de mensageria.

### QoS — *Massive IoT (MTC)*
| Fluxo | Vazão | Atraso | Jitter | Perda |
| :--- | :--- | :--- | :--- | :--- |
| **Telemetria de sensores densos (MQTT/CoAP)** | Individual ultra-baixa (poucos bytes a 5 Kbps); banda agregada estável no gateway | < 1 s (rotineiros) / **< 50 ms** (críticos: falha elétrica, colapso estrutural) | < 500 ms (não crítico) | **< 5%** (dados históricos) |
| **Segurança de trânsito / V2X** | 10–100 Kbps por veículo, em rajadas | **< 10 ms (crítico)** | **< 5 ms** | **0% absoluto** |

⭐ **Justifica BT5/LoRaWAN/NB-IoT como redes sem fio adicionais (premissa 3) e uma VLAN IoT segregada.**

---

## 5. ⭐ Classes de Serviço unificadas da EEC (entrega de 16/06 — a espinha dorsal do QoS)

Todo o tráfego da EEC foi unificado em **4 classes**, da maior para a menor prioridade:

### Classe 1 — Crítica (prioridade absoluta)
- **Aplicações:** Sinais de Controle Robótico (**Lab 03**) e Alertas de Segurança V2X (**Lab 04**).
- **Objetivo:** latência ultra-baixa (< 5 ms local) e perda zero para fluxos de segurança física e suporte à vida.

### Classe 2 — Tempo Real (prioridade alta)
- **Aplicações:** Vídeo Cirúrgico 4K (**Lab 03**) e Sincronização/Controle SDN (**Lab 01**).
- **Objetivo:** banda contínua e constante para mídia e sinalização que não toleram jitter.

### Classe 3 — Dados em Lote (prioridade média)
- **Aplicações:** Comunicação Lab ↔ Cluster HPC (**Lab 02**), Transferências Internacionais (**Lab 02**) e Chaves Quânticas (**Lab 01**).
- **Objetivo:** alta vazão, aceitando pequenos atrasos de início em favor das classes de tempo real.

### Classe 4 — Serviços Gerais / Melhor Esforço (prioridade baixa)
- **Aplicações:** Ingestão de sensores IoT comuns (**Lab 04**), Dashboards de intranet (**Lab 02**), navegação web geral.
- **Objetivo:** consumir a banda residual, sem garantias rígidas.

### Tabela de referência

| Classe de Serviço | Aplicações Associadas | Vazão | Atraso Máximo | Perda Tolerável |
| :--- | :--- | :--- | :--- | :--- |
| **1. Crítica** | Controle Robótico e Alertas V2X | Baixa (até 2 Mbps) | < 5 ms (local) / < 80 ms (intercontinental) | **0% — zero tolerância** |
| **2. Tempo Real** | Vídeo 4K e Sincronização Quântica | Alta (25–50 Mbps) | < 20 ms (local) / < 100 ms (intercontinental) | < 0,1% |
| **3. Dados em Lote** | Modelagem climática e Chaves QKD | Altíssima (até 1 Gbps) | < 1 ms (local) / < 15 s (internacional) | 0% (integridade) |
| **4. Serviços Gerais** | Sensores urbanos e Web/Intranet | Baixa (Kbps/dispositivo) | < 1 s (sensores) / < 2 s (web) | < 5% (sensores) / < 1% (web) |

---

## 6. Mapeamento pendente para as próximas etapas

> ⚠️ **Ainda NÃO definido — trabalho das Etapas 5 e 6:**

| A definir | Etapa | Observação |
| :--- | :--- | :--- |
| Marcação DSCP/PHB **de cada uma das 4 classes** | 5 e 6 | Lab 01 já usa EF / AF41 / DF. Falta consolidar a tabela única EF, AF4x, AF3x, AF2x, BE para as 4 classes da EEC. |
| Mapeamento **classe → CoS 802.1p → fila de switch** | 5 | Item 3c-II do enunciado ("classificação de priorização para cada VLAN"). |
| Mapeamento **classe → VLAN** | 5 | Cada VLAN precisa carregar uma classe de prioridade. |
| **Parametrização DiffServ na WAN/MAN** | 6 | Item 4c do enunciado — explicitamente cobrado. |
| Política de *shaping/policing* e banda garantida por classe | 6 | Ex.: LLQ para Classe 1, CBWFQ para 2–4. |
