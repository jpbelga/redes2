# ETAPA 5 — Projeto Físico-Lógico da Rede Local (LAN), VLANs, Endereçamento e NFVs

> **Prazo original:** 14/07/2026 · **Estado:** ❌ pendente
> **Cobre as partes 3 (a–e) e 4 (a–b) do enunciado.**
> **Vira o Slide 7** da apresentação final ("projeto lógico das redes locais — topologia, vlans").
>
> **Contexto obrigatório antes de começar:** `01-enunciado-oficial.md` §2, `02-dados-do-campus.md`, `04-labs-e-qos.md` §5, `05-cabeamento-consolidado.md` §5, `06-decisoes-e-premissas.md`.

---

## Entregável

Um documento `05-projeto-lan-vlan.md` na raiz do projeto contendo: topologia física, tecnologias, tabela de VLANs, topologia lógica, seleção de equipamentos, plano de endereçamento IPv4 e IPv6, solução de integração IPv4/IPv6 e especificação de NFVs — **mais o desenho topológico** exigido por R-08.

---

## T5.1 — Consolidar a contagem de hosts e portas por local técnico

- [ ] Montar tabela: prédio → andar → local técnico → nº de estações, servidores, APs, impressoras, telefones IP, sensores.
- [ ] Reconciliar com os **468 pontos** e os **26 patch panels** já dimensionados na Etapa 4 (`02-dados-do-campus.md` §4). Se divergir, justificar ou corrigir.
- [ ] Dimensionar o **2º andar do Acadêmico 2** — o enunciado deixou explicitamente como *"Dimensionar"* (5 labs, 25 pesquisadores; o cabeamento cita "até 80 micros").
- [ ] Resolver **Q-02** (destino da 5ª sala de laboratório).

**Saída:** tabela de hosts por local técnico. **Bloqueia:** T5.4, T5.6, T5.7.

---

## T5.2 — Definir a topologia física

- [ ] Escolher e justificar o modelo hierárquico: **acesso** (switches nos 18 locais técnicos) → **distribuição** (sala de equipamentos do térreo de cada prédio) → **core** (Data Center).
- [ ] Justificar em cima do que **já existe fisicamente**: 13 lances OM4 verticais + 4 rotas OS2 de campus, todos em **estrela** com centro no Data Center (`05-cabeamento-consolidado.md`).
- [ ] Definir a topologia interna do Data Center (vão livre, virtualizado) — avaliar **leaf-spine**.
- [ ] Definir redundância: usar as fibras escuras? Uplinks duplos? Stacking nos switches de acesso?

**Depende de:** nada. **Saída:** diagrama físico + justificativa.

---

## T5.3 — Definir as tecnologias de rede e velocidades

- [ ] **Acesso ao usuário:** 1000BASE-T (CAT 6) nas áreas comuns; **10GBASE-T (CAT 6A blindado)** no Lab Climático e no cluster do DC.
- [ ] **Uplink andar → térreo:** 1 GbE ou 10 GbE sobre OM4 (SFP/SFP+ SR).
- [ ] **Uplink prédio → Data Center:** 10 GbE sobre OS2 (SFP+ LR). Avaliar 25/40 G para o Acadêmico 2 (tráfego HPC do Lab 02).
- [ ] **Core do Data Center:** 40/100 GbE entre spines, se aplicável.
- [ ] **Wi-Fi:** definir padrão (Wi-Fi 6 / 6E — 802.11ax) para os 8 APs externos **e para a cobertura interna, ainda não dimensionada**.
- [ ] **BT5** (R-07): amarrar ao caso de uso do Lab 04 (beacons, sensores de curto alcance) — precisa aparecer no projeto.
- [ ] **LoRaWAN e NB-IoT:** estações base nos tetos dos prédios (exigidas pelo Lab 04) — definir quantidade e conexão ao backbone.
- [ ] Registrar **velocidade e tecnologia de cada enlace no desenho** (R-08).

**Saída:** tabela tecnologia × segmento × velocidade.

---

## T5.4 — ⭐ Definir as VLANs (parte 3c — a mais cobrada)

O enunciado exige, para cada VLAN: **I. tipos de integrantes (usuários, equipamentos, localidades)** e **II. classificação de priorização**.

- [ ] Montar a tabela mestra de VLANs com as colunas:
  `VLAN ID | Nome | Tipo de integrante | Localidade | Nº de hosts | Sub-rede IPv4 | Prefixo IPv6 | Classe de serviço (1–4) | CoS 802.1p | DSCP`
