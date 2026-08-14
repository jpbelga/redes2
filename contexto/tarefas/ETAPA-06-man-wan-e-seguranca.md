# ETAPA 6 — Projeto Físico-Lógico da Rede MAN/WAN + Solução de Segurança

> **Prazo original:** 28/07/2026 · **Estado:** ❌ pendente
> **Cobre as partes 5 (a–f) e 6 (a–c) do enunciado.**
> **Vira os Slides 8 e 9** da apresentação final ("projeto lógico da rede Man/wan" e "solução de segurança").
>
> **Contexto obrigatório:** `01-enunciado-oficial.md` §2, `04-labs-e-qos.md` §5, `06-decisoes-e-premissas.md`, e o resultado da Etapa 5 (endereçamento e classes já definidos).

---

## Entregável

Dois blocos num documento `06-projeto-man-wan-seguranca.md`:
**A)** topologia WAN/MAN entre os 3 campi + conectividade internacional + DiffServ + endereçamento + equipamentos;
**B)** política, serviços e equipamentos de segurança.

---

# BLOCO A — MAN/WAN

## T6.1 — Topologia conectando os 3 campi (parte 5a)

Os campi: **Lapa (EEC — novo)**, **Perdizes (Administração e Economia)**, **Vila Mariana (Artes e Design)**.

- [ ] Escolher e justificar a topologia: **malha completa** (3 enlaces, cada campus fala com os outros dois) vs. **estrela com hub na Lapa** (o novo Data Center centraliza) vs. **anel**.
  - Recomendação de partida: **triângulo em malha** — com 3 sites, a malha completa custa apenas 3 enlaces e elimina ponto único de falha; alinha-se ao requisito de **failover** do Lab 03.
- [ ] Definir onde ficam os **roteadores de borda (CE)** de cada campus.
- [ ] Definir a **saída para a Internet**: centralizada na Lapa (Data Center) ou distribuída? Justificar.
- [ ] **Conectividade internacional** (R-09, labs 02 e 03): enlace via rede acadêmica — **RNP / ANSP → Internet2 (EUA) / GÉANT (Europa)**, já citado no Lab 03. Desenhar como caminho **separado** do trânsito comercial.
- [ ] **Multi-homing** para o Lab 03: múltiplos provedores de trânsito e **cabos submarinos distintos**, com comutação rápida (requisito de "sessão cirúrgica que nunca cai").
- [ ] Definir a redundância dos enlaces MAN (segundo circuito, operadora distinta, última milha diversa).

## T6.2 — Tecnologia de rede WAN/MAN (parte 5b)

**R-05:** deve usar **serviços de concessionárias de telecomunicações** — não é infraestrutura própria.

- [ ] Escolher e justificar. Candidatos:
  - **MPLS L3VPN** — QoS contratual fim-a-fim com SLA por classe; casa perfeitamente com a parametrização DiffServ (T6.3).
  - **Metro Ethernet / EVPL / E-LAN (Carrier Ethernet)** — L2 transparente entre campi, todos em São Paulo (é literalmente uma **MAN**).
  - **SD-WAN sobre dois provedores** — *path selection* dinâmico por aplicação; ponto de inovação, mas precisa de justificativa de QoS.
  - Recomendação de partida: **Metro Ethernet como transporte + MPLS L3VPN com SLA por classe**, e **SD-WAN overlay** como camada de resiliência (candidato a ponto de inovação da Etapa 7).
- [ ] Definir a **banda contratada por enlace**, dimensionada a partir do tráfego agregado das 4 classes (`04-labs-e-qos.md` §5) — em especial os 25–50 Mbps por câmera do vídeo cirúrgico e os até 100 Mbps das transferências internacionais do Lab 02.
- [ ] Definir o protocolo de roteamento: **BGP** com a operadora / **OSPF ou IS-IS** interno.

## T6.3 — ⭐ Parametrização DiffServ (parte 5c — item explicitamente cobrado)

Traduzir as **4 Classes de Serviço da EEC** (`04-labs-e-qos.md` §5) em **PHBs concretos**.

- [ ] Preencher a tabela:

