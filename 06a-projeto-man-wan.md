# 06A — Projeto Físico-Lógico da Rede WAN/MAN

> **Etapa 6, Bloco A** — cobre integralmente a **parte 5 (a–f)** de `contexto/01-enunciado-oficial.md`.
> **Contrato de consistência:** todos os valores de topologia, tecnologia, banda, endereçamento e DiffServ
> deste documento são os congelados na **§7 de `contexto/08-parametros-congelados.md`**. Nada foi
> recalculado; este documento **desenvolve e justifica** as decisões congeladas.
> Divergências identificadas estão isoladas na **§8 — Ressalvas para revisão**, sem alterar os valores.
>
> **Regra de justificativa do projeto:** toda escolha é sustentada por um requisito de QoS de
> `contexto/04-labs-e-qos.md` ou por uma norma. O laboratório que motiva cada decisão está sempre nomeado.

---

## 0. Resumo executivo (o que a banca precisa ouvir em 60 segundos)

| Dimensão | Decisão | Requisito que a força |
| :--- | :--- | :--- |
| Topologia intercampi | **Malha completa em triângulo** — 3 circuitos | Failover do **Lab 03** ("sessão cirúrgica que nunca cai"); com 3 sites a malha custa o mesmo que o anel |
| Transporte | **Metro Ethernet EVPL (MEF 6.2/10.3) + MPLS L3VPN com SLA por classe** | **R-05** (serviço de concessionária) + necessidade de SLA contratual por PHB |
| Resiliência | **SD-WAN overlay** sobre os EVCs + IPsec | Seleção de caminho por aplicação; comutação < 150 ms com BFD |
| Banda | 1 G / 1 G / 500 M intercampi · 2 G Internet · **10 G internacional** | Vídeo cirúrgico 25–50 Mbps/câmera (Lab 03) e campanhas de até 100 Mbps/fluxo (Lab 02) |
| Internacional | **RNP/ANSP → Internet2 / GÉANT**, caminho **físico e lógico separado** do trânsito comercial | **R-09** + orçamento de atraso de **< 80 ms** do feedback háptico |
| Multi-homing | 2 provedores de trânsito internacional em **cabos submarinos distintos** | Lab 03 — descorrelação de risco geográfico |
| QoS | **DiffServ 4 classes + gerência**: EF (LLQ com *policer*) / AF41 / AF31–AF21 / AF11–BE / CS6 | Item 5c, cobrado nominalmente |
| Endereçamento WAN | `142.107.192.0/24` (PtP `/30`) e `142.107.193.0/24` (loopbacks `/32`) | **R-02** |
| Equipamentos | Roteadores com **encaminhamento em hardware (ASIC/NPU) e LLQ** | Requisito explícito do **Lab 03** |

---

# 1. (5a) Topologia da rede conectando todos os campi

## 1.1 Os três sites

| Campus | Escola | Papel na topologia WAN | Data Center |
| :--- | :--- | :--- | :--- |
| **Lapa** | Escola de Engenharia de Computação (EEC) — **novo** | **Hub de serviços**: Data Center, saída Internet principal, borda internacional, Science DMZ | Sim (vão livre, virtualizado — **R-06**) |
| **Perdizes** | Administração e Economia | Nó de malha + **saída Internet de contingência** | Sala técnica / mini-DC |
| **Vila Mariana** | Artes e Design | Nó de malha | Sala técnica |

## 1.2 Topologia escolhida: malha completa (triângulo)

**Decisão congelada (§7):** malha completa entre os três campi — **3 circuitos**.

### Por que malha e não estrela nem anel

Com **n = 3** sites, o número de enlaces de uma malha completa é `n(n−1)/2 = 3`. É exatamente o
mesmo número de enlaces de um anel de 3 nós e apenas **um circuito a mais** que a estrela. A malha é,
portanto, o único caso em que a topologia de maior conectividade **não custa mais**.

| Topologia | Circuitos | Ponto único de falha | Saltos máx. entre campi | Veredito |
| :--- | :-: | :--- | :-: | :--- |
| **Estrela (hub na Lapa)** | 2 | **Sim** — o CE da Lapa é SPOF para o tráfego Perdizes↔Vila Mariana | 2 | ❌ Perdizes e Vila Mariana perdem contato entre si se a Lapa cair |
| **Anel de 3 nós** | 3 | Não | 2 (no caso de falha) | ⚠️ Topologicamente idêntico à malha para n=3, mas o nome sugere proteção por *wrapping*, que não se aplica em L3 |
| **✅ Malha completa** | **3** | **Não** | **1** (2 em falha) | ✅ Mesmo custo, **1 salto** em regime normal, sobrevive a qualquer falha simples |

**Justificativa de QoS (não de custo):** cada salto adicional acrescenta atraso de enfileiramento e de
serialização. Na estrela, o tráfego **Classe 2 (AF41)** entre Perdizes e Vila Mariana atravessaria dois
CEs e dois PEs, dobrando o número de pontos de enfileiramento. Na malha, todo par de campi é
**adjacente em um salto** — o orçamento de jitter de **< 2 ms** do vídeo cirúrgico (Lab 03) e o de
**< 1 ms** do háptico não gastam nada com trânsito desnecessário.

**Justificativa de disponibilidade:** o Lab 03 exige *"multi-homing e failover de sessão"*. Uma topologia
que aceita SPOF na camada MAN torna o requisito de disponibilidade do lab **inatendível por construção**,
independentemente do quanto se invista na borda internacional.

### Diversidade física dos circuitos MAN

O triângulo só elimina o SPOF se os três circuitos não compartilharem infraestrutura. Requisitos contratuais
impostos à concessionária:

| Requisito | Especificação | Motivo |
| :--- | :--- | :--- |
| Última milha diversa | Entrada óptica por **dutos distintos** em cada campus (rotas norte e sul) | Rompimento de duto por obra viária é a causa nº 1 de queda de MAN |
| Rotas de backbone disjuntas | Declaração de **SRLG** (*Shared Risk Link Group*) disjunto pela operadora, com auditoria anual | Dois EVCs no mesmo par de fibra não são redundância |
| Operadoras distintas | Circuito Lapa↔Perdizes e Lapa↔Vila Mariana em **concessionárias diferentes** | Falha de plano de controle (MPLS) de uma operadora não derruba os dois |
| Energia | NTU/CPE em UPS + grupo gerador na sala de entrada | Continuidade da Classe 1 |

## 1.3 Roteadores CE — onde ficam

| Equipamento | Local físico | Redundância | Conecta-se a |
| :--- | :--- | :--- | :--- |
| **CE-LAPA-01** | Data Center da Lapa, rack de borda | Par ativo/ativo com CE-LAPA-02 (VRRP para o *default gateway* interno; eBGP ativo/ativo para fora) | Core-DC-01 (10 GbE) + NTU-LAPA-A |
| **CE-LAPA-02** | Data Center da Lapa, **rack distinto**, alimentação de PDU distinta | idem | Core-DC-02 (10 GbE) + NTU-LAPA-B |
| **RTR-INTL-01** | Data Center da Lapa, rack de borda | Interfaces duplicadas para os dois PoPs acadêmicos | Science DMZ + NTU-ANSP-A/B |
| **CE-PER-01** | Sala técnica do campus Perdizes | Enlace duplo (EVC para Lapa + EVC para Vila Mariana) já é o *backup* mútuo | NTU-PER-A/B |
| **CE-VM-01** | Sala técnica do campus Vila Mariana | idem | NTU-VM-A/B |

**Por que os CEs da Lapa ficam no Data Center e não em cada prédio:** o Data Center já concentra o
core L3 (2 × 24p SFP+ redundantes com VRRP + OSPF, §2 do contrato), a política DiffServ de campus e a
infraestrutura virtualizada (**R-06**). Colocar a borda WAN junto ao core mantém **uma única fronteira de
confiança DiffServ** de saída e evita que o tráfego intercampi faça *tromboning* por prédios intermediários.

## 1.4 Saída para a Internet

**Decisão congelada:** **2 Gbps centralizados na Lapa**, com **saída de contingência por Perdizes**.

| Item | Definição |
| :--- | :--- |
| Capacidade | **2 Gbps** na Lapa, entregues como **2 × 1 Gbps de operadoras distintas** (é isto que materializa o *multi-homing* de §7) |
| Balanceamento | eBGP ativo/ativo com *local-preference* simétrica; anúncio do `142.107.0.0/16` nos dois trânsitos |
| Contingência | Circuito de **1 Gbps em Perdizes**, anunciado com **AS-path prepend ×3**, assumindo o tráfego apenas quando os dois trânsitos da Lapa caem |
| Convergência | BFD (50 ms × 3 = **150 ms**) + BGP PIC Edge |

**Por que centralizar em vez de distribuir (saída Internet local em cada campus):**

1. **Fronteira de segurança única.** O NGFW como VNF, o anti-DDoS, o WAF e o IDS ficam num único ponto
   de aplicação. Distribuir a saída triplicaria o perímetro a defender — inaceitável diante da
   "grande preocupação com segurança" da premissa 2d.
2. **Coerência DiffServ.** A remarcação para o contrato de SLA acontece num só lugar (§3.4), evitando
   três políticas divergentes.
3. **O ativo raro está na Lapa.** O Data Center, o cluster HPC (Lab 02), o KMS (Lab 01) e o Science DMZ
   estão todos na Lapa. O tráfego já converge naturalmente para lá.
4. **Custo de banda.** Um único *pipe* de 2 Gbps é estatisticamente mais eficiente que três de menor
   porte: a multiplexação estatística de 1.579 usuários da Lapa somada aos demais campi reduz o pico
   agregado relativo.

> ⚠️ **Regra de ouro do projeto:** a saída Internet comercial **não** carrega tráfego dos Labs 02 e 03.
> Esse tráfego usa o caminho internacional dedicado (§1.5). São planos separados desde a interface física.

## 1.5 Conectividade internacional — o caminho dos Labs 02 e 03 (R-09)

**Decisão congelada:** **10 Gbps dedicados via RNP/ANSP → Internet2 / GÉANT, com caminho separado do
trânsito comercial.**

### Cadeia de conectividade

```
Lab 02 (VLAN 110) ─┐                    ┌── ANSP (PoP São Paulo) ── RedCLARA ──┐
Lab 03 (VLAN 120/121) ┼─ Science DMZ ─ RTR-INTL-01 ┤                           ├─ Internet2 (EUA)
Cluster HPC (VLAN 210) ┘   142.107.195.0/24        └── RNP (PoP-SP) ───────────┘   GÉANT (Europa)
                                   │
                          (sem firewall stateful — R-04)
```

| Elemento | Especificação | Justificativa |
| :--- | :--- | :--- |
| Acesso | **10 GbE** ao PoP acadêmico, em **2 circuitos** para PoPs distintos (ANSP e RNP) | Granularidade comercial do PoP acadêmico é 10 GbE; dois circuitos dão o multi-homing |
| Separação | Interfaces físicas próprias no RTR-INTL-01, VRF `SCIENCE` isolada da VRF `CORPORATE` | O trânsito comercial nunca compete por buffer com o háptico |
| Peering | eBGP com ANSP/RNP recebendo **apenas as rotas de P&D** (Internet2, GÉANT, RedCLARA) — **não é rota default** | Evita que tráfego de aluno vaze para a rede acadêmica internacional, o que violaria a AUP da RNP |
| Medição | **perfSONAR** (OWAMP/TWAMP) permanente contra os pares internacionais | Prova contratual do orçamento de 80 ms; sem medição fim-a-fim não há como defender o SLA |

### Orçamento de atraso unidirecional — o cálculo que sustenta o Lab 03

Requisito: **feedback háptico < 80 ms internacional** e **vídeo cirúrgico 4K < 100 ms** (`04-labs-e-qos.md` §3).

| Componente | Cálculo | Atraso |
| :--- | :--- | ---: |
| LAN campus Lapa (lab → RTR-INTL) | 3 saltos, LLQ, 10 GbE, serialização de 1500 B = 1,2 µs/salto | **< 1,0 ms** |
| Terrestre São Paulo → estação de ancoragem | ≈ 400 km × 5 µs/km (n≈1,47 ⇒ ~200.000 km/s) | **2,0 ms** |
| **Propagação submarina** (ancoragem BR → ancoragem EUA) | ≈ 10.500 km × 5 µs/km | **52,5 ms** |
| Terrestre ancoragem EUA → PoP Internet2 | ≈ 500 km × 5 µs/km | **2,5 ms** |
| Enfileiramento nos saltos WAN (8 saltos, todos com LLQ/EF) | 8 × 0,2 ms | **1,6 ms** |
| Processamento + IPsec **em hardware** nos CEs | 4 nós × 0,4 ms | **1,6 ms** |
| Rede do parceiro até o console | estimativa conservadora | **3,0 ms** |
| **TOTAL unidirecional** | | **≈ 64,2 ms** |
| **Margem contra o requisito de 80 ms** | | **≈ 15,8 ms (20%)** |

