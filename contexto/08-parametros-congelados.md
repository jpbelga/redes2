# 08 — Parâmetros Congelados (CONTRATO ÚNICO)

> ⛔ **Este arquivo é o contrato de consistência do projeto.**
> Qualquer documento, diagrama ou slide das Etapas 5, 6 e 7 **deve** usar exatamente estes valores.
> Se algum trabalho precisar de um valor diferente, **não invente**: altere aqui primeiro e registre a
> mudança como `D-nn` em `06-decisoes-e-premissas.md`.
>
> Congelado em 13/08/2026, a partir de `01-enunciado-oficial.md`, `02-dados-do-campus.md`,
> `04-labs-e-qos.md` e `05-cabeamento-consolidado.md`.

---

## 1. Contagem de pontos e portas

| Métrica | Valor |
| :--- | ---: |
| Pontos de rede **cabeados** (Etapa 4, base + 20%) | **468** |
| Portas **ativas** no dia 1 (patcheadas em switch) | **427** |
| Portas de switch de **acesso instaladas** | **536** |
| Ocupação das portas de acesso | 80% |
| Pontos cabeados em **reserva** (terminados em patch panel, sem switch) | 41 |
| Switches no total | **31** |
| Access Points 802.11ax (45 internos + 8 externos) | **53** |

> **Ponto cabeado ≠ porta ativa.** Os 468 são cabos puxados e terminados em patch panel; 427 ficam
> patcheados em switch no dia 1 e 41 permanecem como reserva imediata no painel. É isso que faz os 468
> da Etapa 4 fecharem com a restrição de switches de 16/24/48 portas (**R-01**).

### Pontos ativos por prédio

| Prédio | Micros | Servidores | APs | Impressoras | **Ativos** | Portas instaladas |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Administrativo | 100 | – | 5 | 5 | **110** | 120 |
| Acadêmico 1 | 105 | – | 24 | 7 | **136** | 192 |
| Acadêmico 2 | 100 | 5 | 9 | 3 | **117** | 136 |
| Biblioteca | 34 | – | 6 | 2 | **42** | 64 |
| Data Center (CPD) | 20 | – | 1 | 1 | **22** | 24 |
| **TOTAL** | **359** | **5** | **45** | **18** | **427** | **536** |

---

## 2. Inventário de equipamentos ativos (R-01: só 16, 24 ou 48 portas)

### Camada de acesso — 20 switches

| Local | Qtd | Modelo/porte | Tecnologia |
| :--- | ---: | :--- | :--- |
| Administrativo, andares 1–5 | 5 | Switch acesso **24p** PoE+ | 1000BASE-T |
| Acadêmico 1, térreo (pós-graduação) | 1 | Switch acesso **16p** PoE+ | 1000BASE-T |
| Acadêmico 1, andares 1,2,3,5,6 | 5 | Switch acesso **16p** PoE+ | 1000BASE-T |
| Acadêmico 1, andar 4 (labs de ensino) | 2 | Switch acesso **48p** PoE+ | 1000BASE-T |
| Acadêmico 2, térreo | 1 | Switch acesso **16p** PoE+ | 1000BASE-T |
| Acadêmico 2, 1º andar (docentes) | 1 | Switch acesso **24p** PoE+ | 1000BASE-T |
| **Acadêmico 2, 2º andar (labs de pesquisa)** | **2** | Switch acesso **48p** | **10GBASE-T · F/UTP CAT 6A** |
| Biblioteca, térreo | 1 | Switch acesso **48p** PoE+ | 1000BASE-T |
| Biblioteca, 1º andar | 1 | Switch acesso **16p** PoE+ | 1000BASE-T |
| Data Center, CPD | 1 | Switch acesso **24p** | 1000BASE-T |

### Camadas superiores — 11 switches