| Classe EEC | Aplicações | PHB | DSCP (dec/bin) | CoS 802.1p | Fila / disciplina | Banda garantida | Descarte |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 — Crítica | Controle robótico, alertas V2X, PTP, controle SDN | **EF** | 46 / 101110 | 5 | **LLQ** (priority queue) | a definir (baixa, ~5%) | *tail drop* (nunca descarta) |
| 2 — Tempo Real | Vídeo cirúrgico 4K | **AF41** | 34 / 100010 | 4 | CBWFQ | a definir (~30%) | WRED |
| 3 — Dados em Lote | HPC climático, transferências internacionais, chaves QKD | **AF31 / AF21** | 26 / 18 | 3 / 2 | CBWFQ | a definir (~40%) | WRED |
| 4 — Serviços Gerais | Sensores IoT, dashboards, web | **BE (DF)** | 0 | 0 | banda residual | resto | WRED agressivo |

- [ ] Definir **onde a marcação acontece** (trust boundary): marcar na borda do acesso (switch do local técnico), confiar no core, **remarcar na saída para a operadora** conforme o contrato de SLA.
- [ ] Definir **policing** (limitar Classe 4 e o tráfego acadêmico) e **shaping** na saída WAN.
- [ ] ⚠️ Cuidado: **a Classe 1 é de baixa vazão** (até 2 Mbps) — a LLQ deve ter *policer* para não deixar o EF matar as outras filas.
- [ ] Verificar coerência com as marcações já usadas pelo Lab 01 (EF / AF41 / DF).

## T6.4 — Endereçamento IPv4 da WAN (parte 5d)

- [ ] Usar `142.107.0.0/16` (**R-02**) — **coordenar com o plano da Etapa 5**, que já parte o /16 por campus.
- [ ] Reservar blocos: **Lapa**, **Perdizes**, **Vila Mariana**, **enlaces WAN ponto-a-ponto** e **loopbacks**.
- [ ] Enlaces PtP: `/30` (ou `/31`) por circuito; loopbacks `/32` para o BGP/OSPF.
- [ ] Tabela: `Enlace | Campus A | Campus B | Sub-rede | IP lado A | IP lado B`.

## T6.5 — Endereçamento do acesso à rede WAN/MAN (parte 5e)

- [ ] Definir o endereçamento **público** para a saída Internet (bloco delegado pelo provedor / **ASN próprio** para BGP multi-homed).
- [ ] Definir **NAT/PAT** para os prédios IPv4 e o que é publicado (servidores institucionais: Web, Email, FTP).
- [ ] Definir o endereçamento IPv6 na borda e como o tráfego IPv6 nativo do Acadêmico 2 sai para os parceiros internacionais.
- [ ] Definir o endereçamento da **DMZ** e do **Science DMZ**.

## T6.6 — Especificação dos equipamentos WAN (parte 5f)

- [ ] Roteador de borda por campus: capacidade de encaminhamento, interfaces WAN, suporte a MPLS/BGP/DiffServ, redundância.
- [ ] **Requisito do Lab 03:** *hardware-based packet forwarding* e **LLQ** — precisa aparecer na especificação.
- [ ] Equipamento de terminação óptica da operadora (NTU/CPE), switch de borda, dispositivo SD-WAN (se adotado).
- [ ] Tabela: `Equipamento | Modelo/classe | Local | Interfaces | Função`.

---

# BLOCO B — SOLUÇÃO DE SEGURANÇA

> **R-04 é a tensão central desta parte:** há "grande preocupação com segurança", **mas** os labs de banda larga e baixo atraso **não podem passar por firewall tradicional**. A solução precisa resolver essa contradição explicitamente — é o que a professora vai perguntar.

## T6.7 — Política de Segurança da universidade (parte 6a)

Documento normativo, não lista de produtos.