- [ ] Cobrir no mínimo estes grupos (ajustar conforme T5.1):
  - Administrativo (funcionários dos 5 andares)
  - Acadêmico 1 — salas de aula / laboratórios de ensino / pós-graduação
  - Acadêmico 2 — salas de aula / professores / **cada laboratório de pesquisa**
  - Biblioteca — administração / baias de consulta (usuários)
  - Data Center — servidores institucionais / cluster HPC / gerência
  - Wi-Fi corporativo · Wi-Fi visitantes/alunos · Wi-Fi jardins
  - IoT (LoRaWAN/NB-IoT/BT5)
  - VoIP
  - **Gerência de rede (out-of-band)**
  - **VLAN nativa / blackhole** para portas não usadas (boa prática de segurança)
- [ ] **Mapear cada VLAN a uma das 4 Classes de Serviço** de `04-labs-e-qos.md` §5 — é isso que o item 3c-II pede.
- [ ] Justificar o critério de segmentação: por **função + localidade**, com isolamento dos labs críticos.
- [ ] Definir *trunking* (802.1Q) nos uplinks e roteamento inter-VLAN (L3 no core, SVIs).

**Depende de:** T5.1. **Bloqueia:** T5.6, T5.7. **Saída:** tabela mestra de VLANs.

---

## T5.5 — Selecionar os equipamentos (parte 3e)

- [ ] Respeitar **R-01**: apenas switches de **16, 24 ou 48 portas**, configuráveis, auto-sense.
- [ ] Para cada local técnico: modelo, nº de portas de acesso, nº e tipo de uplinks, PoE (necessário para APs e telefones IP), suporte a 802.1Q / 802.1p / 802.1X.
- [ ] Switches de distribuição (térreo de cada prédio) e de core (Data Center) — L3, capacidade de comutação, redundância de fonte.
- [ ] Roteador/L3 de borda do campus.
- [ ] Controladora Wi-Fi (física ou virtualizada como NFV).
- [ ] **Tabela final: equipamento × quantidade × localização × nº de portas** — R-08 cobra explicitamente a quantidade de portas por equipamento ativo.
- [ ] Resolver **Q-04** (fabricante de referência) para tornar a especificação concreta.

**Depende de:** T5.1, T5.3. **Saída:** BOM de equipamentos ativos.

---

## T5.6 — Endereçamento IPv4 — `142.107.0.0/16` (parte 4a)

- [ ] Definir a estratégia de partição do /16. Sugestão de estrutura hierárquica (a validar):
  - Reservar blocos por **campus** (Lapa / Perdizes / Vila Mariana) — o mesmo /16 é a faixa da **universidade inteira**, e a Etapa 6 vai precisar de espaço para os outros dois campi e para os enlaces WAN.
  - Dentro do bloco da Lapa, reservar um **/20 ou /21 por prédio**.
  - Dentro do prédio, um **/24 (ou VLSM ajustado)** por VLAN.
- [ ] Aplicar **VLSM** coerente com o nº de hosts de cada VLAN (T5.1/T5.4) + margem de 20% (mesma escalabilidade de D-03).
- [ ] Reservar blocos para: enlaces ponto-a-ponto (/30 ou /31), loopbacks (/32), gerência, servidores do DC, DHCP pools vs. IPs estáticos.
- [ ] Tabela final: `VLAN | Sub-rede | Máscara | Gateway | Faixa DHCP | Broadcast | Hosts úteis`.

**Depende de:** T5.1, T5.4. **⚠️ Coordenar com a Etapa 6** — o mesmo `/16` é usado na WAN (item 5d).

---

## T5.7 — Endereçamento IPv6 — `20a1:db8::/32` (parte 4a)

- [ ] Partição hierárquica: `/32` → **`/48` por campus** → **`/56` por prédio** → **`/64` por VLAN** (prática recomendada; sempre `/64` no segmento final para SLAAC).
- [ ] **R-03:** o Acadêmico 2 (Pesquisa e Extensão) é o único com IPv6 nativo — projetar seus prefixos por lab, mas **já reservar o espaço dos demais prédios** para a migração futura.
- [ ] Definir método de atribuição: **SLAAC**, DHCPv6 *stateless* ou *stateful* — e justificar por segmento.
- [ ] Tratar endereços link-local, ULA (se usar) e endereçamento dos servidores.

**Depende de:** T5.4.

---

## T5.8 — ⭐ Solução de Integração IPv4 ↔ IPv6 (parte 4b)

Item explicitamente cobrado e **consequência direta de R-03**.