| Função | Qtd | Porte | Observação |
| :--- | ---: | :--- | :--- |
| Distribuição (térreo de cada prédio) | 4 | **24p SFP+** L3 | roteamento inter-VLAN por SVI, 802.1Q, OSPF |
| Core (Data Center) | 2 | **24p SFP+** L3 | redundantes, VRRP + OSPF, política DiffServ |
| Spine (Data Center) | 2 | **16p** 40/100GbE | malha leaf-spine |
| Leaf (Data Center) | 2 | **48p** 10GBASE-T/SFP+ | cluster e servidores virtualizados |
| Fibra dos jardins | 1 | **16p SFP** | rack dedicado, alimenta os 8 APs externos |

### Demais equipamentos

- **53 APs 802.11ax** (Wi-Fi 6): 45 internos PoE+ com **rádio BT5 integrado**, 8 externos em postes de 4 m.
- **5 gateways LoRaWAN/NB-IoT** — 1 no teto de cada prédio (Lab 04), backhaul Ethernet 1 GbE.
  Ocupam **5 dos 41 pontos de reserva**, restando 36 livres. Não alteram os 427 pontos ativos de usuário.
- **3 roteadores de borda** com encaminhamento em hardware e LLQ (requisito do Lab 03):
  **CE-LAPA-01 e CE-LAPA-02** redundantes para a malha MAN e o trânsito comercial, e **RTR-INTL-01**
  dedicado ao caminho internacional.
  > ⚠️ Corrigido em 13/08: a versão anterior previa **um** roteador de borda, o que reintroduzia
  > justamente o ponto único de falha que a malha em triângulo e o multi-homing do Lab 03 existem para
  > eliminar. Roteadores não estão sujeitos a R-01, que restringe apenas switches a 16/24/48 portas.

---

## 3. Tecnologias e velocidades por segmento

| Segmento | Tecnologia | Meio |
| :--- | :--- | :--- |
| Acesso ao usuário comum | **1000BASE-T** | UTP CAT 6 |
| Acesso aos labs de pesquisa e ao cluster do DC | **10GBASE-T** | F/UTP CAT 6A blindado |
| Backbone vertical (13 lances, andar → térreo) | **10GBASE-SR** | OM4 12F, 2 fibras ativas |
| Backbone de campus (4 rotas, prédio → DC) | **10GBASE-LR** | OS2 12F, 2 fibras ativas |
| Acadêmico 2 → Data Center | **2 × 10G em LAG** | OS2, **4 fibras ativas** (tráfego HPC do Lab 02) |
| Núcleo do Data Center (leaf-spine) | **40/100GbE** | DAC / fibra |
| Wireless | **802.11ax (Wi-Fi 6)** + **BT5** | — |
| IoT de longo alcance | **LoRaWAN** e **NB-IoT** | — |

**Distâncias de campus:** Administrativo 30 m · Acadêmico 1 40 m · Acadêmico 2 110 m · Biblioteca 160 m.

> **Fibras ativas por rota de campus:** 2 nas rotas do Administrativo, Acadêmico 1 e Biblioteca;
> **4 na rota do Acadêmico 2**, porque um LAG de 2 × 10G exige um par por membro. O cabo é de 12 fibras
> (D-06), então a rota do Acadêmico 2 fica com **8 fibras escuras** em vez de 10 — ainda muito acima da
> margem de 20% do projeto, e sem qualquer lançamento adicional de cabo.

---

## 4. ⛔ Tabela mestra de VLANs (31 VLANs)

`Classe` refere-se às 4 Classes de Serviço da EEC (`04-labs-e-qos.md` §5).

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
| 500 | GERENCIA | Switches, APs, DIOs, controladoras | Todo o campus (out-of-band) | 1 | **CS6** | `142.107.60.0/24` | `20a1:db8:0:0505::/64` |
| 999 | BLACKHOLE | VLAN nativa / portas não usadas | Todo o campus | — | — | — | — |

> **31 VLANs.** A coluna IPv6 é o **plano completo**; em produção no dia 1 há IPv6 apenas no
> **Acadêmico 2** (nativo) e no **Data Center** (dual-stack), conforme R-03. Os demais prefixos ficam
> reservados para a migração — planejar o espaço inteiro desde já é o que evita renumeração depois.
>
> **Dimensionamento do Wi-Fi de alunos:** 1.350 alunos × ~1,5 dispositivos ≈ 2.025 endereços →
> `/21` (2.046 úteis). Um `/22` não caberia.