- [ ] Escopo e abrangência (3 campi, alunos, professores, pesquisadores, administrativos, visitantes, parceiros internacionais).
- [ ] Princípios: **confidencialidade, integridade, disponibilidade**; menor privilégio; defesa em profundidade; segregação de redes.
- [ ] Política de **uso aceitável** da rede (alunos, visitantes, BYOD).
- [ ] Política de **senhas e autenticação** (MFA para acesso administrativo e remoto).
- [ ] Política de **acesso remoto e VPN** (professores, pesquisadores, parceiros internacionais).
- [ ] Política de **classificação e tratamento de dados** — dados de pesquisa, dados pessoais de 1.579 usuários (**LGPD**), e **dados de saúde do Lab 03** (sensibilidade máxima).
- [ ] Política de **backup e continuidade** / plano de recuperação de desastres.
- [ ] Política de **resposta a incidentes** (quem, quando, como escalar).
- [ ] **Exceção formal para os labs de baixo atraso** (R-04): registrar como *risco aceito com controles compensatórios*, não como ausência de controle.

## T6.8 — Serviços de Segurança (parte 6b)

- [ ] **Controle de acesso à rede:** 802.1X + RADIUS, NAC, perfilamento de dispositivo, VLAN dinâmica, *guest portal* para visitantes.
- [ ] **Segmentação:** as VLANs da Etapa 5 + ACLs inter-VLAN + microssegmentação no Data Center virtualizado.
- [ ] **Perímetro:** NGFW com inspeção profunda para o tráfego administrativo/acadêmico **comum**.
- [ ] **⭐ Science DMZ** para os labs críticos (R-04): ACLs sem estado em hardware no roteador de borda + **IDS passivo out-of-band** (espelhamento/TAP) + segurança no *host* + autenticação forte no endpoint. Documentar o trade-off.
- [ ] **Detecção:** IDS/IPS, SIEM, análise de fluxo (NetFlow/IPFIX), monitoramento de anomalias.
- [ ] **Criptografia:** **MACsec** nos enlaces de campus, **IPsec** nos enlaces WAN entre campi, TLS nas aplicações.
  - ⭐ **Amarração de ouro:** o **KMS do Lab 01 (QKD)** pode fornecer chaves para a criptografia dos enlaces — a pesquisa quântica vira serviço de segurança do próprio campus. Ponto de inovação forte para a Etapa 7.
- [ ] **AAA e identidade:** diretório central, SSO, federação (eduroam / CAFe) para os parceiros internacionais.
- [ ] **Proteção de serviços:** anti-DDoS na borda, WAF para o Web institucional, filtro de e-mail e antispam.
- [ ] **Segurança de IoT (Lab 04):** VLAN isolada, autenticação de dispositivo, gateway de aplicação — milhares de dispositivos de baixa capacidade são superfície de ataque.
- [ ] **Segurança física:** controle de acesso ao Data Center, aos locais técnicos e às caixas de passagem subterrâneas.
- [ ] **Backup e disponibilidade:** snapshots do ambiente virtualizado, replicação entre campi.

## T6.9 — Equipamentos de Segurança (parte 6c)

- [ ] Tabela: `Equipamento | Função | Localização | Justificativa`.
- [ ] Cobrir: NGFW (físico e/ou **VNF** — reaproveitar T5.9), IPS, servidor RADIUS/NAC, SIEM/coletor de logs, sensor IDS out-of-band, appliance anti-DDoS ou serviço *scrubbing* da operadora, HSM/KMS, concentrador VPN, WAF.
- [ ] Indicar claramente **o que é appliance físico e o que é NFV** — coerência com R-06 (Data Center virtualizado).
- [ ] Indicar **por onde o tráfego dos labs críticos NÃO passa**.

---

## Checklist de aceitação da Etapa 6

- [ ] Todas as sub-partes 5a–5f e 6a–6c têm seção própria.
- [ ] A tecnologia WAN é um **serviço de concessionária** (R-05).
- [ ] A tabela DiffServ mapeia **as 4 classes** com DSCP, fila e banda — item 5c é cobrado nominalmente.
- [ ] Endereçamento WAN dentro de `142.107.0.0/16` e **compatível com o plano da Etapa 5** (R-02).
- [ ] A conectividade internacional dos labs 02 e 03 está desenhada (R-09).
- [ ] A política de segurança **resolve explicitamente** a tensão de R-04, com controles compensatórios nomeados.
- [ ] Existe diagrama da WAN/MAN (slide 8) e da arquitetura de segurança (slide 9).
- [ ] Toda decisão nova registrada como `D-nn` em `06-decisoes-e-premissas.md`.