**Leituras obrigatórias deste orçamento:**

- **83% do atraso é propagação — física, não engenharia.** Isso muda toda a estratégia: como não se pode
  reduzir a velocidade da luz, os **15,8 ms de margem são o único recurso escasso do projeto** e não podem
  ser gastos com firewall stateful (**R-04**), com NAT no caminho de dados (§5.3) ou com saltos
  desnecessários de topologia (§1.2).
- **Vídeo 4K:** os mesmos 64,2 ms + codificação em FPGA (≈ 8 ms) + *buffer* de *de-jitter* de 10 ms
  ⇒ **≈ 82 ms < 100 ms** ✔.
- **Escolha do cabo importa mais que o roteamento.** Um caminho que suba pelo Caribe em vez de ir direto
  acrescenta ~2.000 km ⇒ **+10 ms**, consumindo dois terços da margem. Por isso a diversidade de cabos
  (§1.6) é especificada **por rota**, não apenas "por provedor".

## 1.6 Multi-homing com cabos submarinos distintos (Lab 03)

**Decisão congelada:** dois provedores de trânsito internacional em **cabos submarinos distintos**.

| Caminho | Provedor / rede | Sistema submarino | Ancoragem BR | Destino | Papel |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A (primário)** | ANSP → RedCLARA → **Internet2** | Sistema com ancoragem no **litoral sudeste** (Santos/Praia Grande) | Sudeste | Costa leste dos EUA | Menor atraso ⇒ carrega Classe 1 e 2 |
| **B (secundário)** | RNP → **GÉANT** / peering Internet2 na Europa | Sistema com ancoragem no **litoral nordeste** (Fortaleza) | Nordeste | Península Ibérica → Europa | Descorrelação geográfica total |

**Por que a diversidade é geográfica e não apenas comercial:** dois provedores diferentes que comprem
capacidade no **mesmo** sistema submarino falham juntos — âncora de navio, deslizamento submarino e
falha de repetidor derrubam o cabo, não o contrato. Ancoragens no **Sudeste e no Nordeste** e sistemas
com traçados oceânicos independentes garantem que nenhum evento físico único derrube os dois caminhos.
Isto é o que transforma "dois links" em disponibilidade real.

### Comutação: por que "nanossegundos" é atendível na prática

O requisito do Lab 03 fala em comutação quase instantânea. Convergência de protocolo de roteamento
**não** entrega isso — o melhor realista é BFD 50 ms × 3 = **150 ms**, e 150 ms de braço robótico parado
no meio de uma incisão é inaceitável. A solução tem **duas camadas**:

| Camada | Mecanismo | Tempo de recuperação | Aplica-se a |
| :--- | :--- | ---: | :--- |
| **Plano de dados — 1+1 *hitless*** | **Duplicação de fluxo**: o middleware de teleoperação envia o mesmo *stream* háptico simultaneamente pelos caminhos A e B, com número de sequência; o receptor aceita o primeiro pacote válido e descarta a cópia (princípio do **SMPTE ST 2022-7** / **IEEE 802.1CB FRER**) | **0 ms percebido** | **Classe 1** (háptico, 500 Kbps–1 Mbps — custo de banda desprezível) |
| **Plano de controle — BFD + BGP PIC** | BFD assíncrono 50 ms × multiplicador 3, *next-hop* pré-instalado na FIB | **≤ 150 ms** | Classes 2, 3 e 4 |

> **Esta é a resposta correta à pergunta "como uma cirurgia sobrevive a um corte de cabo?".** Não se
> sobrevive comutando rápido; sobrevive-se **não precisando comutar**. A Classe 1 tem vazão de até
> 2 Mbps — duplicá-la custa 2 Mbps em um enlace de 10 Gbps (**0,02%**), e compra recuperação sem perda
> de um único pacote. É o *trade-off* mais favorável do projeto inteiro e um candidato natural a ponto
> de inovação da Etapa 7.

## 1.7 Matriz de sobrevivência a falhas

| Cenário de falha | Efeito | Recuperação | Classes preservadas |
| :--- | :--- | :--- | :--- |
| Circuito Lapa↔Perdizes cai | Perdizes alcança a Lapa via Vila Mariana (2 saltos) | BFD 150 ms | 1, 2 e gerência **integralmente** (§2.4); 3 e 4 degradadas |
| CE-LAPA-01 falha | CE-LAPA-02 assume | VRRP < 1 s / BGP PIC 150 ms | Todas |
| Um trânsito Internet cai | O outro absorve 100% | eBGP + BFD | Todas, com possível congestionamento da Classe 4 |
| **Cabo submarino A rompido** | Caminho B assume | **0 ms** para Classe 1 (1+1); 150 ms para as demais | **Classe 1 sem perda de pacote** |
| PoP acadêmico ANSP indisponível | RNP assume os 10 G | eBGP | Todas |
| Data Center da Lapa indisponível | Perdizes vira saída Internet (prepend removido) | BGP, ~30 s | 4 (degradação aceita — cenário de desastre) |

---

# 2. (5b) Definição da tecnologia de rede WAN/MAN

## 2.1 Restrição de partida: R-05

> **R-05** — A interconexão dos 3 campi deve usar **serviços de concessionárias de telecomunicações**,
> não infraestrutura própria (premissa 1d do enunciado).

Isso elimina, **por restrição e não por mérito técnico**, qualquer solução de meio próprio. Registrado
explicitamente porque a alternativa técnica seria atraente: os três campi estão na mesma região
metropolitana e fibra escura própria daria a menor latência possível.

## 2.2 Solução adotada (congelada em §7)

> **Metro Ethernet (EVPL) da concessionária como transporte** + **MPLS L3VPN com SLA contratado por
> classe** + **SD-WAN overlay** para seleção dinâmica de caminho.

São **três camadas complementares**, não três alternativas concorrentes:

| Camada | Tecnologia | Norma | O que entrega |
| :--- | :--- | :--- | :--- |
| **1 — Acesso / transporte** | **Metro Ethernet EVPL** (*Ethernet Virtual Private Line*), serviço **E-Line** ponto-a-ponto | **MEF 6.2** (serviços), **MEF 10.3** (atributos), **MEF 23.2** (CoS) | Circuito Ethernet L2 dedicado entre campi, com CIR/EIR e *CE-VLAN ID preservation* |
| **2 — Roteamento / QoS contratual** | **MPLS L3VPN** | **RFC 4364** (BGP/MPLS IP VPN), **RFC 3270** (DiffServ sobre MPLS) | VRF por domínio (`CORPORATE`, `SCIENCE`), SLA com **PHB garantido por classe**, malha lógica automática |
| **3 — Overlay / resiliência** | **SD-WAN** com túneis **IPsec** | RFC 4301 (IPsec), *path selection* por aplicação | Escolha de caminho por SLA medido em tempo real, FEC/duplicação seletiva, cifra fim-a-fim |

### Por que as três camadas juntas

- **Metro Ethernet sozinho** entrega banda, mas o SLA é do *pipe* inteiro — não há como contratar
  "0,001% de perda para EF e 0,5% para BE". O vídeo cirúrgico compartilharia destino com o Wi-Fi de aluno.
- **MPLS L3VPN sozinho** entrega o SLA por classe (**é o item 5c inteiro**), mas o caminho é escolhido
  pela operadora e o cliente não enxerga degradação parcial (*brownout*): o circuito continua "up"
  enquanto o jitter sobe de 1 ms para 8 ms — o suficiente para inviabilizar a Classe 2.
- **SD-WAN sozinho** (sobre Internet) mede e escolhe caminho, mas **não tem SLA nenhum a escolher**.
  Sobre Internet pública, o atraso BR↔EUA varia dezenas de ms — incompatível com uma margem de 15,8 ms.

**A composição resolve cada lacuna da anterior:** o EVPL dá o meio, a L3VPN dá o SLA contratual por PHB,
e o SD-WAN dá a **verificação ativa** de que o SLA está sendo cumprido, comutando por política antes que
a degradação atinja a aplicação. O SD-WAN é aqui **instrumento de garantia de QoS**, não conveniência
operacional — é assim que ele deve ser defendido.

## 2.3 Alternativas avaliadas e descartadas

| Alternativa | Por que foi descartada |
| :--- | :--- |
| **Fibra escura própria / infraestrutura própria** | ❌ **Viola R-05.** (Tecnicamente seria a menor latência; a restrição é do enunciado.) |
| **Enlaces de rádio ponto-a-ponto (micro-ondas/mmWave)** | Sujeito a desvanecimento por chuva — em São Paulo, indisponibilidade sazonal incompatível com o SLA de 99,99% da Classe 1. Também é infraestrutura própria (R-05). |
| **VPN IPsec sobre Internet comercial (só)** | Sem SLA, sem PHB. O jitter da Internet pública é de ordem de dezenas de ms; o requisito da Classe 2 é **< 2 ms**. Fica como **terceiro caminho de contingência apenas para a Classe 4**. |
| **E-LAN (EVP-LAN, MEF multiponto L2)** | Um domínio de broadcast único abrangendo os três campi propaga tempestades de broadcast e falhas de STP entre campi. Além disso, sem L3 no meio, não há como aplicar PHB por classe na rede da operadora. |
| **SDH/PDH (E1/E3, linha privada TDM)** | Granularidade e custo/bit inviáveis para 1 Gbps; tecnologia em descomissionamento. Não suporta DiffServ. |
| **xDSL / GPON residencial** | Assimetria fatal: o Lab 02 **envia** bases históricas (fluxo *upstream* dominante). Sem SLA. |
| **Internet dedicada + túneis GRE, sem MPLS** | Mesmo problema da VPN sobre Internet: não há PHB contratável. Item 5c ficaria sem resposta. |
| **Satélite (GEO)** | Atraso de propagação ≥ 250 ms unidirecional — **excede sozinho** o orçamento total de 80 ms do Lab 03. (LEO aparece no Lab 04 como objeto de **pesquisa**, não como transporte de campus.) |

## 2.4 Dimensionamento das bandas contratadas

**Valores congelados (§7):** Lapa↔Perdizes **1 Gbps** · Lapa↔Vila Mariana **1 Gbps** ·
Perdizes↔Vila Mariana **500 Mbps** · Internet **2 Gbps** · Internacional **10 Gbps**.

Bases de cálculo: vazões por aplicação do **enunciado §3** e requisitos por laboratório de
`04-labs-e-qos.md`. Voz: 8 Kbps de *payload* + RTP/UDP/IP/Ethernet (58 B a cada 20 ms) ⇒
**31,2 Kbps por chamada** no fio.

### 2.4.1 Circuito Lapa ↔ Perdizes — 1 Gbps

| Classe | Fluxos | Cálculo | Demanda |
| :--- | :--- | :--- | ---: |
| **1 (EF)** | Sinalização de controle intercampi, comandos críticos | Teto de projeto da Classe 1 (`04` §5) | **2 Mbps** |
| **2 (AF41)** | VoIP intercampus (150 chamadas) | 150 × 31,2 Kbps | 4,7 Mbps |
| | Videoconferência (40 sessões) | 40 × 256 Kbps | 10,2 Mbps |
| | *Relay* de vídeo cirúrgico 4K para auditório (1 câmera) | 1 × 50 Mbps | 50,0 Mbps |
| | **Subtotal Classe 2** | | **≈ 65 Mbps** |
| **3 (AF31/AF21)** | Replicação de banco de dados, RPO de 15 min | sustentado | 40 Mbps |
| | **Backup incremental noturno: 1 TB em janela de 8 h** | 1×8×10¹² bits ÷ 28.800 s | **278 Mbps** |
| | Sincronização de *file system* e lotes de ERP | | 30 Mbps |
| | **Subtotal Classe 3** | | **≈ 348 Mbps** |
| **4 (AF11/BE)** | ERP, web, intranet, eduroam | banda residual | ≈ 250 Mbps |
| | *Equivalência:* 250 Mbps suportam **≈ 4.200** sessões ERP (60 Kbps) **ou ≈ 5.500** sessões web (45 Kbps) simultâneas | enunciado §3 | — |
| **Gerência (CS6)** | NetFlow/IPFIX, SNMP, telemetria, SIEM | 2% | 20 Mbps |
| **TOTAL DIMENSIONANTE** | | | **≈ 415 Mbps de tráfego real sobre 1 Gbps** |