### ⭐ As duas perguntas mais prováveis da banca sobre esta tabela

**1. "Por que a Classe 3 exige < 1 ms local, mais estrito que os < 5 ms da Classe 1, e mesmo assim
está numa fila de prioridade inferior?"**

Porque os dois números medem coisas diferentes. O `< 1 ms` do Lab 02 é o atraso de um enlace **local,
curto e dedicado** entre a estação e o cluster HPC — ele é atendido pela **física do caminho**
(10GBASE-T em CAT 6A blindado, poucos saltos, 110 m de fibra que custam 0,55 µs de propagação), não
por prioridade de fila. Já o `< 5 ms` da Classe 1 é fim-a-fim através do campus inteiro, atravessando
acesso, distribuição, núcleo e borda, onde o enfileiramento é que domina o atraso. Prioridade de fila
resolve disputa por banda; ela não encurta um caminho. Por isso o HPC ganha **caminho**, e o controle
robótico ganha **fila**.

**2. "A entrega de 16/06 colocou a sinalização SDN/PTP do Lab 01 na Classe 2. Por que aqui ela está
na Classe 1?"**

É um refinamento, não uma contradição. A especificação original do próprio Lab 01 já classificava PTP
e controle SDN como **"classe crítica"** com **latência < 5 ms, jitter < 500 µs e perda zero, marcados
como DSCP EF** (ver `04-labs-e-qos.md` §1). Esse perfil é exatamente o da Classe 1 da EEC. A tabela
unificada de 16/06 agrupou a sinalização junto do vídeo 4K por conveniência de apresentação; ao
detalhar as VLANs, separamos o **plano de controle** (VLAN 101, Classe 1, EF) do **plano de dados**
(VLAN 100, Classe 2, AF41) do mesmo laboratório. **Mencionar esse refinamento no slide 3** evita que a
diferença pareça descuido.

### Justificativas de marcação que serão perguntadas

- **EF é exclusivo da Classe 1** (VLANs 101, 121, 131) — tráfego de suporte à vida e segurança física,
  com exigência de < 5 ms e perda zero.
- **VoIP ficou em AF41, não em EF.** A voz é sensível a jitter, mas seu limite ITU é de 150 ms — duas
  ordens de grandeza acima dos 5 ms da Classe 1. Colocá-la em EF disputaria a fila de prioridade com o
  comando de parada de um bisturi robótico.
- **Gerência em CS6**, padrão para tráfego de controle de rede, fora da hierarquia de classes de usuário.
- **BE (DSCP 0)** apenas para tráfego de alunos e visitantes, que é explicitamente melhor esforço.

---

## 5. ⛔ Plano de endereçamento IPv4 — `142.107.0.0/16`

O `/16` atende **toda a universidade**, não só a Lapa.

| Bloco | Destino |
| :--- | :--- |
| `142.107.0.0/18` | **Campus Lapa (EEC)** |
| `142.107.64.0/18` | Campus Perdizes (Adm. e Economia) |
| `142.107.128.0/18` | Campus Vila Mariana (Artes e Design) |
| `142.107.192.0/18` | Infraestrutura comum e WAN |

### Dentro do campus Lapa

| Bloco | Destino |
| :--- | :--- |
| `142.107.0.0/21` | Prédio Administrativo |
| `142.107.8.0/21` | Prédio Acadêmico 1 |
| `142.107.16.0/21` | Prédio Acadêmico 2 |
| `142.107.24.0/21` | Biblioteca |
| `142.107.32.0/21` | Data Center (inclui `142.107.36.0/24` = **pool NAT64**) |
| `142.107.40.0/22` | Wi-Fi corporativo (VLAN 300) |
| `142.107.44.0/21` | Wi-Fi de alunos (VLAN 301) |
| `142.107.52.0/23` | Wi-Fi de visitantes (VLAN 302) |
| `142.107.54.0/23` | VoIP (VLAN 400) |
| `142.107.56.0/22` | IoT de campus (VLAN 310) |
| `142.107.60.0/24` | Gerência out-of-band (VLAN 500) |
| `142.107.61.0/24` | Impressoras (VLAN 410) |
| `142.107.62.0/23` | Reserva de expansão do campus Lapa |