- [ ] **Dual-stack** onde possível (core, Data Center, servidores institucionais).
- [ ] **NAT64 + DNS64** para o Acadêmico 2 (IPv6-only) alcançar recursos IPv4 do campus — **já citado como "Gateway de acesso" no Lab 01**, aproveitar essa âncora.
- [ ] Avaliar e justificar a escolha frente às alternativas (464XLAT, tunelamento 6in4/6rd, tradução SIIT).
- [ ] Definir **onde** o tradutor roda — forte candidato a **NFV** no Data Center virtualizado (T5.9).
- [ ] Desenhar o fluxo: estação IPv6 do lab → DNS64 → NAT64 → servidor IPv4.

**Depende de:** T5.6, T5.7.

---

## T5.9 — NFVs (exigido na entrega de 14/07)

A premissa **R-06** manda virtualizar o Data Center; a entrega pede "seleção de equipamentos de rede, VLANs **e NFVs**".

- [ ] Listar quais funções de rede rodam como **VNF** e não como *appliance* físico. Candidatos fortes:
  - **vFirewall / NGFW** (para o tráfego que *pode* passar por firewall)
  - **vRouter** e **vLoad Balancer**
  - **IDS/IPS virtualizado** (em modo *out-of-band* para os labs críticos — R-04)
  - **Gateway NAT64/DNS64** (T5.8)
  - **Controladora Wi-Fi virtual**
  - **Controlador SDN** (já previsto pelo Lab 01 — ONOS/OpenDaylight)
  - Servidores DHCP/DNS/RADIUS
- [ ] Justificar o ganho: elasticidade, consolidação de hardware, *service chaining*, alinhamento com o foco de **Sustentabilidade** da EEC.
- [ ] Definir o *service chaining* e como o tráfego dos labs críticos **desvia** dessa cadeia (R-04).

---

## T5.10 — ⭐ Caminho de baixo atraso para os labs críticos (R-04)

Restrição do enunciado que exige uma resposta arquitetural explícita — e é um **forte ponto de inovação** para a Etapa 7.

- [ ] Projetar um padrão tipo **Science DMZ**: caminho de alto desempenho do Acadêmico 2 / Data Center direto à borda, **sem firewall stateful no caminho de dados**.
- [ ] Substituir o firewall por: **ACLs sem estado em hardware** no roteador de borda, *host-based security* nas estações do lab, **IDS passivo em espelhamento de porta (out-of-band)**, e autenticação forte no *endpoint*.
- [ ] Aplicar aos fluxos: Lab 02 (Lab↔HPC e transferências internacionais), Lab 03 (vídeo cirúrgico e háptico), Lab 01 (QKD/PTP).
- [ ] Documentar o **trade-off segurança × desempenho** — é exatamente o que o enunciado provoca em Premissa 2d.

**⚠️ Este item se estende à Etapa 6** (a política de segurança precisa acomodá-lo formalmente).

---

## T5.11 — Topologia lógica e o desenho topológico (partes 3a e 3d)

- [ ] Produzir **o desenho** exigido por R-08: um diagrama único, sem prédios e andares desenhados, mostrando
  - de que lugar vem cada grupo de micros/equipamentos,
  - **a tecnologia e a velocidade de cada enlace**,
  - **a quantidade de portas de cada equipamento ativo**.
- [ ] Produzir o diagrama lógico: VLANs, sub-redes, roteamento inter-VLAN, gateways, pontos de NFV.
- [ ] Formato sugerido: draw.io / diagrams.net, exportado em PNG/SVG para o Word e o PPT.

**Depende de:** todas as anteriores. **É o slide 7 da apresentação.**

---

## Checklist de aceitação da Etapa 5

- [ ] Todas as sub-partes 3a, 3b, 3c-I, 3c-II, 3d, 3e, 4a, 4b têm seção própria no documento.
- [ ] Nenhum switch fora de 16/24/48 portas (R-01).
- [ ] Todo endereço IPv4 dentro de `142.107.0.0/16` e todo IPv6 dentro de `20a1:db8::/32` (R-02).
- [ ] A solução de integração IPv4/IPv6 está desenhada, não só citada (R-03).
- [ ] Existe caminho explícito sem firewall tradicional para os labs de baixo atraso (R-04).
- [ ] Wi-Fi **e** BT5 aparecem no projeto (R-07).
- [ ] O desenho topológico mostra tecnologias, velocidades e nº de portas (R-08).
- [ ] Cada VLAN carrega uma das 4 Classes de Serviço.
- [ ] O total de portas conversa com os 468 pontos da Etapa 4.
- [ ] Toda decisão nova foi registrada como `D-nn` em `06-decisoes-e-premissas.md`.