**Por que 1 Gbps e não 500 Mbps:** o dimensionante é a **janela de replicação** (278 Mbps). Com 500 Mbps,
a Classe 3 teria apenas 190 Mbps garantidos (38%) e a janela de backup saltaria de 8 h para **~12 h**,
invadindo o horário produtivo e colocando a replicação em competição com o vídeo. Além disso, o portfólio
MEF entrega degraus comerciais de 10/100/**1000** Mbps — **não existe EVC de 750 Mbps**. 1 Gbps é o
degrau imediatamente superior à necessidade e deixa **~58% de folga** para crescimento (D-03 estabeleceu
20% de escalabilidade como padrão do projeto; aqui a folga é bem maior porque a granularidade comercial
é grosseira).

### 2.4.2 Circuito Lapa ↔ Vila Mariana — 1 Gbps

| Classe | Fluxos | Demanda |
| :--- | :--- | ---: |
| **1 (EF)** | Sinalização de controle | 2 Mbps |
| **2 (AF41)** | VoIP (100 chamadas = 3,1 Mbps) + aulas/videoconferência (20 × 256 K = 5,1 Mbps) + *streaming* de produção 4K comprimido (3 × 25 Mbps = 75 Mbps) | **≈ 83 Mbps** |
| **3 (AF31/AF21)** | Ingestão de projetos de mídia para renderização no cluster do DC da Lapa: 500 GB/dia em janela de 4 h ⇒ 500×8×10⁹ ÷ 14.400 s = **278 Mbps**; + backup 100 Mbps | **≈ 378 Mbps** |
| **4 / Gerência** | residual + 2% | ≈ 250 Mbps |
| **TOTAL** | | **≈ 463 Mbps sobre 1 Gbps** |

**Justificativa adicional (simetria de proteção):** este circuito precisa ser **igual** ao de Perdizes
porque, em falha do circuito Lapa↔Perdizes, ele passa a transportar **o tráfego dos dois campi** rumo ao
Data Center. Dimensioná-lo abaixo de 1 Gbps quebraria a matriz de sobrevivência da §1.7.

### 2.4.3 Circuito Perdizes ↔ Vila Mariana — 500 Mbps

Este é o único circuito que **não** toca o Data Center. O tráfego direto entre Administração/Economia e
Artes/Design é modesto (≈ 60 Mbps: VoIP, colaboração e ERP compartilhado). **O que dimensiona o circuito
é o modo de falha**, não o modo normal:

| Cenário | Tráfego a transportar | 500 Mbps atendem? |
| :--- | ---: | :--- |
| Normal | 60 Mbps | ✔ folga de 8× |
| **Falha de Lapa↔Perdizes** — Perdizes contorna por Vila Mariana | Classe 1 (2) + Classe 2 (65) + gerência (20) = **87 Mbps** obrigatórios; Classe 3 (348) desejáveis | ✔ **Classes 1, 2 e gerência preservadas integralmente**; Classe 3 recebe ~50% e a janela de backup estende; Classe 4 vira melhor esforço real |
| **Falha de Lapa↔Vila Mariana** | simétrico | ✔ idem |

> **É esta a defesa do 500 Mbps:** o circuito de contorno não precisa replicar a capacidade do circuito
> primário; precisa garantir que, em contingência, **nenhuma classe de tempo real ou crítica seja
> degradada**. Degradar lote e melhor esforço durante uma falha é uma decisão de projeto explícita e
> alinhada à hierarquia das 4 classes. Contratar 1 Gbps aqui seria pagar por capacidade que só a
> Classe 3 usaria, e apenas em falha.

### 2.4.4 Internet — 2 Gbps

| Componente | Cálculo | Demanda |
| :--- | :--- | ---: |
| Usuários do campus Lapa (1.579), 40% de simultaneidade, 2 Mbps/sessão de navegação e vídeo educacional | 1.579 × 0,40 × 2 Mbps | 1,26 Gbps |
| Serviços publicados na DMZ (web institucional, e-mail, portal) | | 200 Mbps |
| Acesso à Internet dos campi de Perdizes e Vila Mariana em regime normal (saem pela Lapa) | | 400 Mbps |
| Reserva para picos de matrícula/EAD | | 140 Mbps |
| **TOTAL** | | **≈ 2 Gbps** ✔ |

### 2.4.5 Internacional — 10 Gbps

| Componente | Cálculo | Demanda |
| :--- | :--- | ---: |
| **Lab 03** — sessão cirúrgica: 2 câmeras 4K estéreo (2 × 50) + retorno de vídeo (25) + háptico bidirecional (2) + telemetria (3) | | 180 Mbps/sessão |
| 2 sessões simultâneas × **duplicação 1+1** (§1.6) | 180 × 2 × 2 | **720 Mbps** |
| **Lab 02** — campanha de transferência com **16 fluxos paralelos** (GridFTP/Globus) a 100 Mbps cada | 16 × 100 Mbps | **1,6 Gbps** |
| perfSONAR, monitoramento e telemetria contínua | | 50 Mbps |
| Federação (eduroam/CAFe), periódicos, colaboração acadêmica geral | | 200 Mbps |
| **TOTAL** | | **≈ 2,6 Gbps** |

**Por que 10 Gbps e não 2,5 Gbps** — três argumentos, e o terceiro é o decisivo:

1. **Granularidade da interface.** A entrega no PoP acadêmico (ANSP/RNP) é em **10 GbE**; não há degrau
   intermediário contratável.
2. **Crescimento das campanhas.** O Lab 02 troca bases históricas *periodicamente*; o volume por campanha
   cresce com a série temporal, não é estacionário.
3. **⭐ Princípio de projeto do Science DMZ (ESnet): o caminho de dados de longa distância deve ser
   *over-provisioned*.** A razão é aritmética: o **BDP** (*Bandwidth-Delay Product*) de um fluxo a
   10 Gbps com RTT de 160 ms é `10×10⁹ × 0,160 ÷ 8` = **200 MB em voo**. Numa rede de RTT longo, uma
   única perda por *buffer* cheio faz o controle de congestionamento do TCP cortar a janela e leva
   **dezenas de segundos** para recuperar a vazão. Ou seja: **em WAN internacional, congestionamento
   não degrada suavemente — ele colapsa a vazão.** Dimensionar o enlace para "caber justo" garante perda
   e, portanto, garante o não cumprimento do requisito de "perda zero por integridade das bases"
   (`04-labs-e-qos.md` §2). Os DTNs recebem *buffers* TCP ajustados a esse BDP (§6.2).

## 2.5 Roteamento

### 2.5.1 BGP com as operadoras

| Sessão | Tipo | Peer | Política |
| :--- | :--- | :--- | :--- |
| CE-LAPA-01 ↔ PE Operadora A | **eBGP** (L3VPN + trânsito) | AS da operadora A | Anuncia `142.107.0.0/16` e `20a1:db8::/32`; recebe *default* + *full table* filtrada |
| CE-LAPA-02 ↔ PE Operadora B | **eBGP** | AS da operadora B | idem, *local-preference* simétrica (ativo/ativo) |
| CE-PER-01 ↔ PE | **eBGP** | operadora | Anuncia `142.107.64.0/18`; trânsito com **AS-path prepend ×3** (contingência) |
| CE-VM-01 ↔ PE | **eBGP** | operadora | Anuncia `142.107.128.0/18` |
| RTR-INTL-01 ↔ ANSP / RNP | **eBGP** | AS da rede acadêmica | Anuncia **apenas** `142.107.195.0/24` (Science DMZ), `142.107.18.0/26`, `142.107.19.0/24` e os `/56` IPv6 dos labs; recebe **somente** rotas de P&D (**sem default**) |
| CE-LAPA-01 ↔ CE-LAPA-02 | **iBGP** | AS próprio | Sincronismo de borda, *next-hop-self* |

**Por que BGP é obrigatório e não opcional:** *multi-homing* com dois provedores exige que a
universidade tenha **ASN próprio** e anuncie seu bloco por conta própria (**RFC 1930**). Sem isso, não é
possível manter o mesmo endereçamento em duas operadoras — e sem endereçamento estável, o *failover* dos
Labs 02 e 03 quebraria as sessões TCP e as ACLs dos parceiros internacionais a cada comutação.

**Higiene obrigatória de BGP:**

| Controle | Especificação |
| :--- | :--- |
| Filtro de prefixo | *Prefix-list* de saída travada nos blocos próprios (impede vazamento de rota) |
| `maximum-prefix` | Limite na entrada de cada trânsito, com *restart* — protege a FIB |
| **RPKI ROA** | Origem `142.107.0.0/16` + `20a1:db8::/32` assinada no AS próprio; validação de origem nas sessões de entrada |
| BFD | 50 ms × 3 em todas as sessões eBGP |
| BGP PIC Edge | *Next-hop* alternativo pré-instalado na FIB |
| BTSH / GTSM + MD5/TCP-AO | Proteção das sessões |

### 2.5.2 OSPF interno

| Parâmetro | Valor |
| :--- | :--- |
| Protocolo | **OSPFv2** (IPv4) e **OSPFv3** (IPv6), instâncias separadas |
| Área 0 (backbone) | Data Center da Lapa: core L3, CEs, RTR-INTL, loopbacks |
| Área 1 | Prédio Administrativo |
| Área 2 | Acadêmico 1 |
| Área 3 | Acadêmico 2 (**totally stub** não se aplica — precisa de rota específica para os parceiros; usa **NSSA**) |
| Área 4 | Biblioteca |
| Custo de referência | `auto-cost reference-bandwidth 100000` (100 Gbps) — sem isso, 10 GbE e 100 GbE empatam com custo 1 e o *leaf-spine* fica invisível ao SPF |
| Temporizadores | *Fast hello* (`dead-interval minimal hello-multiplier 4`) + **BFD** |
| Autenticação | HMAC-SHA (OSPFv2) / IPsec AH (OSPFv3) |
| Redistribuição | **BGP → OSPF apenas rota default**, com `route-map` e *tag*; **OSPF → BGP** apenas os agregados por campus. *Tags* impedem realimentação (loop de redistribuição mútua) |

**Por que OSPF e não IS-IS:** ambos atenderiam. OSPF foi escolhido por já ser a decisão da Etapa 5
(`08-parametros-congelados.md` §2: "roteamento inter-VLAN por SVI, 802.1Q, OSPF" na distribuição e
"VRRP + OSPF" no core) — **manter um único IGP no campus e na borda evita uma fronteira de redistribuição
adicional**, que é a origem clássica de rota-fantasma e de *blackhole* em convergência.

**Por que a WAN não roda OSPF com a operadora:** na L3VPN, o CE fala **eBGP** com o PE. A separação
IGP-interno / BGP-externo mantém a tabela de rotas do campus imune a instabilidade da operadora
(*route flap* não propaga para o SPF interno).

### 2.5.3 Plano de controle do overlay SD-WAN

Os túneis IPsec do SD-WAN formam uma malha lógica sobre os EVCs. As decisões de caminho por aplicação
usam medições ativas (*probes* de latência, jitter e perda a cada 100 ms), com política:

| Classe | Política de seleção de caminho |
| :--- | :--- |
| **1 (EF)** | **Duplicação 1+1** por ambos os caminhos disponíveis (§1.6) — não "seleciona", replica |
| **2 (AF41)** | Caminho de menor jitter medido; **comuta se jitter > 2 ms** por 3 amostras consecutivas |
| **3 (AF31/21)** | Caminho de maior banda disponível; tolera comutação |
| **4 (AF11/BE)** | Qualquer caminho, incluindo o terceiro caminho de Internet comercial |

---

# 3. (5c) ⭐ Parametrização dos valores DiffServ

> Item **explicitamente cobrado** pelo enunciado (parte 5c). Esta seção traduz as **4 Classes de Serviço
> da EEC** (`04-labs-e-qos.md` §5) em **PHBs concretos** (RFC 2474/2475, RFC 3246 para EF, RFC 2597 para
> AF), com fila, banda, descarte e ponto de aplicação.

## 3.1 Tabela mestra DiffServ (reprodução literal do contrato §7)

| Classe EEC | PHB | DSCP | CoS 802.1p | Fila | Banda | Descarte |
| :--- | :--- | ---: | :-: | :--- | ---: | :--- |
| **1 — Crítica** | **EF** | 46 | 5 | **LLQ** (priority) com *policer* | 5% | sem descarte |
| **2 — Tempo Real** | **AF41** | 34 | 4 | CBWFQ | 30% | WRED |
| **3 — Dados em Lote** | **AF31** / AF21 | 26 / 18 | 3 / 2 | CBWFQ | 38% | WRED |
| **4 — Serviços Gerais** | **AF11** / BE | 10 / 0 | 1 / 0 | banda residual | 25% | WRED agressivo |
| *Gerência* | CS6 | 48 | 6 | fila de controle | 2% | sem descarte |
| | | | | **TOTAL** | **100%** | |

## 3.2 Tabela expandida — o que efetivamente se configura

| Classe | Aplicações (labs) | PHB | DSCP dec | DSCP bin | 802.1p | MPLS EXP | Disciplina | Banda em 1 Gbps | Descarte |
| :--- | :--- | :--- | ---: | :--- | :-: | :-: | :--- | ---: | :--- |
| **1 — Crítica** | Controle robótico e háptico (**Lab 03**, VLAN 121); alertas V2X (**Lab 04**, VLAN 131); PTP e controle SDN (**Lab 01**, VLAN 101) | **EF** | **46** | `101110` | **5** | 5 | **LLQ** *priority* + **policer 50 Mbps** | **50 Mbps (5%)** | *tail drop* após o policer; **sem WRED** |
| **2 — Tempo Real** | Vídeo cirúrgico 4K (**Lab 03**, VLAN 120); instrumentação quântica (**Lab 01**, VLAN 100); VoIP (VLAN 400) | **AF41** | **34** | `100010` | **4** | 4 | CBWFQ | **300 Mbps (30%)** | **WRED** min 60% / max 90% |
| **3 — Lote (alta)** | Modelagem climática e transferência internacional (**Lab 02**, VLANs 110 e 210) | **AF31** | **26** | `011010` | **3** | 3 | CBWFQ | **380 Mbps (38%)**, compartilhados com AF21 | **WRED** min 50% / max 85% |
| **3 — Lote (média)** | Servidores docentes (VLAN 32), bancos de dados (VLAN 202), chaves QKD | **AF21** | **18** | `010010` | **2** | 2 | CBWFQ (mesma classe, *drop precedence* maior) | (idem, cede a AF31) | **WRED** min 40% / max 80% |
| **4 — Gerais** | ADM, salas de aula, IoT comum (VLAN 130), dashboards, servidores intranet | **AF11** | **10** | `001010` | **1** | 1 | banda residual | **250 Mbps (25%, residual)** | **WRED agressivo** min 20% / max 60% |
| **4 — Melhor esforço** | Wi-Fi de alunos (301) e visitantes (302), baias da biblioteca (41), sistemas de desenvolvimento (203) | **BE (DF)** | **0** | `000000` | **0** | 0 | banda residual, peso menor | (idem) | **WRED muito agressivo** min 10% / max 50%, *mark-prob* 1/5 |
| **Gerência** | SNMP, NetFlow/IPFIX, SSH, telemetria, sinalização de roteamento (VLAN 500) | **CS6** | **48** | `110000` | **6** | 6 | fila de controle dedicada | **20 Mbps (2%)** | sem descarte |

> **Coerência com o Lab 01** (`04-labs-e-qos.md` §1, que já usava EF / AF41 / DF): PTP e controle SDN
> permanecem em **EF**; dados quânticos/QKD permanecem em **AF41** dentro do laboratório e são
> reclassificados para **AF21** na saída WAN, porque na WAN esse tráfego é **lote com integridade**,
> não tempo real. O acesso acadêmico permanece **DF/BE**. Nenhuma marcação do Lab 01 foi contrariada.

### Notas de correção técnica que a banca costuma cobrar

- **AF é uma família de 4 classes × 3 precedências de descarte** (RFC 2597). AF41 e AF31 são **classes
  distintas**; AF31/AF32/AF33 são a **mesma** classe com precedências de descarte crescentes. Por isso a
  Classe 3 usa AF31 e AF21 dentro da **mesma reserva de 38%**, com WRED mais agressivo no AF21 — é o
  AF21 que é descartado primeiro sob congestionamento, não o AF31.
- **EF (RFC 3246) exige limitação de taxa por definição.** O PHB só é implementável se a taxa de chegada
  de EF for menor que a taxa de serviço configurada. Sem *policer*, EF não é EF — é uma fila de
  prioridade estrita sem contrato, que é outra coisa.
- **CS6 fora da hierarquia de classes de usuário.** Gerência não é "mais importante que o vídeo
  cirúrgico"; está numa fila separada porque, se a rede perder gerência durante um incidente, perde-se a
  capacidade de diagnosticar e restaurar todas as outras classes.

## 3.3 Conferência da soma de bandas

A tabela congelada soma **exatamente 100%**: `5 + 30 + 38 + 25 + 2 = **100%**`. Essa é também a
alocação efetivamente configurada:

| Fila | Tipo de alocação | Valor configurado (1 Gbps) |
| :--- | :--- | ---: |
| Classe 1 (EF) | **Reserva de prioridade** com policer | 50 Mbps (5%) |
| Classe 2 (AF41) | **Banda garantida** (CBWFQ) | 300 Mbps (30%) |
| Classe 3 (AF31/AF21) | **Banda garantida** (CBWFQ) | 380 Mbps (38%) |
| Gerência (CS6) | **Banda garantida** | 20 Mbps (2%) |
| **Subtotal reservado** | | **750 Mbps (75%)** |
| Classe 4 (AF11/BE) | **`bandwidth remaining` — residual, não reserva** | **250 Mbps (25%)** |

> ✅ **Corrigido no contrato em 13/08:** a versão anterior atribuía **40%** à Classe 3, e a soma dava
> 102% — reservas explícitas acima de 100% são rejeitadas pelo próprio `policy-map` do equipamento.
> Com a Classe 3 em **38%**, o `policy-map` é aceito sem qualquer interpretação de conveniência, e
> os 25% da Classe 4 são exatamente o que sobra como `bandwidth remaining`. **Não há mais nada a
> reconciliar** — o slide pode simplesmente somar a coluna.

> **Ponto favorável, não defeito:** por serem *garantias mínimas*, quando as classes altas não usam sua
> reserva (o que é a regra — a Classe 1 consome 2 Mbps dos 50 reservados), a banda ociosa é
> automaticamente cedida às classes inferiores pelo escalonador. O CBWFQ nunca desperdiça capacidade.

## 3.4 Fronteira de confiança (*trust boundary*)

**Decisão congelada:** *"a marcação é feita na borda do acesso (switch do local técnico), confiada no
núcleo e remarcada na saída para a operadora conforme o contrato de SLA."*

### Os três estágios

```
[ Estação / instrumento ]      [ Switch de acesso ]         [ Distribuição → Core ]        [ CE → PE ]
       NÃO CONFIÁVEL      →    MARCA / RE-MARCA (MF)   →     CONFIA (BA classifier)   →   REMARCA p/ SLA
                                     ↑ fronteira                                            ↑ fronteira
                                     de confiança                                           contratual
```

| Estágio | Onde | O que acontece | Norma |
| :--- | :--- | :--- | :--- |
| **1 — Marcação** | **Switch de acesso do local técnico** (20 switches, §2 do contrato) | **Classificação MF** (*Multi-Field*: ACL L3/L4, porta, VLAN, perfil NAC) e escrita do DSCP + 802.1p. Portas de usuário em `mls qos trust none` — **qualquer DSCP vindo do host é zerado e remarcado** | RFC 2475 §2.3.3 |
| **2 — Confiança** | Uplinks acesso→distribuição→core, backbone óptico, core→CE | **Classificação BA** (*Behavior Aggregate*): apenas lê o DSCP e enfileira. Sem reclassificação — economiza latência e mantém coerência | RFC 2474 |
| **3 — Remarcação contratual** | **Saída CE → PE da operadora** | Mapeia DSCP interno → **CoS contratada** e → **MPLS EXP** (RFC 3270, modo *pipe*: o EXP carrega a classe na rede da operadora e o **DSCP original é preservado** para o destino) | RFC 3270 |

### Exceções à regra "não confiar no host" — e por que cada uma é segura

| Porta | Política | Justificativa |
| :--- | :--- | :--- |
| Telefone IP (VLAN 400) | `trust dscp` condicionado a **LLDP-MED**; a confiança cai automaticamente se o telefone for removido | O telefone já marca AF41 corretamente; a condicionalidade impede que um PC plugado no lugar herde a confiança |
| Instrumentação dos labs (VLANs 100, 101, 110, 120, 121, 130, 131) | `trust dscp` **condicionado a autenticação 802.1X bem-sucedida** com certificado de dispositivo | FPGAs de captura cirúrgica e módulos PTP marcam na origem, com precisão que o switch não consegue reproduzir (o switch não distingue um pacote háptico de um pacote de telemetria do mesmo fluxo UDP). A autenticação forte é o que torna a confiança aceitável — casa com a estratégia do Science DMZ (**R-04**), que troca firewall por autenticação no *endpoint* |
| Wi-Fi de alunos e visitantes (301, 302) | `trust none` + *policer* + remarcação forçada para **BE** | Impede que um aluno marque EF no próprio notebook e roube a fila de prioridade do bisturi robótico. **Sem esta regra, todo o modelo DiffServ é trivialmente derrotável.** |
| Servidores do DC (VLANs 200–220) | `trust dscp` com ACL de verificação | Servidores gerenciados, mas a ACL garante que apenas os DSCPs esperados por VLAN passem |

## 3.5 O *policer* obrigatório da LLQ da Classe 1

> **Alerta do contrato:** *"a Classe 1 é de baixa vazão (até 2 Mbps). A LLQ precisa de policer para que
> o EF não consuma a banda das demais filas."*

**O mecanismo do problema.** A LLQ (*Low Latency Queuing*) é uma fila de **prioridade estrita**: o
escalonador só atende as filas CBWFQ quando a fila de prioridade está **vazia**. Isso é exatamente o que
entrega os < 5 ms da Classe 1 — e é exatamente o que a torna perigosa. Sem limite:

1. Um fluxo marcado EF em *loop*, um ataque de marcação, ou uma falha de software num FPGA de captura
   pode injetar centenas de Mbps em EF.
2. A fila de prioridade nunca esvazia.
3. **As filas AF41, AF31, AF21, AF11 e CS6 param de ser atendidas** — *starvation* total.
4. Perde-se o vídeo cirúrgico, a modelagem climática, a intranet **e a gerência**, esta última justamente
   quando é mais necessária para diagnosticar.

**A configuração.**

| Parâmetro | Valor | Justificativa |
| :--- | :--- | :--- |
| Taxa do *policer* | **50 Mbps** (5% de 1 Gbps) | Demanda real da Classe 1 é **até 2 Mbps** (`04` §5) ⇒ margem de **25×** para rajadas e crescimento |
| *Burst* (Bc) | **62.500 bytes** (≈ 10 ms a 50 Mbps) | Absorve rajadas de pacotes pequenos e de alta frequência típicas do háptico (`04` §3) sem descartar |
| Ação em conformidade | transmitir com DSCP 46 preservado | — |
| Ação em excesso | **descartar** | Não remarcar para classe inferior: tráfego EF fora de contrato é, por definição, anomalia ou ataque; rebaixá-lo apenas moveria o problema para a fila AF41 |
| Alarme | *trap* SNMP + evento no SIEM ao ultrapassar 20 Mbps sustentados | 10× a demanda nominal indica anomalia muito antes do limite |

> **Reconciliação com "sem descarte" na tabela congelada:** a coluna *Descarte* significa que a fila
> **não aplica WRED** — dentro do contrato, nenhum pacote EF é descartado por gestão ativa de fila. O
> *policer* atua **antes** da fila, sobre tráfego que está **fora** do contrato. As duas afirmações são
> complementares, não contraditórias, e é assim que devem ser defendidas.
>
> **Reforço de segurança:** o *policer* é aplicado **por VLAN de origem** (101, 121, 131). Uma VLAN
> comprometida não consome a cota das outras duas — nem o Lab 04 pode, por acidente, silenciar o Lab 03.

## 3.6 *Policing* da Classe 4

A Classe 4 é a maior em número de estações (Wi-Fi de alunos, visitantes, IoT comum, salas de aula) e a
que menos garantia recebe. É preciso impedir que o volume dela pressione as classes superiores no
momento em que a fila fica cheia.

**Marcador de duas taxas e três cores** (*trTCM*, **RFC 2698**), aplicado na **entrada** do switch de
acesso, por porta:

| Cor | Condição | Ação |
| :--- | :--- | :--- |
| **Verde** | ≤ CIR (100 Mbps agregado por switch de acesso) | Marca **AF11** (DSCP 10) e transmite |
| **Amarelo** | > CIR e ≤ PIR (200 Mbps) | **Remarca para BE** (DSCP 0) e transmite — sobrevive se houver folga, morre primeiro no WRED |
| **Vermelho** | > PIR | **Descarta** |

Políticas complementares:

| Alvo | Limite | Motivo |
| :--- | :--- | :--- |
| Wi-Fi de visitantes (VLAN 302) | **5 Mbps por sessão**, 50 Mbps agregados | Rede isolada, sem compromisso de serviço |
| Wi-Fi de alunos (VLAN 301) | 20 Mbps por sessão | Preserva a experiência coletiva contra *downloads* individuais |
| Sistemas de desenvolvimento (VLAN 203) | BE, sem garantia | Ambiente de aluno, explicitamente melhor esforço |
| **IoT (VLAN 130)** | *Policer* por gateway + limite de PPS | Milhares de dispositivos de baixa capacidade são vetor de DDoS; a proteção aqui é tanto de QoS quanto de segurança |

**Nota de coerência com o Lab 01:** o tráfego "Acadêmico" do Lab 01 já era especificado como
*"best-effort com policing"* (`04-labs-e-qos.md` §1). Esta seção é a implementação daquele requisito.

## 3.7 *Shaping* na saída WAN — HQoS

**Por que *shaping* e não só filas.** O EVC contratado tem **CIR** definido (ex.: 1 Gbps), mas a interface
física do CE pode ser de **10 GbE**. Sem *shaping*, o CE transmite em rajadas de 10 Gbps; o **PE da
operadora aplica seu próprio policer na entrada e descarta o excesso — sem olhar DSCP**. O resultado é
perda aleatória distribuída por todas as classes, inclusive EF. **O *shaping* de saída existe para que o
descarte, quando inevitável, aconteça no *nosso* equipamento, onde ele é seletivo por classe.**

**Política hierárquica (HQoS), em dois níveis:**

```
policy-map WAN-PARENT                      ! nível 1 — molda ao CIR do EVC
  class class-default
    shape average 1000000000               ! 1 Gbps = CIR contratado
    service-policy WAN-CHILD               ! nível 2 — reparte dentro do shaper

policy-map WAN-CHILD
  class CLASSE-1-EF                        ! match dscp ef
    priority                               ! LLQ
    police cir 50000000 bc 62500 conform-action transmit exceed-action drop
  class GERENCIA-CS6                       ! match dscp cs6
    bandwidth percent 2
  class CLASSE-2-AF41                      ! match dscp af41
    bandwidth percent 30
    random-detect dscp-based               ! WRED
  class CLASSE-3-AF31-AF21                 ! match dscp af31 af21
    bandwidth percent 40
    random-detect dscp-based               ! AF21 descarta antes de AF31
  class class-default                      ! Classe 4 — AF11 e BE
    bandwidth remaining percent 100
    random-detect dscp-based               ! agressivo; BE antes de AF11
    fair-queue                             ! evita que um fluxo BE domine os demais
```

| Parâmetro de *shaping* | Valor | Justificativa |
| :--- | :--- | :--- |
| Tc (intervalo de committed) | **10 ms** | Intervalos maiores (padrão de 125 ms) acumulam atraso de *shaping* que consumiria a margem de 15,8 ms do Lab 03 |
| Bc | CIR × Tc = 10 Mbit | Decorre do Tc |
| Be (excess burst) | **0** | Não emprestar contra o futuro: rajada acima do CIR seria policiada no PE de qualquer forma |
| Profundidade da fila EF | ≤ 10 ms de serviço | Fila grande na LLQ é *bufferbloat* — trocaria descarte por atraso, o pior negócio possível para a Classe 1 |

**Fragmentação e intercalação (LFI):** **não é necessária**. A 1 Gbps, a serialização de um quadro de
1500 B é `1500×8 ÷ 10⁹` = **12 µs**; a 10 Gbps, **1,2 µs**. LFI só se justifica abaixo de ~768 Kbps,
onde a serialização passa de 15 ms. Registrado porque é pergunta clássica de prova.

## 3.8 SLA contratado por classe (o que vai no contrato com a concessionária)

Distâncias na MAN de São Paulo (Lapa↔Perdizes ≈ 5 km, Lapa↔Vila Mariana ≈ 12 km) ⇒ propagação
≈ 60 µs. **A latência da MAN é dominada por equipamento, não por distância**, o que torna os alvos
abaixo exigentes mas plenamente contratáveis.

| Classe | PHB | Disponibilidade | Latência (RTT, intra-SP) | Jitter | Perda | Verificação |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| **1 — Crítica** | EF | **99,99%** | **≤ 5 ms** | **≤ 1 ms** | **≤ 0,001%** | Y.1731 DM/LM contínuo + TWAMP |
| **2 — Tempo Real** | AF41 | 99,95% | ≤ 10 ms | ≤ 2 ms | ≤ 0,05% | Y.1731 + perfSONAR |
| **3 — Lote** | AF31/AF21 | 99,9% | ≤ 20 ms | — | ≤ 0,1% | TWAMP + contadores |
| **4 — Gerais** | AF11/BE | 99,5% | ≤ 40 ms | — | ≤ 0,5% | amostragem |
| **Gerência** | CS6 | **99,99%** | ≤ 5 ms | — | ≤ 0,001% | acompanha a Classe 1 |

Instrumentação obrigatória na demarcação: **IEEE 802.1ag (CFM)** e **ITU-T Y.1731** (medição de atraso e
perda) habilitados na NTU — é o que permite **provar** violação de SLA e acionar multa contratual, em vez
de discutir com a operadora sem dado.

## 3.9 Mapeamento sem fio (802.11e / WMM)

O Wi-Fi 6 do campus (53 APs) precisa preservar as classes; caso contrário, a hierarquia se perde no
último salto:

| Classe EEC | DSCP | Categoria de acesso WMM | Fila 802.11e |
| :--- | ---: | :--- | :--- |
| 1 — Crítica | EF 46 | **AC_VO** (voz) | 6/7 |
| 2 — Tempo Real | AF41 34 | **AC_VI** (vídeo) | 4/5 |
| 3 — Lote | AF31/21 | **AC_BE** | 0/3 |
| 4 — Gerais | AF11 / BE | **AC_BK / AC_BE** | 1/2 |

Conversão DSCP↔UP conforme **RFC 8325**, aplicada na controladora e nos APs. Wi-Fi de alunos e visitantes
é **forçado** a AC_BE/AC_BK independentemente da marcação do cliente.

---

# 4. (5d) Endereçamento IPv4 da WAN — dentro de `142.107.0.0/16`

## 4.1 Blocos congelados utilizados (contrato §5)

| Bloco | Destino |
| :--- | :--- |
| `142.107.0.0/18` | **Campus Lapa (EEC)** |
| `142.107.64.0/18` | Campus Perdizes |
| `142.107.128.0/18` | Campus Vila Mariana |
| `142.107.192.0/18` | **Infraestrutura comum e WAN** |
| ↳ `142.107.192.0/24` | **Enlaces WAN ponto-a-ponto (`/30` por circuito)** |
| ↳ `142.107.193.0/24` | **Loopbacks de roteadores e switches L3 (`/32`)** |
| ↳ `142.107.194.0/24` | DMZ institucional |
| ↳ `142.107.195.0/24` | **Science DMZ** |
| ↳ `142.107.196.0/24` | **Pool PAT** de saída para Internet dos prédios IPv4 |
| ↳ `142.107.197.0/24` – `142.107.199.0/24` | Reserva |

**Por que `/30` e não `/31`:** a **RFC 3021** permite `/31` em enlaces ponto-a-ponto e economizaria 2
endereços por circuito. O `/30` foi mantido porque (a) o `142.107.192.0/24` comporta **64 circuitos `/30`**
contra os ~17 necessários — não há escassez que justifique a economia; e (b) o endereço de rede e o de
broadcast explícitos facilitam depuração, ACL e leitura em auditoria. **Escassez não é o problema aqui;
clareza operacional é o critério.**

## 4.2 Tabela de enlaces ponto-a-ponto — os 3 circuitos do triângulo

| # | Circuito | Sub-rede `/30` | Faixa útil | IP lado A | IP lado B | Máscara | Banda |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- | ---: |
| **C1** | **Lapa ↔ Perdizes** | `142.107.192.0/30` | .1 – .2 | **142.107.192.1** (CE-LAPA-01) | **142.107.192.2** (CE-PER-01) | 255.255.255.252 | **1 Gbps** |
| **C2** | **Lapa ↔ Vila Mariana** | `142.107.192.4/30` | .5 – .6 | **142.107.192.5** (CE-LAPA-02) | **142.107.192.6** (CE-VM-01) | 255.255.255.252 | **1 Gbps** |
| **C3** | **Perdizes ↔ Vila Mariana** | `142.107.192.8/30` | .9 – .10 | **142.107.192.9** (CE-PER-01) | **142.107.192.10** (CE-VM-01) | 255.255.255.252 | **500 Mbps** |

**Convenções aplicadas** (coerentes com o contrato §5, "o gateway é sempre o primeiro endereço útil"):
o **menor endereço útil** de cada `/30` é sempre o lado do campus de **maior hierarquia** (Lapa > Perdizes
> Vila Mariana). Regra determinística — dispensa consulta a planilha durante um incidente.

**Sequência de alocação:** os `/30` avançam de 4 em 4 (`.0`, `.4`, `.8`, `.12`…) na ordem
`circuitos de malha → acessos CE-PE → uplinks Internet → uplinks internacionais → serviço`.

## 4.3 Tabela completa dos enlaces `/30` do bloco `142.107.192.0/24`

| Sub-rede | Enlace | Lado A (IP) | Lado B (IP) | Finalidade |
| :--- | :--- | :--- | :--- | :--- |
| `142.107.192.0/30` | **C1** Lapa ↔ Perdizes | CE-LAPA-01 `.1` | CE-PER-01 `.2` | Malha MAN |
| `142.107.192.4/30` | **C2** Lapa ↔ Vila Mariana | CE-LAPA-02 `.5` | CE-VM-01 `.6` | Malha MAN |
| `142.107.192.8/30` | **C3** Perdizes ↔ Vila Mariana | CE-PER-01 `.9` | CE-VM-01 `.10` | Malha MAN |
| `142.107.192.12/30` | CE-LAPA-01 ↔ PE Operadora A | `.13` | `.14` | eBGP L3VPN + trânsito |
| `142.107.192.16/30` | CE-LAPA-02 ↔ PE Operadora B | `.17` | `.18` | eBGP L3VPN + trânsito |
| `142.107.192.20/30` | CE-PER-01 ↔ PE | `.21` | `.22` | eBGP L3VPN |
| `142.107.192.24/30` | CE-VM-01 ↔ PE | `.25` | `.26` | eBGP L3VPN |
| `142.107.192.28/30` | Uplink Internet — Trânsito A (Lapa, 1 Gbps) | `.29` | `.30` | eBGP trânsito |
| `142.107.192.32/30` | Uplink Internet — Trânsito B (Lapa, 1 Gbps) | `.33` | `.34` | eBGP trânsito |
| `142.107.192.36/30` | Uplink Internet — contingência (Perdizes, 1 Gbps) | `.37` | `.38` | eBGP com prepend ×3 |
| `142.107.192.40/30` | **RTR-INTL-01 ↔ ANSP** (10 GbE, cabo sudeste) | `.41` | `.42` | **Caminho internacional A** |
| `142.107.192.44/30` | **RTR-INTL-01 ↔ RNP** (10 GbE, cabo nordeste) | `.45` | `.46` | **Caminho internacional B** |
| `142.107.192.48/30` | CE-LAPA-01 ↔ CE-LAPA-02 (interligação de borda) | `.49` | `.50` | iBGP, sincronismo, VRRP |
| `142.107.192.52/30` | CE-LAPA-01 ↔ RTR-INTL-01 | `.53` | `.54` | Trânsito interno para a Science DMZ |
| `142.107.192.56/30` | CE-LAPA-02 ↔ RTR-INTL-01 | `.57` | `.58` | Redundância do anterior |
| `142.107.192.60/30` – `142.107.192.252/30` | **Reserva** (48 circuitos `/30`) | — | — | 4º campus, novos EVCs, novos trânsitos |

**Ocupação:** 15 de 64 `/30` ⇒ **23%**. Folga de 77%, muito acima dos 20% de escalabilidade padrão do
projeto (**D-03**).

## 4.4 Loopbacks — `142.107.193.0/24` (`/32`)

Os loopbacks são o **identificador estável** de cada nó: origem das sessões iBGP e de gerência,
Router-ID do OSPF e do BGP, e endereço-alvo de monitoramento. Sobrevivem à queda de qualquer interface
física — é por isso que o plano de controle nunca deve se ancorar num IP de interface.

| Loopback `/32` | Nó | Papel | OSPF Router-ID | Área |
| :--- | :--- | :--- | :--- | :-: |
| **142.107.193.1** | **CE-LAPA-01** | Borda WAN primária | 142.107.193.1 | 0 |
| **142.107.193.2** | **CE-LAPA-02** | Borda WAN secundária | 142.107.193.2 | 0 |
| **142.107.193.3** | **CE-PER-01** | Borda WAN Perdizes | 142.107.193.3 | 0 |
| **142.107.193.4** | **CE-VM-01** | Borda WAN Vila Mariana | 142.107.193.4 | 0 |
| **142.107.193.5** | **RTR-INTL-01** | Borda internacional / Science DMZ | 142.107.193.5 | 0 |
| 142.107.193.10 | CORE-DC-01 | Core L3 (24p SFP+) | 142.107.193.10 | 0 |
| 142.107.193.11 | CORE-DC-02 | Core L3 (24p SFP+) | 142.107.193.11 | 0 |
| 142.107.193.20 | DIST-ADM-01 | Distribuição Administrativo | 142.107.193.20 | 1 |
| 142.107.193.21 | DIST-ACAD1-01 | Distribuição Acadêmico 1 | 142.107.193.21 | 2 |
| 142.107.193.22 | DIST-ACAD2-01 | Distribuição Acadêmico 2 | 142.107.193.22 | 3 (NSSA) |
| 142.107.193.23 | DIST-BIB-01 | Distribuição Biblioteca | 142.107.193.23 | 4 |
| 142.107.193.24 | SW-SPINE-01 / -02 (`.24`, `.25`) | Spine 40/100 GbE | — | 0 |
| 142.107.193.30 | CTRL-SDWAN (VNF) | Controlador SD-WAN | — | 0 |
| 142.107.193.31 / .32 | SDW-LAPA-01 / -02 | SD-WAN edge Lapa | — | 0 |
| 142.107.193.33 / .34 | SDW-PER-01 / SDW-VM-01 | SD-WAN edge remotos | — | 0 |
| 142.107.193.40 – .59 | Switches de acesso (20 unidades) | Gerência L3 | — | por área |
| 142.107.193.100 – .254 | **Reserva** | | | |

**Convenção de blocos:** `.1–.9` borda WAN · `.10–.19` core e spine · `.20–.39` distribuição e overlay ·
`.40–.99` acesso · `.100+` reserva. A faixa diz o papel do nó — legível num `traceroute` sem consultar
inventário.

**Anúncio:** os loopbacks são propagados **apenas por OSPF interno**; **nunca** são anunciados por eBGP
para as operadoras. Expor endereços de gerência na tabela global seria superfície de ataque
desnecessária (ver Bloco B).

## 4.5 Resumo de agregação anunciada

| Prefixo | Origem | Anunciado em |
| :--- | :--- | :--- |
| `142.107.0.0/16` | Agregado institucional | Trânsitos A e B (Lapa) e contingência (Perdizes) |
| `142.107.0.0/18` | Campus Lapa | *more-specific* preferencial pelo Trânsito A (engenharia de tráfego) |
| `142.107.64.0/18` | Campus Perdizes | *more-specific* preferencial pelo circuito de Perdizes |
| `142.107.128.0/18` | Campus Vila Mariana | via Lapa |
| `142.107.195.0/24` + prefixos dos labs | Science DMZ e Labs 02/03 | **Somente** ANSP/RNP — nunca nos trânsitos comerciais |

---

# 5. (5e) Endereçamento do acesso à rede WAN/MAN

## 5.1 Bloco público e ASN próprio

| Item | Definição | Norma / justificativa |
| :--- | :--- | :--- |
| **Bloco IPv4** | **`142.107.0.0/16`** — bloco **público, agregável, próprio (PI)** da universidade | **R-02**. Sendo PI, é mantido em qualquer operadora: o *failover* não exige renumeração |
| **Bloco IPv6** | **`20a1:db8::/32`** | **R-02** |
| **ASN** | **ASN público de 32 bits designado pelo NIC.br / LACNIC** — referenciado no projeto como `AS-EEC` | **RFC 1930** §7: *multi-homing* com dois provedores **exige** ASN próprio. O número específico é atribuído no registro, não escolhido pelo projeto |
| **Objetos de roteamento** | `aut-num`, `route`/`route6` e **RPKI ROA** publicados para os dois blocos | Sem ROA válido, redes com validação de origem (Internet2 e GÉANT inclusive) **descartam** os anúncios — o caminho dos Labs 02 e 03 simplesmente não existiria |
| **IRR** | Objetos `as-set` e `route-set` registrados | Operadoras constroem filtros de entrada a partir do IRR |

**Por que o multi-homing é requisito e não luxo:** com um único trânsito, a rede depende do ASN do
provedor e uma falha derruba a Internet **e** o *fallback* de acesso internacional dos labs. O Lab 03
exige explicitamente *"multi-homing com múltiplos provedores de trânsito"* — que só é implementável com
ASN e bloco próprios.

## 5.2 Política de anúncio BGP

| Direção | Política |
| :--- | :--- |
| **Saída** para trânsitos comerciais | `142.107.0.0/16` (agregado) + `/18` por campus para engenharia de tráfego. `no-export` **não** é usado. **Filtro travado** por *prefix-list*: nada além dos blocos próprios sai |
| **Saída** para ANSP/RNP | **Apenas** `142.107.195.0/24` (Science DMZ), `142.107.18.0/26` (Lab 02), `142.107.19.0/24` (Lab 03), `142.107.33.0/26` (HPC) e os `/56` IPv6 do Acadêmico 2 |
| **Entrada** dos trânsitos | *Default* + tabela filtrada; `maximum-prefix` com *restart*; validação **RPKI** (`invalid` = rejeitado) |
| **Entrada** de ANSP/RNP | **Somente** rotas de P&D (Internet2, GÉANT, RedCLARA). **Sem rota default** — impede que o tráfego geral do campus vaze para a rede acadêmica, o que violaria a política de uso aceitável da RNP |
| Comunidades | *Communities* por campus e por classe de tráfego, para *blackhole* sob demanda (RTBH, RFC 5635) em ataque DDoS |

## 5.3 NAT / PAT — onde se aplica e, principalmente, onde **não** se aplica

O `142.107.0.0/16` é bloco **público**: tecnicamente, nenhuma estação precisaria de NAT. A tradução é
aplicada **seletivamente**, como controle de exposição — e **é deliberadamente ausente** onde o
desempenho manda.

### 5.3.1 Onde há NAT/PAT (source NAT)

| Origem | Tratamento | Motivo |
| :--- | :--- | :--- |
| Wi-Fi de alunos (301), visitantes (302), baias da biblioteca (41) | **PAT** (*overload*) para pool dedicado | Milhares de dispositivos BYOD sem necessidade de alcançabilidade entrante; oculta a topologia interna e reduz a superfície exposta |
| IoT do campus (310) e IoT do Lab 04 (130) | **PAT**, saída restrita a destinos de nuvem autorizados | Dispositivos de baixa capacidade, frequentemente sem *patch* — nunca devem ser endereçáveis desde a Internet |
| VLANs administrativas e de aula (10, 20, 21, 22, 30, 31, 40) | **PAT** | Tráfego cliente-servidor; sem serviço publicado |
| Servidores institucionais publicados (VLANs 200, 201) | **NAT estático 1:1** para endereço da DMZ | Publicação controlada com IP fixo (registro DNS estável) |
| **IPv6 → destinos IPv4** (Acadêmico 2) | **NAT64/DNS64**, prefixo `64:ff9b::/96`, pool `142.107.36.0/24` | Congelado no contrato §6; **R-03** |

**Pool PAT:** `142.107.196.0/24`, **alocação explícita do contrato §5** (infraestrutura comum), com a
reserva passando a ser `142.107.197.0/24` a `142.107.199.0/24`. Dimensionamento: 254 endereços × ~64.000 portas ⇒ **> 16 milhões de sessões
concorrentes**, contra ~1.579 usuários × 200 sessões ≈ **316 mil** — folga de 50×.

### 5.3.2 Onde **não** há NAT — e por quê

| Segmento | Tratamento | Justificativa técnica |
| :--- | :--- | :--- |
| **Science DMZ** (`142.107.195.0/24`) | **Endereçamento público direto, sem NAT** | NAT é **stateful por definição**: mantém tabela de sessão no caminho de dados. É exatamente o que a **R-04** proíbe para os labs de baixo atraso, e o que o modelo Science DMZ elimina. Além disso, a tabela de estado é o gargalo real de fluxos de alto BDP (200 MB em voo) |
| **Lab 02 — climático** (`142.107.18.0/26`, `142.107.33.0/26`) | Sem NAT | GridFTP/Globus com 16 fluxos paralelos e canal de controle separado degradam com NAT; as ACLs dos parceiros internacionais são escritas contra IPs de origem estáveis |
| **Lab 03 — telemedicina** (`142.107.19.0/24`) | Sem NAT | Cada tradução acrescenta latência e estado. O orçamento tem **15,8 ms de margem** (§1.5) — nada pode ser gasto em NAT. A duplicação 1+1 (§1.6) também exige que os dois caminhos apresentem o **mesmo IP de origem** para que o receptor case as cópias |
| **Acadêmico 2 IPv6 nativo** (`20a1:db8:0:0200::/56`) | Sem NAT66, **jamais** | IPv6 fim-a-fim é a razão de o prédio ser IPv6 nativo (**R-03**). NAT66 destruiria o benefício |

> **Este contraste é a resposta forte à pergunta "onde vocês fizeram NAT?".** O projeto usa NAT como
> ferramenta de **contenção de exposição** para a Classe 4, e o **proíbe** nas Classes 1, 2 e 3, onde ele
> custaria latência, estado e transparência fim-a-fim. É a mesma lógica que sustenta a arquitetura de
> segurança do Bloco B.

## 5.4 DMZ institucional — `142.107.194.0/24`

Serviços publicados na Internet comercial, atrás do **NGFW (VNF)** e do **WAF**:

| Sub-rede | Serviço | Publicação | Classe DiffServ |
| :--- | :--- | :--- | :-: |
| `142.107.194.0/28` | **Web institucional** (reverse proxy + WAF) | 80/443 TCP | 4 (AF11) |
| `142.107.194.16/28` | **E-mail** (MTA de borda, MX, antispam) | 25/587/993 | 4 (AF11) |
| `142.107.194.32/28` | **DNS autoritativo externo** (2 nós anycast interno) | 53 UDP/TCP, DNSSEC | 4 (AF11) |
| `142.107.194.48/28` | **FTP / SFTP institucional** | 22/990 | 4 (AF11) |
| `142.107.194.64/28` | **Concentrador VPN** (acesso remoto de docentes e pesquisadores) | IKEv2/443 | 3 (AF21) |
| `142.107.194.80/28` | **Portal de visitantes / captive portal** e federação **eduroam / CAFe** (RADIUS) | 443, RADIUS/RadSec | 4 (AF11) |
| `142.107.194.96/28` | **Proxy reverso de aplicações acadêmicas** (SSO/SAML) | 443 | 4 (AF11) |
| `142.107.194.112/28` – `.240/28` | **Reserva** (9 blocos) | | |

**Regra estrutural:** a DMZ é o **único** segmento com alcançabilidade entrante desde a Internet
comercial. Todo tráfego entrante que não termine em `142.107.194.0/24` é descartado na borda por ACL de
entrada — inclusive antes de chegar ao NGFW, para não gastar sessão de firewall com varredura.

## 5.5 Science DMZ — `142.107.195.0/24`

Segmento de **baixo atraso**, sem firewall stateful (**R-04**), alcançável **apenas** pelo caminho
internacional acadêmico:

| Sub-rede | Elemento | Função | Classe |
| :--- | :--- | :--- | :-: |
| `142.107.195.0/27` | **DTN — Data Transfer Nodes** (Lab 02) | GridFTP/Globus, TCP com *buffer* dimensionado ao BDP de 200 MB, sem estado intermediário | **3** (AF31) |
| `142.107.195.32/27` | **Gateway de teleoperação** (Lab 03) | Terminação do fluxo háptico e do vídeo 4K, duplicação 1+1, carimbo de tempo de alta precisão | **1** (EF) e **2** (AF41) |
| `142.107.195.64/28` | **perfSONAR** | OWAMP/TWAMP contínuo com os pares internacionais — comprovação do orçamento de 80 ms | Gerência (CS6) |
| `142.107.195.80/28` | **Sensor IDS passivo (out-of-band)** | Recebe o espelhamento do RTR-INTL-01; **não está no caminho de dados** | Gerência (CS6) |
| `142.107.195.96/28` | Serviços de apoio (Globus endpoint, catálogo de dados, chaves) | | 3 (AF21) |
| `142.107.195.112/28` – `.240/28` | Reserva para novos labs com colaboração internacional | | |

**Controles compensatórios** (detalhados no Bloco B): ACL **sem estado** em TCAM no RTR-INTL-01, com
*allow-list* explícita de pares internacionais (prefixo de origem + porta); IDS passivo por espelhamento;
segurança no *host* (hardening, EDR); autenticação forte no *endpoint* (certificado + MFA). **O firewall
não é removido — é substituído por uma pilha de controles que não introduz estado no caminho de dados.**

## 5.6 IPv6 na borda — como o Acadêmico 2 alcança os parceiros internacionais

**Cadeia completa, fim-a-fim, sem tradução:**

```
Estação do Lab 02 (20a1:db8:0:0205::/64, DHCPv6 stateful)
   → SVI do switch de distribuição do Acadêmico 2 (OSPFv3, área 3 NSSA)
   → LAG 2×10G até o core do Data Center (contrato §3)
   → RTR-INTL-01 (VRF SCIENCE)
   → eBGP IPv6 com ANSP/RNP, anunciando 20a1:db8:0:0200::/56
   → Internet2 / GÉANT
   → parceiro internacional (IPv6 nativo)
```

| Item | Definição |
| :--- | :--- |
| Prefixo anunciado | **`20a1:db8:0:0200::/56`** (Acadêmico 2) + `20a1:db8:0:0400::/56` (Data Center, *dual-stack*) via BGP IPv6 na ANSP/RNP |
| Agregado global | **`20a1:db8::/32`** anunciado nos trânsitos comerciais |
| Tradução | **Nenhuma.** Sem NAT66. O caminho é IPv6 puro do instrumento até o parceiro |
| Destinos IPv4-only | **NAT64/DNS64** com prefixo `64:ff9b::/96` (RFC 6052) e pool `142.107.36.0/24` — congelado no contrato §6. **Fica fora do caminho de dados do Science DMZ**: é usado pelo tráfego geral do prédio, não pelas transferências científicas |
| Atribuição | **DHCPv6 *stateful*** nas VLANs de laboratório e de servidor — endereçamento determinístico, indispensável para as ACLs sem estado do Science DMZ e para a telemetria. SLAAC + RDNSS nas VLANs de usuário (contrato §6) |
| Segurança de vizinhança | **RA Guard**, **DHCPv6 Guard** e **ND inspection** nos switches de acesso |

**Enlaces WAN em IPv6 — bloco `20a1:db8:ffff::/48` (congelado):**

| Prefixo | Enlace | Lado A | Lado B |
| :--- | :--- | :--- | :--- |
| `20a1:db8:ffff:1::/127` | **C1** Lapa ↔ Perdizes | `…:1::` | `…:1::1` |
| `20a1:db8:ffff:2::/127` | **C2** Lapa ↔ Vila Mariana | `…:2::` | `…:2::1` |
| `20a1:db8:ffff:3::/127` | **C3** Perdizes ↔ Vila Mariana | `…:3::` | `…:3::1` |
| `20a1:db8:ffff:10::/127` | RTR-INTL-01 ↔ ANSP | `…:10::` | `…:10::1` |
| `20a1:db8:ffff:11::/127` | RTR-INTL-01 ↔ RNP | `…:11::` | `…:11::1` |
| `20a1:db8:ffff:12::/127` | CE-LAPA-01 ↔ Trânsito A | `…:12::` | `…:12::1` |
| `20a1:db8:ffff:13::/127` | CE-LAPA-02 ↔ Trânsito B | `…:13::` | `…:13::1` |
| `20a1:db8:ffff:ffff::1/128` … `::5/128` | **Loopbacks IPv6** de CE-LAPA-01/02, CE-PER-01, CE-VM-01, RTR-INTL-01 | | |

**Por que `/127` e não `/64` nos enlaces:** a **RFC 6164** recomenda `/127` em enlaces ponto-a-ponto
entre roteadores, porque um `/64` em enlace PtP é vulnerável ao **ataque de exaustão de cache de
vizinhança (NDP exhaustion)** — o atacante varre o `/64` e enche a tabela ND do roteador, derrubando o
plano de controle. Em segmentos de host, o `/64` permanece obrigatório (contrato §6: "todo segmento
final é `/64`, sem exceção").

---

# 6. (5f) Especificação dos equipamentos de rede WAN

## 6.1 Requisitos técnicos obrigatórios

| # | Requisito | Origem | Consequência de projeto |
| :-: | :--- | :--- | :--- |
| 1 | **Encaminhamento em hardware** (ASIC/NPU), sem CPU no caminho de dados | **Lab 03** (`04-labs-e-qos.md` §3: *hardware-based packet forwarding*) | Roteador baseado em software (CPU) tem jitter de dezenas a centenas de µs por variação de carga — inaceitável contra o requisito de **jitter < 1 ms** do háptico |
| 2 | **LLQ em hardware** | **Lab 03** (explícito) | O escalonador de prioridade estrita precisa estar no ASIC, não em fila de software |
| 3 | **HQoS de dois níveis** (*shaper* pai + política filha) | §3.7 | Sem HQoS, o *shaping* ao CIR e a repartição por classe não coexistem |
| 4 | **IPsec acelerado em hardware** | Contrato §7 (Segurança: IPsec nos enlaces WAN) | Cifra em software acrescentaria milissegundos ao orçamento de 80 ms |
| 5 | **MPLS, BGP-4 (+ 32-bit ASN), OSPFv2/v3, BFD, VRF** | §2.5 | Base do L3VPN e do multi-homing |
| 6 | **TCAM ampla para ACL sem estado** | **R-04** / Science DMZ | A ACL substitui o firewall; precisa caber em hardware, sem *punt* para CPU |
| 7 | **Espelhamento de porta (SPAN/ERSPAN) a taxa de linha** | **R-04** | Alimenta o IDS passivo *out-of-band* sem entrar no caminho de dados |
| 8 | **Fontes e ventilação redundantes, hot-swap** | SLA 99,99% da Classe 1 | — |
| 9 | **API/NETCONF-YANG e streaming telemetry** | Modus-operandi (Etapa 7) | Automação e SIEM |

## 6.2 Tabela de especificação — equipamentos de rede WAN

| ID | Equipamento | Porte / classe | Local | Interfaces (quantidade e tipo) | Função |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CE-LAPA-01** | **Roteador de borda WAN** | Roteador de serviço com **NPU/ASIC**, ≥ 30 Mpps, HQoS e **LLQ em hardware**, IPsec ≥ 10 Gbps em hardware, MPLS/BGP/OSPF/BFD/VRF, fontes redundantes | Data Center Lapa, rack de borda A | **4 × 10 GbE SFP+** (2 → CORE-DC-01; 1 → NTU-LAPA-A; 1 → RTR-INTL-01) · **4 × 1 GbE SFP** (trânsito A e reserva) · **1 × RJ45** console · **1 × RJ45** gerência OOB | Terminação do EVC C1 e do trânsito A; eBGP com PE e com trânsito; **HQoS de saída** (§3.7); IPsec dos túneis intercampi; remarcação DSCP→EXP |
| **CE-LAPA-02** | **Roteador de borda WAN** (idêntico) | idem | Data Center Lapa, **rack de borda B**, PDU distinta | **4 × 10 GbE SFP+** (2 → CORE-DC-02; 1 → NTU-LAPA-B; 1 → RTR-INTL-01) · **4 × 1 GbE SFP** · 2 × RJ45 | Terminação do EVC C2 e do trânsito B; par ativo/ativo com CE-LAPA-01 (iBGP + VRRP) |
| **RTR-INTL-01** | **Roteador de borda internacional / Science DMZ** | Mesmo ASIC dos CEs, **TCAM ≥ 64k ACEs**, ERSPAN a taxa de linha, *buffers* profundos para fluxos de alto BDP | Data Center Lapa, rack de borda A | **2 × 10 GbE SFP+ LR** (→ NTU-ANSP-A e NTU-RNP-B) · **2 × 10 GbE SFP+** (→ Science DMZ) · **1 × 10 GbE SFP+** (espelhamento → sensor IDS) · **2 × 10 GbE SFP+** (→ CE-LAPA-01/02) · 2 × RJ45 | **Caminho de baixo atraso dos Labs 02 e 03**; eBGP com ANSP e RNP; **ACL sem estado em hardware** (R-04); espelhamento para IDS passivo; VRF `SCIENCE` isolada |
| **CE-PER-01** | Roteador de borda WAN de campus | ASIC, LLQ em hardware, MPLS/BGP/OSPF/BFD, IPsec em hardware | Sala técnica, Perdizes | **2 × 10 GbE SFP+** (→ NTU-PER-A e NTU-PER-B) · **4 × 1 GbE SFP** (rede local + trânsito de contingência) · 2 × RJ45 | Terminação dos EVCs C1 e C3; saída Internet de contingência (prepend ×3) |
| **CE-VM-01** | Roteador de borda WAN de campus | idem | Sala técnica, Vila Mariana | **2 × 10 GbE SFP+** (→ NTU-VM-A e NTU-VM-B) · **4 × 1 GbE SFP** · 2 × RJ45 | Terminação dos EVCs C2 e C3 |
| **NTU-LAPA-A/B**, **NTU-PER-A/B**, **NTU-VM-A/B** | **NTU / CPE óptico da concessionária** (*Network Interface Device*) | Demarcação **MEF**, com **802.1ag (CFM)** e **Y.1731** (medição de atraso e perda) | Sala de entrada de cada campus, em UPS | **1 × 10GBASE-LR** (lado rede, fibra da operadora) · **1 × 10 GbE SFP+** (lado cliente, → CE) | **Ponto de demarcação contratual**; medição e comprovação do SLA por classe (§3.8); *loopback* remoto para teste |
| **NTU-ANSP-A**, **NTU-RNP-B** | NTU óptica do PoP acadêmico | idem, 10 GbE | Data Center Lapa | **1 × 10GBASE-LR** (rede) · **1 × 10 GbE SFP+** (cliente) | Demarcação dos dois circuitos internacionais, em **cabos submarinos distintos** (§1.6) |
| **SDW-LAPA-01 / -02** | **Dispositivo SD-WAN de borda** | *Appliance* x86 com NIC 10 G, IPsec ≥ 5 Gbps, *probing* ativo a cada 100 ms, FEC e **duplicação de pacote** | Data Center Lapa, racks A e B | **2 × 10 GbE SFP+** · **2 × 1 GbE RJ45** · 1 × RJ45 gerência | Overlay sobre os EVCs; seleção de caminho por classe (§2.5.3); **duplicação 1+1 da Classe 1**; cifra fim-a-fim |
| **SDW-PER-01**, **SDW-VM-01** | SD-WAN de borda (porte menor) | IPsec ≥ 2 Gbps | Perdizes e Vila Mariana | **2 × 1 GbE RJ45** · 2 × 1 GbE SFP · 1 × RJ45 gerência | idem, nos campi remotos |
| **CTRL-SDWAN** | **Controlador / orquestrador SD-WAN** | **VNF** sobre o NFVi do Data Center (**R-06**) | Data Center Lapa (virtual) | Interfaces virtuais (vNIC 10 G) | Políticas de caminho por aplicação, distribuição de chaves do overlay, telemetria de SLA. **É VNF porque não está no caminho de dados** — a queda do controlador não interrompe o encaminhamento |
| **DTN-01 / DTN-02** | **Data Transfer Node** (Lab 02) | Servidor *bare-metal* (não virtualizado), NVMe, **TCP com *buffer* dimensionado ao BDP de 200 MB** | Science DMZ | **2 × 10 GbE SFP+** (LACP) | Endpoint Globus/GridFTP das campanhas internacionais. *Bare-metal* porque a virtualização acrescenta jitter de vSwitch incompatível com fluxos de 10 G e RTT longo |
| **PERFSONAR-01** | Nó de medição ativa | VM ou servidor dedicado, relógio disciplinado por GNSS/PTP | Science DMZ | **1 × 10 GbE SFP+** | OWAMP/TWAMP contínuo com os pares internacionais — **prova** o orçamento de 80 ms (§1.5) |
| **CORE-DC-01 / -02** | Switch de core L3 (**já inventariado**, contrato §2) | **24p SFP+ L3**, VRRP + OSPF, política DiffServ | Data Center Lapa | 24 × SFP+ cada | Ponto de conexão dos CEs à LAN. **Os CEs conectam-se diretamente ao core** — não foi adicionado switch de borda WAN, preservando a contagem congelada de **31 switches** e a restrição **R-01** |

## 6.3 Justificativas de especificação que serão perguntadas

| Pergunta provável | Resposta |
| :--- | :--- |
| **"Por que ASIC e não um roteador x86 com DPDK?"** | O requisito não é vazão, é **determinismo**. Um roteador em software entrega vazão comparável, mas o jitter varia com carga de CPU, interrupções e escalonamento do SO. O háptico exige **jitter < 1 ms** e **perda 0% absoluta**. ASIC dá tempo de trânsito constante por construção. |
| **"Por que o controlador SD-WAN é VNF e os *edges* não?"** | Separação entre plano de controle e plano de dados. O controlador **decide**; se ele cair, os *edges* continuam encaminhando pela última política. O plano de dados nunca pode depender de um hipervisor compartilhado. Atende **R-06** sem comprometer QoS. |
| **"Por que não usar um firewall como roteador de borda?"** | **R-04**. O firewall é *stateful* e estaria no caminho de dados dos labs. A borda internacional é um **roteador com ACL sem estado**; o NGFW (VNF) fica no caminho do tráfego administrativo e acadêmico comum, que não tem restrição de latência. |
| **"Por que o DTN é físico se o Data Center é virtualizado (R-06)?"** | R-06 exige virtualização para **otimizar recursos** — o que se aplica aos 14 servidores institucionais e ao *edge cloud*. O DTN é um caso de exceção justificado: a 10 Gbps com RTT de 160 ms, o jitter do vSwitch e o *steal time* do hipervisor provocam perda que colapsa a janela do TCP (§2.4.5). É exceção documentada, não desvio. |
| **"Onde estão os equipamentos da operadora e o que é nosso?"** | A **NTU** é da concessionária e marca o ponto de demarcação contratual (**R-05**). Do NTU para dentro (CE, SD-WAN, core) é da universidade. O SLA por classe (§3.8) é medido **na NTU**, com Y.1731 — é o único ponto em que a medição vale contratualmente. |
| **"Quantas portas por equipamento?"** (R-08) | Cada linha da tabela §6.2 traz a quantidade e o tipo de interface. Total de portas WAN da Lapa: **19 × 10 GbE SFP+** e **8 × 1 GbE SFP** nos três roteadores de borda. |

## 6.4 Resumo quantitativo dos equipamentos WAN

| Categoria | Lapa | Perdizes | Vila Mariana | Total |
| :--- | ---: | ---: | ---: | ---: |
| Roteadores de borda WAN (CE) | 2 | 1 | 1 | **4** |
| Roteador de borda internacional / Science DMZ | 1 | — | — | **1** |
| NTU / CPE da concessionária | 4 | 2 | 2 | **8** |
| SD-WAN edge (*appliance*) | 2 | 1 | 1 | **4** |
| Controlador SD-WAN (**VNF**) | 1 | — | — | **1** |
| DTN (*bare-metal*, Science DMZ) | 2 | — | — | **2** |
| Nó perfSONAR | 1 | — | — | **1** |

---

# 7. Matriz de rastreabilidade — requisito → decisão

| Requisito / restrição | Origem | Onde é atendido |
| :--- | :--- | :--- |
| Interconexão dos 3 campi por concessionária | **R-05** / premissa 1d | §2.2 (EVPL + L3VPN), §2.3 (alternativas descartadas), §6.2 (NTU) |
| Endereçamento apenas em `142.107.0.0/16` e `20a1:db8::/32` | **R-02** | §4 (todos os `/30` e `/32`), §5.6 (IPv6) |
| Labs de baixo atraso sem firewall tradicional | **R-04** | §1.5 (VRF SCIENCE), §5.3.2 (sem NAT), §5.5 (Science DMZ), §6.1 req. 6 e 7 |
| Colaboração internacional em ≥ 2 labs | **R-09** | §1.5 (Labs 02 e 03), §2.4.5 (banda), §5.2 (anúncio BGP), §5.6 (IPv6) |
| Apenas IPv6 no Acadêmico 2 | **R-03** | §5.6 (cadeia IPv6 fim-a-fim + NAT64/DNS64) |
| Data Center virtualizado | **R-06** | §6.2 (controlador SD-WAN como VNF), §6.3 (exceção justificada do DTN) |
| Tecnologias e velocidades indicadas | **R-08** | §2.4 (bandas), §6.2 (interfaces e portas) |
| Vídeo cirúrgico 25–50 Mbps, < 100 ms, jitter < 2 ms, perda < 0,1% | Lab 03 | §1.5 (orçamento), §2.4.5, §3.2 (AF41), §3.8 (SLA) |
| Háptico < 80 ms internacional, jitter < 1 ms, perda 0% | Lab 03 | §1.5, §1.6 (1+1 *hitless*), §3.2 (EF), §3.5 (*policer*) |
| Transferência internacional até 100 Mbps, perda zero | Lab 02 | §2.4.5 (BDP e *over-provisioning*), §5.5 (DTN), §3.2 (AF31) |
| Alertas V2X < 10 ms, perda 0% | Lab 04 | §3.2 (EF, VLAN 131), §3.5 (*policer* por VLAN) |
| PTP e controle SDN < 5 ms, jitter < 500 µs | Lab 01 | §3.2 (EF, VLAN 101), §3.4 (confiança condicionada a 802.1X) |
| *Multi-homing* com cabos submarinos distintos | Lab 03 | §1.6 |
| Encaminhamento em hardware e LLQ | Lab 03 | §6.1 (req. 1 e 2), §6.2, §6.3 |
| Parametrização DiffServ | Enunciado 5c | **§3 inteira** |

---

# 8. Ressalvas para revisão

> Nenhum valor congelado foi alterado por este documento. Os itens marcados com ✅ foram **resolvidos
> na atualização do contrato de 13/08** e o texto acima já reflete os novos valores. Para as demais
> divergências, caso alguma seja acatada, o procedimento continua sendo **alterar
> `08-parametros-congelados.md` primeiro** e registrar como `D-nn` em `06-decisoes-e-premissas.md`.

| # | Ressalva | Impacto | Recomendação |
| :-: | :--- | :--- | :--- |
| **1** | ✅ **RESOLVIDO no contrato em 13/08.** A soma das bandas DiffServ dava **102%** (5 + 30 + 40 + 25 + 2), e reservas explícitas acima de 100% são rejeitadas por qualquer `policy-map`. | — | A **Classe 3 passou de 40% para 38%** e a tabela agora fecha em **exatamente 100%** (5 + 30 + 38 + 25 + 2). Não há mais nada a reconciliar — ver **§3.3**. |
| **2** | ✅ **RESOLVIDO no contrato em 13/08.** O inventário listava **"1 roteador de borda"**, enquanto o §7 exige *multi-homing* com dois trânsitos comerciais, dois circuitos internacionais em cabos submarinos distintos e três EVCs — um roteador único era, ele próprio, o ponto único de falha que a malha em triângulo foi escolhida para eliminar. | — | O contrato passou de **1 para 3 roteadores de borda** na Lapa: **CE-LAPA-01** e **CE-LAPA-02** redundantes (malha MAN e trânsito comercial) e **RTR-INTL-01** dedicado ao caminho internacional, como já descrito em §6.2. A contagem de **31 switches** e a **R-01** permanecem intactas — roteadores não são switches. |
| **3** | ✅ **RESOLVIDO no contrato em 13/08.** O contrato §5 não definia bloco para tradução de origem (definia apenas o pool **NAT64** `142.107.36.0/24`), embora o item 5e do enunciado exija NAT/PAT. | — | O **pool PAT `142.107.196.0/24`** passou a ser alocação explícita do contrato §5; a reserva de infraestrutura comum ficou em `142.107.197.0/24` – `142.107.199.0/24` (§4.1, §5.3.1). |
| **4** | **"10 Gbps dedicados via RNP/ANSP"** — o multi-homing com cabos submarinos distintos (mesma §7) exige **dois** circuitos. | Baixo — questão de redação. | Lido como **10 GbE por caminho, em dois circuitos** (ANSP e RNP), totalizando 2 × 10 GbE (§1.5, §6.2). Alternativa: 2 × 5 Gbps, mas não há entrega comercial de 5 GbE nos PoPs acadêmicos. |
| **5** | **"Internet 2 Gbps centralizados na Lapa" + "BGP multi-homed"** — um único circuito de 2 Gbps não é multi-homed. | Baixo. | Lido como **2 × 1 Gbps de operadoras distintas**, somando os 2 Gbps congelados (§1.4). Preserva o número e realiza o multi-homing. |
| **6** | **"Comutação em nanossegundos"** (Lab 03, `04-labs-e-qos.md` §3) é inatingível por qualquer protocolo de roteamento; o piso realista é **BFD ~150 ms**. | Médio — a professora pode cobrar. | Resolvido **sem alterar o requisito**: a Classe 1 usa **duplicação 1+1 *hitless*** (§1.6), que entrega **0 ms percebido** e nenhuma perda de pacote. É a leitura defensável de "comutação instantânea" e um forte candidato a ponto de inovação da Etapa 7. |
| **7** | **"Perda zero" na WAN internacional** (Labs 02 e 03) não é contratável como perda de pacote — nenhuma operadora assina 0,000%. | Baixo. | Traduzido em duas garantias distintas: **perda ≤ 0,001% no SLA da Classe 1** (§3.8) + **integridade fim-a-fim** por *checksum* e retransmissão do GridFTP/Globus, e **FEC/ARQ** no SRT do Lab 03. "Perda zero" é requisito de **integridade de dado entregue**, não de pacote no fio. |
| **8** | **Requisito de "< 1 ms" do Lab 02** (`04` §2) refere-se ao caminho **Lab ↔ Data Center**, que é LAN (110 m, 2 × 10 G em LAG), **não** WAN. | Nenhum — apenas evita leitura equivocada. | Registrado para que ninguém tente aplicar "< 1 ms" ao circuito internacional, onde a propagação sozinha custa ~52 ms. O requisito WAN do Lab 02 é o de **transferência** (< 15 s preferido / < 60 s aceitável), atendido em §2.4.5. |
| **9** | **Números de ASN e de sistemas submarinos** são designados por terceiros (NIC.br/LACNIC e consórcios de cabo). | Nenhum. | O documento referencia o ASN como **`AS-EEC`** e os cabos por **região de ancoragem (Sudeste / Nordeste)**, sem inventar identificadores. Se a equipe quiser nomes concretos nos slides, escolher sistemas reais com ancoragens comprovadamente distintas. |

---

## 9. Insumos gerados para as próximas etapas

| Artefato | Destino |
| :--- | :--- |
| Topologia em triângulo + caminho internacional duplo | `diagramas/topologia-man-wan.svg` (**slide 8**) |
| Tabela DiffServ expandida (§3.2) e HQoS (§3.7) | **Slide 8** — item cobrado nominalmente |
| Orçamento de atraso de 64,2 ms (§1.5) | **Slide 8** — o número que ganha a defesa do Lab 03 |
| Duplicação 1+1 *hitless* (§1.6) | **Etapa 7 — ponto de inovação** |
| Science DMZ e ausência de NAT no caminho crítico (§5.3.2, §5.5) | **Bloco B** (`06b-solucao-seguranca.md`) e **slide 9** |
| VRF `SCIENCE` isolada da `CORPORATE` (§1.5) | **Bloco B** |
| SLA por classe com Y.1731 (§3.8) | **Etapa 7 — modus-operandi** (NOC e gestão de contrato) |