> Além dessa reserva, **cada `/21` de prédio está largamente subutilizado** (o Administrativo usa 1 de
> seus 8 `/24`), o que dá folga de crescimento local sem renumerar nada.

### Infraestrutura comum

| Bloco | Destino |
| :--- | :--- |
| `142.107.192.0/24` | Enlaces WAN ponto-a-ponto (`/30` por circuito) |
| `142.107.193.0/24` | Loopbacks de roteadores e switches L3 (`/32`) |
| `142.107.194.0/24` | DMZ institucional (serviços publicados) |
| `142.107.195.0/24` | **Science DMZ** (caminho de baixo atraso) |
| `142.107.196.0/24` | **Pool PAT** de saída para Internet dos prédios IPv4 |
| `142.107.197.0/24` – `142.107.199.0/24` | Reserva |

**Convenção:** o gateway de cada sub-rede é sempre o **primeiro endereço útil** (`.1` do bloco).
Faixa DHCP a partir do 20º endereço; os 19 primeiros são reservados a infraestrutura estática.

---

## 6. ⛔ Plano de endereçamento IPv6 — `20a1:db8::/32`

Hierarquia `/32` → `/48` por campus → `/56` por prédio → `/64` por VLAN.

| Prefixo | Destino |
| :--- | :--- |
| `20a1:db8:0::/48` | **Campus Lapa** |
| `20a1:db8:1::/48` | Campus Perdizes |
| `20a1:db8:2::/48` | Campus Vila Mariana |
| `20a1:db8:ffff::/48` | Enlaces WAN e loopbacks |

### Dentro do campus Lapa

| Prefixo | Prédio |
| :--- | :--- |
| `20a1:db8:0:0000::/56` | Administrativo *(reservado — IPv4 hoje)* |
| `20a1:db8:0:0100::/56` | Acadêmico 1 *(reservado — IPv4 hoje)* |
| **`20a1:db8:0:0200::/56`** | **Acadêmico 2 — IPv6 NATIVO em produção (R-03)** |
| `20a1:db8:0:0300::/56` | Biblioteca *(reservado — IPv4 hoje)* |
| `20a1:db8:0:0400::/56` | Data Center *(dual-stack)* |
| `20a1:db8:0:0500::/56` | Serviços de campus |

**Atribuição:** SLAAC + RDNSS nas VLANs de usuário; **DHCPv6 stateful** nas VLANs de servidor e de
laboratório (endereçamento determinístico para ACL e telemetria); estático na infraestrutura.
Todo segmento final é `/64`, sem exceção.

**Prefixo NAT64:** `64:ff9b::/96` (well-known, RFC 6052). **Pool IPv4 de tradução:** `142.107.36.0/24`.

---

## 7. ⛔ Decisões de arquitetura já fixadas para a Etapa 6

### MAN/WAN

| Item | Decisão |
| :--- | :--- |
| Topologia entre campi | **Malha completa (triângulo)** entre Lapa, Perdizes e Vila Mariana — 3 enlaces. Com 3 sites, a malha custa apenas 3 circuitos e elimina ponto único de falha. |
| Tecnologia | **Metro Ethernet (EVPL) da concessionária como transporte + MPLS L3VPN com SLA contratado por classe**; **SD-WAN overlay** para seleção dinâmica de caminho. Atende R-05. |
| Banda contratada | Lapa ↔ Perdizes **1 Gbps** · Lapa ↔ Vila Mariana **1 Gbps** · Perdizes ↔ Vila Mariana **500 Mbps** |
| Internet | **2 Gbps** centralizados na Lapa, com saída de contingência por Perdizes |
| Internacional | **10 Gbps dedicados via RNP/ANSP → Internet2 / GÉANT**, caminho separado do trânsito comercial (Labs 02 e 03) |
| Roteamento | **BGP** com as operadoras (ASN próprio, multi-homed) · **OSPF** interno |
| Multi-homing do Lab 03 | Dois provedores de trânsito internacional em **cabos submarinos distintos** |

### Mapeamento DiffServ das 4 classes

| Classe EEC | PHB | DSCP | CoS 802.1p | Fila | Banda | Descarte |
| :--- | :--- | ---: | :-: | :--- | ---: | :--- |
| **1 — Crítica** | **EF** | 46 | 5 | **LLQ** (priority) com *policer* | 5% | sem descarte |
| **2 — Tempo Real** | **AF41** | 34 | 4 | CBWFQ | 30% | WRED |
| **3 — Dados em Lote** | **AF31** / AF21 | 26 / 18 | 3 / 2 | CBWFQ | 38% | WRED |
| **4 — Serviços Gerais** | **AF11** / BE | 10 / 0 | 1 / 0 | banda residual | 25% | WRED agressivo |
| *Gerência* | CS6 | 48 | 6 | fila de controle | 2% | sem descarte |
| | | | | **TOTAL** | **100%** | |

> **Cuidado obrigatório:** a Classe 1 é de baixa vazão (até 2 Mbps). A LLQ precisa de *policer* para
> que o EF não consuma a banda das demais filas.
>
> **Fronteira de confiança:** a marcação é feita na **borda do acesso** (switch do local técnico),
> confiada no núcleo e **remarcada na saída para a operadora** conforme o contrato de SLA.

### Segurança

| Item | Decisão |
| :--- | :--- |
| Perímetro geral | **NGFW como VNF** no Data Center, para tráfego administrativo e acadêmico comum |
| **Labs de baixo atraso (R-04)** | **Science DMZ** — ACL sem estado em hardware no roteador de borda, **IDS passivo out-of-band** por espelhamento, segurança no host e autenticação forte no endpoint. **Sem firewall stateful no caminho de dados.** |
| Controle de acesso | **802.1X + RADIUS**, NAC com perfilamento e VLAN dinâmica, portal para visitantes |
| Criptografia | **MACsec** nos enlaces de campus · **IPsec** nos enlaces WAN · TLS nas aplicações |
| ⭐ Amarração de inovação | O **KMS do Lab 01 (QKD)** fornece chaves para o MACsec/IPsec dos enlaces — a pesquisa quântica vira serviço de segurança do próprio campus |
| Detecção | SIEM, NetFlow/IPFIX, IDS/IPS |
| Federação | **eduroam / CAFe** para parceiros internacionais |

---

## 8. Arquivos gerados a partir deste contrato

| Artefato | Conteúdo | Slide | Estado |
| :--- | :--- | :-: | :--- |
| `05-projeto-lan-vlan.md` | Etapa 5 — partes 3a–3e, 4a–4b, NFVs, Science DMZ | 7 | ✅ |
| `06a-projeto-man-wan.md` | Etapa 6, Bloco A — partes 5a–5f | 8 | ✅ |
| `06b-solucao-seguranca.md` | Etapa 6, Bloco B — partes 6a–6c | 9 | ✅ |
| `07-modus-operandi-e-inovacao.md` | Etapa 7 — partes 7 e 8 | 10, 11 | ✅ |
| `diagramas/topologia-campus-lapa.svg` + `.png` | Desenho topológico único (R-08) | 7 | ✅ |
| `diagramas/topologia-man-wan.svg` + `.png` | MAN/WAN + tabela DiffServ | 8 | ✅ |
| `diagramas/arquitetura-seguranca.svg` + `.png` | Dois caminhos de saída + QKD | 9 | ✅ |
| `diagramas/geradores/*.py` | Scripts que regeram os três diagramas | — | ✅ |
| Apresentação PowerPoint (11 slides) | Etapa 7 | todos | ❌ |
| Documento Word consolidado | Etapa 7 | — | ❌ |

> Os diagramas estão em **SVG vetorial**; PowerPoint e Word (Office 2016+) importam SVG sem perda de
> qualidade no projetor. Os `.png` em 3000 px servem de alternativa. Para regerar qualquer um após
> mudar um valor no contrato: `python3 diagramas/geradores/gen_<nome>.py`.
