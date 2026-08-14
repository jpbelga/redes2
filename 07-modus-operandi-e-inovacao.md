# 07 — Modus-Operandi da Rede e Pontos de Inovação

> **Etapa 7 · Partes 7 e 8 do enunciado** (`01-enunciado-oficial.md` §2, itens 7 e 8).
> Todos os valores aqui usados vêm de `contexto/08-parametros-congelados.md` (contrato único).
> Nenhum número novo foi inventado: contagens em `02-dados-do-campus.md`, QoS em `04-labs-e-qos.md`,
> planta física em `05-cabeamento-consolidado.md`.
>
> ⚠️ **Leitura obrigatória antes da defesa oral.** Este é o capítulo que responde à pergunta
> *"projetaram bonito, mas quem opera isso na segunda-feira de manhã?"*.

---

## PARTE 7 — MODUS-OPERANDI DA REDE

> **Definição de escopo.** Modus-operandi **não é** o método de trabalho do grupo. É a descrição de
> **como a rede projetada opera em regime**, depois de construída e entregue: quem a opera, com quais
> ferramentas, sob quais processos, com quais gatilhos objetivos de decisão e por qual caminho um
> pacote efetivamente trafega.

---

### 7.1 Modelo operacional — o NOC da EEC

A operação é centralizada no **Data Center do campus da Lapa**, que concentra o núcleo (core, spine,
leaf), o roteador de borda, as VNFs e a saída internacional. O NOC/SOC integrado ocupa a área de
operação do CPD.

| Parâmetro | Valor de projeto | Origem |
| :--- | :--- | :--- |
| Equipe de operação | **20 funcionários do CPD** | `02-dados-do-campus.md` §2.5 |
| Estações da operação | **20 micros** + 1 AP + 1 impressora = **22 pontos ativos** | contrato §1 |
| VLAN da operação | **220 — DC-CPD**, `142.107.35.0/27`, Classe 4 / AF11 | contrato §4 |
| Rede de gerência dos equipamentos | **VLAN 500 — GERENCIA**, `142.107.60.0/24`, **CS6**, *out-of-band* | contrato §4 |
| Ativos sob gestão | **31 switches**, **53 APs**, 3 roteadores de borda (CE-LAPA-01/02 + RTR-INTL-01), 4 distribuição, 2 core, 2 spine, 2 leaf, 18 locais técnicos, 18 DIOs | contrato §1–2 |

> **Por que a gerência é *out-of-band* e marcada CS6 (2% de banda garantida, sem descarte):** se a rede
> de dados congestiona ou cai, o NOC precisa continuar enxergando e configurando os equipamentos.
> Gerência que trafega na mesma fila do usuário é gerência que desaparece exatamente quando é
> necessária. CS6 está **fora** da hierarquia das 4 classes de serviço de usuário, por decisão do
> contrato (§4).

#### Alocação dos 20 operadores (proposta operacional `MO-01`)

| Nível | Função | Pessoas | Cobertura |
| :--- | :--- | ---: | :--- |
| **N1 — Operação e monitoramento** | Vigilância dos painéis, triagem inicial, execução de *playbooks*, abertura e comunicação de chamados | **6** | **24×7×365**, 2 por turno em 3 turnos (07–15, 15–23, 23–07) |
| **N2 — Especialistas** | Redes (roteamento, QoS, wireless), segurança (SOC, IDS, NAC), Data Center/virtualização | **8** | 08–18 em dias úteis + **sobreaviso 24×7** por escala semanal |
| **N3 — Engenharia e arquitetura** | Projeto de mudanças, capacidade, integração com os laboratórios, relação com RNP/ANSP e operadoras | **4** | Horário comercial |
| **Gestão e Service Desk** | Coordenação do NOC, gestão de incidentes graves, interface com usuários e com a direção da EEC | **2** | Horário comercial + acionável em S1 |
| **Total** | | **20** | |

> **Turno noturno enxuto é defensável** porque o campus é acadêmico: o pico de usuários (1.579 pessoas)
> é diurno. O que **não** é diurno são os fluxos de pesquisa — transferências internacionais do Lab 02
> e cirurgias do Lab 03 com parceiros nos EUA, que caem em fuso deslocado. Por isso o N1 é 24×7 e o N2
> tem sobreaviso: quem opera de madrugada é a pesquisa, não o expediente.

#### Matriz de escalonamento

| Severidade | Critério objetivo | Aciona | Prazo de escalonamento | Comunicação |
| :--- | :--- | :--- | :--- | :--- |
| **S1 — Crítica** | Qualquer degradação nas VLANs de **Classe 1** (101 LAB01-CTRL, 121 LAB03-HAPTICO, 131 LAB04-V2X): descarte no *policer* da LLQ, atraso > 5 ms local, jitter > 1 ms, ou perda ≠ 0. Também: queda do core, da borda ou do circuito internacional de 10 Gbps | N1 → **N2 imediato** + gestão + ponte de crise | **0 min** (sem triagem prévia) | Aviso ativo ao laboratório afetado; se houver procedimento cirúrgico em curso, protocolo de aborto seguro do Lab 03 |
| **S2 — Alta** | Degradação de **Classe 2** (AF41: vídeo 4K, VLAN 120; VoIP, VLAN 400): atraso > 20 ms local, jitter > 2 ms, perda > 0,1%. Queda de um prédio inteiro ou de um enlace de campus | N1 → N2 | 15 min | Chamado + informe ao prédio |
| **S3 — Média** | Degradação de **Classe 3** (AF31/AF21: Lab↔HPC, bases climáticas, QKD, bancos de dados) ou queda de um switch de acesso | N1 → N2 | 30 min | Chamado |
| **S4 — Baixa** | **Classe 4** (AF11/BE), ponto individual, Wi-Fi de aluno/visitante, impressora | N1 resolve | 4 h úteis | Chamado |

**Regra de ouro do escalonamento:** a severidade é derivada da **classe de serviço afetada**, não da
quantidade de usuários reclamando. Um único fluxo háptico de 1 Mbps (VLAN 121) vale S1; 300 alunos sem
Wi-Fi na VLAN 301 (BE) vale S4. Isso é a política de QoS aplicada à operação, e não apenas ao
encaminhamento de pacotes.

---

### 7.2 Monitoramento e verificação de SLA

#### 7.2.1 A stack de pesquisa promovida a stack institucional

O **Lab 01 (Redes Quânticas) já traz uma stack Grafana/Prometheus** para medir QBER, vazão criptografada
e integridade (`04-labs-e-qos.md` §1). Em vez de comprar uma segunda plataforma de gerência, o projeto
**promove essa stack a sistema de monitoramento institucional**, hospedada como VNF no Data Center
virtualizado. É a mesma tese que rege o QKD (§8.1): *a pesquisa da EEC não é hóspede da rede — ela é
fornecedora de infraestrutura*.

| Camada | Ferramenta | Coleta | Onde |
| :--- | :--- | :--- | :--- |
| Métricas de dispositivo | **Prometheus** + `snmp_exporter` e **gNMI / streaming telemetry** | CPU, memória, temperatura, erros de CRC, ocupação de fila **por classe**, potência óptica dos transceivers (DDM), estado de LAG e de VRRP | 31 switches, borda, APs |
| Fluxos | **NetFlow v9 / IPFIX** no core e no roteador de borda; **sFlow** amostrado no acesso | Matriz origem×destino, top talkers **por DSCP**, detecção de fluxo elefante, base para forense | Core, borda, distribuição |
| Sintéticos de SLA | **TWAMP (RFC 5357)** e **Y.1731 (DM/LM)** por DSCP | Atraso, jitter e perda ponta-a-ponta **por classe**, contra o SLA contratado | Lapa ↔ Perdizes, Lapa ↔ V. Mariana, Lapa ↔ borda internacional |
| Tempo | **PTP (IEEE 1588)** — já exigido pelo Lab 01 | Carimbo de tempo em nanossegundos; sem relógio comum não existe medida honesta de atraso unidirecional | Campus |
| Eventos e segurança | **Syslog → SIEM**, alertas do **IDS passivo** da Science DMZ, logs do RADIUS/NAC | Correlação, trilha de auditoria | Data Center |
| Visualização | **Grafana** — painéis por classe, por laboratório e por prédio | Painel-parede do NOC | NOC |

> **Uma decisão de projeto que aparece aqui:** as VLANs de laboratório e de servidor usam **DHCPv6
> *stateful*** (contrato §6), não SLAAC. O motivo é operacional: endereço determinístico permite ACL
> estável e telemetria atribuível a um host específico. Em IPv6 com SLAAC + endereços temporários, a
> forense de um incidente vira arqueologia.

#### 7.2.2 SLOs monitorados por classe de serviço

Estes são os alvos que o Grafana verifica continuamente. São **os mesmos números** de
`04-labs-e-qos.md` §5 e do contrato §7 — a rede é medida contra o que foi prometido no projeto.

| Classe | PHB / DSCP | Fila e banda | Atraso alvo | Jitter | Perda | Gatilho de alarme |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1 — Crítica** | **EF (46)** | **LLQ** com *policer*, **5%** | < 5 ms local · < 80 ms intercontinental | < 1 ms | **0%** | **Qualquer** descarte no *policer* ou perda ≠ 0 → **S1** |
| **2 — Tempo Real** | **AF41 (34)** | CBWFQ, **30%** | < 20 ms local · < 100 ms intercontinental | < 2 ms | < 0,1% | Perda > 0,1% em 5 min → S2 |
| **3 — Dados em Lote** | **AF31 (26) / AF21 (18)** | CBWFQ, **38%** | **< 1 ms** local (Lab 02 ↔ HPC) · < 15 s (transferência internacional) | ~nulo | **0%** (integridade das bases) | Retransmissão TCP > 0,01% no caminho Lab↔HPC → S3 |
| **4 — Serviços Gerais** | **AF11 (10) / BE (0)** | Banda residual, **25%**, WRED agressivo | < 1 s (sensores IoT) · < 2 s/página (web) | — | < 5% sensores / < 1% web | Degradação sustentada > 30 min → S4 |
| *Gerência* | **CS6 (48)** | Fila de controle, **2%**, sem descarte | — | — | 0% | Perda de alcance a qualquer ativo → S2 |

**Métricas específicas de laboratório que o NOC também vigia** (a rede é o instrumento científico
destes grupos, então a saúde do experimento é métrica de rede):

| Métrica | Alvo | Laboratório | Por que é métrica de rede |
| :--- | :--- | :--- | :--- |
| **QBER** | **≤ 11%** | Lab 01 | Acima disso o KMS para de emitir chaves — e o KMS alimenta o **MACsec dos enlaces de campus** (§8.1). QBER é, portanto, indicador de saúde da criptografia da própria rede |
| Ocupação do **LAG 2×10G** Acadêmico 2 ↔ Data Center | < 60% no percentil 95 | Lab 02 | Gatilho de capacidade (§7.6) |
| Atraso do circuito internacional de **10 Gbps** RNP/ANSP | dentro do orçamento de 60–70 ms de propagação | Labs 02 e 03 | Desvio indica mudança de rota do provedor — aciona a política de *multi-homing* |
| Taxa de mensagens nos gateways LoRaWAN/NB-IoT | linha de base por gateway | Lab 04 | Queda abrupta = falha de rádio; pico = evento urbano real ou *storm* |

#### 7.2.3 Verificação do SLA contratado com a operadora

A WAN é serviço de concessionária (**R-05**): Metro Ethernet EVPL como transporte + **MPLS L3VPN com SLA
contratado por classe**, mais *overlay* **SD-WAN**. A EEC não pode auditar a rede da operadora, mas pode
medir o que recebe:

1. **Marcação na saída.** O roteador de borda **remarca** o DSCP conforme o contrato de SLA da operadora
   (contrato §7, "fronteira de confiança"). O mapa EEC → operadora é versionado junto com a configuração.
2. **Medição ativa contínua.** Sondas TWAMP/Y.1731 por DSCP entre Lapa ↔ Perdizes (1 Gbps),
   Lapa ↔ Vila Mariana (1 Gbps) e Perdizes ↔ Vila Mariana (500 Mbps).
3. **Relatório mensal automatizado** do Grafana: percentis 95 de atraso, jitter e perda por classe,
   confrontados com o contratado. Violação sustentada → acionamento formal de crédito de SLA pelo N3.
4. **Reação automática antes da reclamação:** o SD-WAN não espera o relatório mensal. Ao detectar
   violação de limiar em um caminho, ele **desvia a Classe 1 e a Classe 2 para o caminho alternativo**
   dentro do intervalo de sondagem, e o NOC recebe o evento já com a ação tomada.

---

### 7.3 Provisionamento — como um dispositivo entra na rede

Nenhuma porta do campus é confiável por padrão. Todas as **536 portas de acesso instaladas** e todos os
**53 APs** exigem autenticação. A VLAN **não** é configurada manualmente na porta: ela é **atribuída
dinamicamente** pelo servidor RADIUS conforme a identidade e o perfil do dispositivo. A VLAN **999 —
BLACKHOLE** é a VLAN nativa dos troncos e o destino de toda porta não autenticada.

#### Fluxo de admissão

| Passo | Mecanismo | Detalhe |
| :--- | :--- | :--- |
| **1. Detecção** | Porta em `link up` / associação 802.11ax | Porta inicia em **VLAN 999**, sem encaminhamento |
| **2. Autenticação** | **802.1X** — `EAPOL` entre suplicante e switch de acesso | **EAP-TLS** com certificado para dispositivos institucionais e de laboratório; **PEAP/EAP-TTLS** com credencial institucional para usuários; **eduroam/CAFe** para pesquisadores visitantes de instituições federadas |
| **3. Autorização** | **RADIUS** (VNF no Data Center, redundante) consulta o diretório institucional | Retorna atributos `Tunnel-Private-Group-ID` (VLAN), ACL dinâmica e classe de QoS permitida |
| **4. Perfilamento (NAC)** | Para o que não fala 802.1X: **MAB** + *fingerprinting* por DHCP, LLDP/CDP, OUI e HTTP User-Agent | Cobre impressoras (**18**), APs (**53**), gateways LoRaWAN/NB-IoT e instrumentação de bancada dos labs |
| **5. VLAN dinâmica** | Switch aplica a VLAN devolvida pelo RADIUS | Ex.: docente com notebook → **VLAN 31**; o mesmo docente no Wi-Fi → **VLAN 300**; aluno → **301**; visitante → **302** (isolada); impressora → VLAN do prédio com ACL restritiva; sensor → **310 IOT-CAMPUS** |
| **6a. Endereço IPv4** | **DHCP** com *relay* na SVI do switch de distribuição, **Option 82** | Faixa a partir do **20º endereço** da sub-rede; os 19 primeiros são estáticos de infraestrutura; gateway sempre no **`.1`** (contrato §5) |
| **6b. Endereço IPv6** (Acadêmico 2, `20a1:db8:0:0200::/56`) | **SLAAC + RDNSS** nas VLANs de usuário; **DHCPv6 *stateful*** nas VLANs de servidor e de laboratório | Todo segmento é **/64**, sem exceção. Determinismo nos labs para ACL e telemetria |
| **7. Postura e admissão final** | NAC verifica antivírus/patch nos endpoints administrativos; endpoints dos labs de baixo atraso exigem **segurança no host e autenticação forte** (contrato §7) | Reprovado → **VLAN de quarentena** com acesso apenas ao portal de remediação |
| **8. Registro** | Sessão gravada no RADIUS accounting, IPAM atualizado, dispositivo passa a existir no inventário e no Grafana | Sem registro, não há monitoramento nem forense |

#### Casos particulares

- **Visitante sem federação:** associa-se à **VLAN 302 — WIFI-VISIT** (BE, isolada, `142.107.52.0/23`),
  passa por portal cativo com aceite de termo de uso. Sem acesso a nenhuma VLAN interna.
- **Novo ponto físico:** existem **41 pontos cabeados em reserva**, já terminados em patch panel. Ativar
  um deles é **um patch cord**, não uma obra — prazo de atendimento **D+2 úteis**, sem passagem de cabo.
- **Novo dispositivo de laboratório com requisito de baixo atraso:** entra em VLAN 100/101/110/120/121/
  130/131 conforme o lab, recebe endereço determinístico por DHCPv6, é inscrito na ACL sem estado do
  roteador de borda (Science DMZ) e no espelhamento do IDS. **Só o N2 de segurança pode inserir um host
  no caminho Science DMZ** — é o ponto onde o firewall *stateful* não existe, então a admissão é o
  controle compensatório.

---

### 7.4 Gestão de mudanças e janelas de manutenção

**Princípio:** configuração é código. A fonte da verdade é o repositório versionado + IPAM/NetBox, e não
o que está rodando no equipamento. Divergência entre o repositório e o dispositivo é **incidente de
configuração**, tratado como S3.

| Tipo de mudança | Exemplos | Aprovação | Janela |
| :--- | :--- | :--- | :--- |
| **Padrão** (pré-aprovada, risco conhecido, *rollback* trivial) | Ativar um dos 41 pontos de reserva, criar usuário, liberar porta, ajustar potência de AP | N1 executa por *playbook* | Horário comercial |
| **Normal** | Nova VLAN, mudança de ACL, atualização de firmware, ativação de fibra escura, mudança de política de QoS | **CAB semanal** (N2 + N3 + gestão), com plano de teste e plano de reversão obrigatórios | Janela padrão |
| **Emergencial** | Correção de S1/S2, patch de vulnerabilidade crítica em exploração ativa | Autorização do gestor do NOC; CAB retroativo em 48 h | Imediata |

**Janelas de manutenção (proposta `MO-02`):**

| Janela | Período | Uso |
| :--- | :--- | :--- |
| **Padrão** | Quintas, **23h00 – 03h00** | Mudanças normais de baixo impacto |
| **Estendida** | Primeiro sábado do mês, **00h00 – 06h00** | Firmware do core/borda, mudanças estruturais, testes de *failover* |
| **Congelamento (*freeze*)** | Semanas de matrícula e de avaliações; **qualquer procedimento agendado do Lab 03**; janelas anunciadas de transferência internacional do Lab 02 | Nenhuma mudança, exceto emergencial |

> **O congelamento por procedimento cirúrgico é o detalhe que mostra maturidade operacional.** O Lab 03
> opera tráfego de suporte à vida (Classe 1, EF, perda zero). O calendário de cirurgias assistidas é
> insumo formal do processo de mudanças do NOC: **agenda clínica bloqueia janela de manutenção**.

**Disciplinas obrigatórias em toda mudança:** *pre-check* automatizado (estado de OSPF/BGP/VRRP, contadores
de fila por classe, tabela de vizinhos), execução, *post-check* comparando com a linha de base, e
**janela de observação de 24 h** antes de fechar o registro. Backup de configuração é **diário e
automático**, com retenção de 90 dias.

---

### 7.5 Gestão de incidentes

```
DETECÇÃO  →  TRIAGEM  →  CONTENÇÃO/RESPOSTA  →  RECUPERAÇÃO  →  POST-MORTEM
```

| Fase | O que acontece | Responsável | Meta |
| :--- | :--- | :--- | :--- |
| **Detecção** | Alarme do Prometheus (limiar por classe), anomalia de fluxo no NetFlow/IPFIX, alerta do IDS passivo, correlação do SIEM, ou chamado de usuário | Automação / N1 | **MTTD < 5 min** para S1 e S2 |
| **Triagem** | Classificação de severidade **pela classe de serviço afetada** (§7.1), delimitação do escopo (porta / andar / prédio / campus / WAN), abertura do registro | N1 | 5 min (S1: sem triagem, escala direto) |
| **Contenção / Resposta** | *Playbook* específico: isolar porta, mover host para quarentena, forçar *failover* VRRP, comutar caminho no SD-WAN, manobrar par de fibra escura no DIO, acionar SLA da operadora | N1 com *playbook*; N2 em S1/S2 | **MTTR < 30 min (S1)**, < 4 h (S2) |
| **Recuperação** | Retorno ao estado normal, confirmação pelas sondas TWAMP e pelos painéis por classe, comunicação de encerramento aos afetados | N1/N2 | — |
| **Post-mortem** | Obrigatório para **todo S1 e S2**. **Sem busca de culpado** — o objeto é o sistema. Linha do tempo, causa-raiz, o que detectou (e o que deveria ter detectado antes), ações corretivas com dono e prazo | N3 + envolvidos | Publicado em **5 dias úteis** |

**Alimentação do ciclo de melhoria:** toda ação corretiva de post-mortem vira ou (a) um novo alarme no
Prometheus, ou (b) um novo *playbook* de N1, ou (c) uma mudança normal no CAB. Post-mortem que não gera
artefato operacional é redação, não engenharia.

**Incidente de segurança** segue o mesmo fluxo com dois acréscimos: preservação de evidência (captura,
logs do RADIUS/NAC, fluxos IPFIX do período) antes de qualquer contenção que destrua estado, e
notificação à direção da EEC e ao encarregado de dados quando houver suspeita de exposição de dados
pessoais.

---

### 7.6 Gestão de capacidade — gatilhos objetivos

O projeto embutiu **duas reservas de capacidade explícitas**: os **20% de escalabilidade do cabeamento**
(468 pontos projetados sobre uma base de 390, com **41 pontos terminados sem switch**) e as **10 fibras
escuras por lance** (12 fibras, **2 ativas** — D-06). A pergunta que a banca faz é *"quando vocês usam
isso?"*. A resposta não pode ser "quando precisar":

| Recurso | Situação hoje | **Gatilho de atenção** | **Gatilho de ação** | Ação |
| :--- | :--- | :--- | :--- | :--- |
| **Portas de acesso** | **427 ativas / 536 instaladas = 79,7%** | Switch de um local técnico > **80%** de portas patcheadas por 30 dias | > **90%** | Consumir os **41 pontos de reserva** do patch panel; se esgotados, adicionar switch de 16/24/48p (**R-01**) no mesmo local técnico |
| **Uplink vertical** (13 lances OM4, 10GBASE-SR) | 2 fibras ativas por lance | Percentil 95 de utilização > **50%** por 4 semanas | > **70%** | Acender **mais 1 par de fibra escura** e formar LAG 2×10G. Há 10 escuras ⇒ **até 5 duplicações sucessivas sem nova passagem de cabo** |
| **Uplink de campus** (4 rotas OS2, 10GBASE-LR) | 2 fibras ativas; **Acadêmico 2 já em LAG 2×10G** | P95 > **50%** por 4 semanas | > **60%** | Acender par adicional (3º membro do LAG) ou trocar transceiver 10G → 25/40G nas mesmas fibras |
| **Fibras escuras** | 10 por lance (13 verticais + 4 de campus) | Restarem **≤ 4 escuras** em um lance | ≤ 2 | Projeto de novo lançamento entra no orçamento do exercício seguinte. **Duto e caixas de passagem já existem** (340 m de PEAD, 9 caixas) |
| **WAN entre campi** | 1 Gbps / 1 Gbps / 500 Mbps | P95 > **60%** da banda contratada por 3 meses | > **75%** | Renegociar o EVPL — Metro Ethernet é elástico, muda-se o perfil sem trocar o meio físico |
| **Internet** | **2 Gbps** na Lapa (contingência por Perdizes) | P95 > **60%** | > **75%** | Ampliação contratual; verificar antes se o crescimento é Classe 4 (BE) — nesse caso, ajustar política, não comprar banda |
| **Circuito internacional** | **10 Gbps** dedicados RNP/ANSP → Internet2/GÉANT | P95 > **50%** durante janelas de transferência do Lab 02 | > **70%** ou colisão com sessão do Lab 03 | Agendamento explícito de transferências em massa fora das janelas de Classe 1 e 2; escalonamento com a RNP |
| **Wi-Fi** | **53 APs** (45 internos + 8 externos) | > **40 clientes associados por rádio** ou utilização de canal > 50% no horário de pico | Sustentado por 2 semanas | AP adicional no local técnico do andar (há porta PoE+ e ponto de reserva) |
| **Data Center virtualizado** | Leaf-spine 40/100GbE, VNFs | Uso de CPU/RAM do *cluster* > **70%** | > **85%** | Novo nó no leaf (portas 10GBASE-T/SFP+ disponíveis) |
| **Classe 1 (EF)** | LLQ 5% com *policer* | — | **Qualquer** descarte no *policer* | **Não é capacidade — é incidente S1.** Investigar fluxo mal classificado antes de aumentar banda: EF que cresce é quase sempre marcação indevida |

> **A última linha é a mais importante da tabela.** A Classe 1 tem vazão baixa por definição (até
> 2 Mbps). Se ela está estourando o *policer*, a hipótese primária é **erro de classificação**, não falta
> de recurso. Aumentar a LLQ nesse caso destruiria a garantia das demais filas — que é exatamente o que
> o *policer* existe para impedir (contrato §7).

---

### 7.7 Ciclo de vida dos ativos

| Camada | Vida útil de projeto | Garantia e suporte | Política de firmware |
| :--- | :--- | :--- | :--- |
| **Cabeamento óptico** (OM4 12F, OS2 12F, DIOs, dutos) | **20+ anos** | Certificação de instalação + garantia estendida de sistema | — |
| **Cabeamento metálico** (CAT 6 / CAT 6A F/UTP) | **10–15 anos** | Certificação de canal (Classe E / E_A) | — |
| **Switches de acesso** (20 unidades) | **7 anos** | 5 anos NBD + extensão | Trilha **N-1** estável |
| **Distribuição, core, spine, leaf** (10 unidades) | **5–7 anos** | 5 anos **24×7×4h** | Trilha N-1; upgrade funcional **2×/ano** na janela estendida |
| **Roteador de borda** | **5 anos** | 5 anos 24×7×4h + peça em sítio | Idem |
| **APs 802.11ax** (53) | **5 anos** | 5 anos | Controlado pela controladora, em janela padrão |
| **Servidores e VNFs** | **5 anos** (hardware); software contínuo | Contrato de fabricante | Contínuo, com *canary* em uma réplica |

**Regras de firmware:**
- Vulnerabilidade **CVSS ≥ 9,0 com exploração ativa** → correção em **7 dias**, mudança emergencial.
- Demais correções de segurança → **30 dias**, janela padrão.
- Nunca a versão mais nova: trilha **N-1**, já queimada pelo mercado. Rede de campus não é laboratório de
  *early adopter* — o laboratório fica no 2º andar do Acadêmico 2.
- **Sempre um par por vez** nos elementos redundantes (core A / core B, spine 1 / spine 2), validando o
  *failover* VRRP/OSPF no intervalo. A janela de manutenção é também o **teste de redundância** —
  redundância que nunca é exercitada é redundância que ninguém sabe se funciona.

**Refresh e descarte:** o parque é renovado por camada, nunca inteiro de uma vez, escalonado no orçamento
plurianual. O descarte segue **logística reversa e reciclagem certificada de eletroeletrônicos** — coerente
com o foco declarado da EEC em **Sustentabilidade**, e com a decisão de superdimensionar a planta óptica
(§8.7): fibra dura três gerações de eletrônica, e cada geração que reaproveita a mesma fibra é uma obra
civil que não acontece.

---

### 7.8 ⭐ Percursos fim-a-fim de pacote, salto a salto

> Esta seção é a demonstração de que o projeto fecha. Todo salto abaixo referencia um equipamento, uma
> VLAN, uma sub-rede e uma marcação que já existem no contrato congelado — nada foi criado aqui.

#### Convenções

- **Fronteira de confiança:** a marcação DSCP é imposta pelo **switch de acesso**, confiada no núcleo e
  **remarcada na saída** para a operadora (contrato §7). Marcação vinda do host **não é confiada**.
- **Gateway:** sempre o primeiro endereço útil (`.1`) da sub-rede.
- Serialização de um quadro de 1518 B: **~1,2 µs a 10 Gbps**. Propagação na fibra: **~5 µs/km**
  (2×10⁸ m/s) — a rota mais longa do campus (160 m) custa **~0,8 µs**
  (`05-cabeamento-consolidado.md` §2).

---

#### 🅐 Percurso A — Lab 02: estação IPv6-only → cluster HPC

**Cenário:** uma estação de modelagem climática do 2º andar do Acadêmico 2, **IPv6 nativo, sem IPv4**,
envia uma matriz preparada para o *cluster* HPC no Data Center. É o fluxo com o requisito mais duro de
atraso local do projeto: **< 1 ms, jitter ~nulo, perda zero** (`04-labs-e-qos.md` §2).

| # | Elemento | Meio / velocidade | VLAN | Endereço | Marcação | Fila / tratamento | Ação no salto |
| :-: | :--- | :--- | :-- | :--- | :--- | :--- | :--- |
| **0** | Estação de modelagem climática | NIC 10GBASE-T | **110** LAB02-CLIMA | `20a1:db8:0:0205::/64` (DHCPv6 *stateful*) | — | — | Origem. Autenticada por **802.1X/EAP-TLS**; VLAN atribuída pelo RADIUS |
| **1** | **Switch de acesso 48p 10GBASE-T** (2º andar, Acad. 2) | F/UTP **CAT 6A** blindado, **10GBASE-T** | **110** | GW `20a1:db8:0:0205::1` | **Classifica e marca AF31 (26) · CoS 3** | **CBWFQ Classe 3 — 38%**, WRED | **Fronteira de confiança.** MTU 9000 (*jumbo*) habilitado no caminho HPC |
| **2** | *Backbone* vertical (lance do 2º andar → térreo) | **OM4 12F**, **10GBASE-SR**, ~44 m | tronco 802.1Q (nativa **999**) | — | AF31 preservado | — | **≈ 0,22 µs** de propagação |
| **3** | **Switch de distribuição Acad. 2** — 24p SFP+ L3 | — | **110** → roteamento | SVI = GW da VLAN 110 | **Confia** o DSCP | CBWFQ Classe 3 | Roteia por **OSPFv3** para `20a1:db8:0:0404::/64`. **ACL sem estado em hardware** (Science DMZ interna). **Não** há *firewall stateful* no caminho (**R-04**) |
| **4** | *Backbone* de campus Acad. 2 → Data Center | **OS2 12F**, **2 × 10GBASE-LR em LAG**, 110 m lineares / 151,2 m de cabo | — | — | AF31 | Balanceio por *hash* de fluxo | **MACsec** ativo, com chave rotacionada pelo **KMS do Lab 01 (QKD)** — §8.1. **≈ 0,76 µs** |
| **5** | **Core do Data Center** — 24p SFP+ L3 (2×, VRRP + OSPF) | — | — | — | Confia; aplica política **DiffServ** | Classe 3 — 38% | Espelha cópia para o **IDS passivo *out-of-band*** (não entra no caminho de dados). Encaminha ao *spine* |
| **6** | **Spine** — 16p **40/100GbE** | DAC / fibra | — | — | AF31 | — | Malha leaf-spine, ECMP |
| **7** | **Leaf** — 48p 10GBASE-T/SFP+ | F/UTP **CAT 6A**, 10GBASE-T | **210** DC-HPC | `20a1:db8:0:0404::/64` | AF31 | Classe 3 | Entrega ao nó do *cluster* |
| **8** | **Nó do cluster HPC** (CPU/GPU virtualizado) | — | **210** | — | — | — | Destino |

**Orçamento de atraso do percurso A (estimativa de projeto):**

| Componente | Valor |
| :--- | ---: |
| Propagação total (44 m OM4 + 151,2 m OS2 + ~20 m intra-DC) | **≈ 1,1 µs** |
| Serialização (5 enlaces × 1,2 µs @ 10 G) | **≈ 6 µs** |
| Comutação/encaminhamento (5 elementos, *store-and-forward*) | **≈ 25 µs** |
| **Total estimado** | **≈ 30–35 µs** |
| **Requisito do Lab 02** | **< 1 ms** |

> **Margem de mais de uma ordem de grandeza.** Ela não vem de mágica: vem de (i) CAT 6A/10GBASE-T até a
> estação, (ii) apenas **5 elementos ativos** entre a estação e o *cluster*, (iii) fila CBWFQ com 38% de
> banda garantida e (iv) **ausência de firewall *stateful*** no caminho — que sozinho adicionaria dezenas
> a centenas de microssegundos e, pior, **jitter variável** com a carga da tabela de estado.
> Esta linha é a materialização da premissa 2d / **R-04**.

##### 🅐′ Variante — transferência internacional com DNS64/NAT64

A mesma estação **IPv6-only** precisa enviar bases históricas para um instituto parceiro no exterior cujo
servidor é **IPv4-only**. Requisito: preferido < 15 s, aceitável < 60 s, **perda zero** (integridade das
bases). Classe 3, AF31.

| # | Elemento | O que acontece |
| :-: | :--- | :--- |
| **1** | **Resolvedor DNS64** (VNF no Data Center) | A estação pergunta `AAAA` por `dados.parceiro.edu`. O domínio só tem registro `A` (IPv4). O DNS64 **sintetiza** um `AAAA` com o prefixo **`64:ff9b::/96`** (well-known, RFC 6052) + o IPv4 do destino |
| **2** | Estação | Enxerga um destino IPv6 comum e transmite normalmente. **Nenhuma aplicação foi modificada** |
| **3** | Acesso → distribuição → core | Como nos saltos 1–5 do percurso A. VLAN **110**, **AF31**, CBWFQ Classe 3 |
| **4** | **Gateway NAT64** (VNF no Data Center) | Reconhece o prefixo `64:ff9b::/96`, traduz o cabeçalho IPv6 → IPv4 e aloca um endereço do **pool `142.107.36.0/24`**, mantendo a tradução por sessão |
| **5** | **Roteador de borda** | Aplica **ACL sem estado em hardware**, **remarca** o DSCP conforme o SLA da operadora e escolhe o caminho |
| **6** | **Circuito internacional dedicado — 10 Gbps** | **RNP/ANSP → Internet2 / GÉANT**, caminho **separado do trânsito comercial** de 2 Gbps. Anúncio via **BGP** (ASN próprio, *multi-homed*) |
| **7** | Instituto parceiro (IPv4) | Recebe uma conexão IPv4 legítima, originada do pool de tradução |

> **Por que isso é elegante e não um remendo:** o Acadêmico 2 é **IPv6 puro** (R-03) — não há pilha dupla
> para manter, nem dois planos de endereçamento, nem duas políticas de ACL no prédio de pesquisa. Toda a
> complexidade da coexistência foi **concentrada em duas VNFs no Data Center** (DNS64 e NAT64), onde há
> equipe, monitoramento e redundância. Ver §8.7.

---

#### 🅑 Percurso B — Lab 03: vídeo cirúrgico 4K e comando háptico → EUA

**Cenário:** cirurgia robótica assistida. O **vídeo 4K sai do Brasil** (câmeras no bloco cirúrgico do
laboratório) e o **comando háptico chega dos EUA** (console do cirurgião) para o braço robótico no
Brasil, com retorno de força. São **dois fluxos com classes diferentes na mesma sessão** — e é isso que
torna o caso didático.

| Fluxo | VLAN | Sub-rede IPv6 | Classe | DSCP | Fila | Requisito |
| :--- | :-- | :--- | :-: | :--- | :--- | :--- |
| **Vídeo cirúrgico 4K** (25–50 Mbps/câmera, SRT/WebRTC com FEC+ARQ) | **120** LAB03-TELEMED | `20a1:db8:0:0206::/64` | **2** | **AF41 (34) · CoS 4** | CBWFQ **30%**, WRED | < 100 ms intercontinental · jitter < 2 ms · perda < 0,1% |
| **Comando robótico e feedback háptico** (0,5–1 Mbps, pacotes pequenos em alta frequência) | **121** LAB03-HAPTICO | `20a1:db8:0:0207::/64` | **1** | **EF (46) · CoS 5** | **LLQ com *policer***, **5%**, sem descarte | < 20 ms no campus · **< 80 ms intercontinental** · jitter < 1 ms · **perda 0% absoluta** |

**Sentido Brasil → EUA (vídeo, e telemetria de retorno háptico):**

| # | Elemento | Meio / velocidade | Tratamento do **vídeo (VLAN 120 · AF41)** | Tratamento do **háptico (VLAN 121 · EF)** |
| :-: | :--- | :--- | :--- | :--- |
| **0** | Servidor de captura com codificação em **FPGA** / console de teleoperação | 10GBASE-T | Origem, 4K 60 fps | Origem, carimbo de tempo de alta precisão (**PTP**) |
| **1** | **Switch de acesso 48p 10GBASE-T** (2º andar, Acad. 2) | F/UTP CAT 6A | **Marca AF41 · CoS 4**; CBWFQ 30% | **Marca EF · CoS 5**; **LLQ com *policer*** — o *policer* é o que impede que o EF devore as demais filas (contrato §7) |
| **2** | *Backbone* vertical | **OM4**, **10GBASE-SR**, ~44 m | AF41 preservado | EF preservado · **≈ 0,22 µs** |
| **3** | **Distribuição Acad. 2** — 24p SFP+ L3 | — | Confia DSCP; OSPF | Confia DSCP; **fila de prioridade servida primeiro em toda porta de saída** |
| **4** | *Backbone* de campus → Data Center | **OS2**, **2 × 10GBASE-LR em LAG**, 151,2 m | AF41 · **MACsec** (chave do KMS/QKD) | EF · MACsec · **≈ 0,76 µs** |
| **5** | **Core do Data Center** — 24p SFP+ L3 | — | Política DiffServ; **desvia para a Science DMZ** (`142.107.195.0/24`) — **não** entra no NGFW VNF | Idem. **Espelhamento** para o **IDS passivo *out-of-band***: inspeção total, latência zero no caminho de dados |
| **6** | **Roteador de borda** (encaminhamento em hardware + **LLQ**) | — | **ACL sem estado em hardware**; **remarca** para o SLA da operadora; *shaping* de saída | **LLQ servida primeiro**; ACL sem estado; **sem tabela de estado, sem jitter de firewall** |
| **7** | **Circuito internacional dedicado — 10 Gbps** | RNP/ANSP | **SD-WAN** seleciona o caminho por medição ativa; **BGP *multi-homed*** | Idem, com **preferência estrita**: a Classe 1 comuta primeiro em degradação |
| **8** | **Internet2** → PoP nos EUA → hospital parceiro | Cabo submarino | Entrega | Entrega |

**Sentido EUA → Brasil (comando de movimento — o caminho crítico de verdade):**

| # | Elemento | Ação | Por que importa |
| :-: | :--- | :--- | :--- |
| **1** | Internet2 → RNP/ANSP → **roteador de borda** da EEC | Pacote EF chega pelo circuito dedicado de 10 Gbps | Entra pela **Science DMZ**, não pelo perímetro comum |
| **2** | **ACL sem estado em hardware** no roteador de borda | Filtra por 5-tupla e por prefixo do parceiro, em silício, em taxa de linha | Substitui a inspeção *stateful*. É aqui que o **R-04** se resolve **sem** abrir a rede |
| **3** | **IDS passivo *out-of-band*** por espelhamento | Analisa a cópia; um alerta pode disparar bloqueio, mas **fora do caminho** | Detecção sem inserir atraso nem jitter no comando do bisturi |
| **4** | Core → distribuição → acesso | **LLQ servida primeiro em cada salto**; MACsec no campus | Determinismo do atraso local |
| **5** | Console/braço robótico, VLAN **121** | Entrega. Autenticação forte no *endpoint* + segurança no host + TLS/criptografia leve de fluxo na aplicação | A segurança migrou do **caminho** para o **host** e para a **admissão** (§7.3) |

**Orçamento de atraso do percurso B (estimativa de projeto):**

| Componente | Valor |
| :--- | ---: |
| Campus (acesso → distribuição → core → borda), como no percurso A | **≈ 0,03 ms** |
| Propagação óptica Brasil ↔ EUA (limite físico da luz na fibra) | **60–70 ms** |
| Equipamentos intermediários RNP/ANSP + Internet2 | ~5–10 ms |
| **Total estimado** | **≈ 70–80 ms** |
| **Requisito háptico intercontinental** | **< 80 ms** |
| **Requisito de vídeo intercontinental** | **< 100 ms** (percebido total < 150 ms) |

> **A conclusão que o slide precisa carregar:** o orçamento é **dominado pela física** — 60 a 70 ms são a
> luz atravessando o Atlântico e não há engenharia que negocie com isso. Todo o restante do orçamento
> (< 20 ms) é o que o projeto controla, e por isso **cada milissegundo de fila, de firewall ou de rota
> subótima é um milissegundo roubado da margem clínica**. Daí decorrem, em cadeia: **EF exclusivo da
> Classe 1**, **LLQ com *policer***, **Science DMZ sem firewall *stateful***, **encaminhamento em
> hardware na borda**, **circuito internacional dedicado** separado do trânsito comercial, **SD-WAN
> *multi-homed* em cabos submarinos distintos** e, quando a física ainda assim não basta, o **gêmeo
> digital cirúrgico** com compensação preditiva (§8.6).

---

## PARTE 8 — PONTOS DE INOVAÇÃO

> **Critério de avaliação explícito:** *Criatividade e Inovação*.
> Foram selecionados **7 pontos**, cada um desenvolvido em quatro eixos: **o que é**, **por que é
> inovador**, **qual problema do projeto resolve** e **como se amarra ao foco declarado da EEC:
> Tecnologias Digitais e Sustentabilidade** (premissa 1b).

### Fio condutor

Os sete pontos não são uma lista de tecnologias da moda. Eles compartilham **uma tese**:

> **A pesquisa da EEC não é hóspede da rede — ela é fornecedora de infraestrutura.**
> O que se produz no 2º andar do Acadêmico 2 (chaves quânticas, *slicing* SDN, telemetria, modelos
> preditivos, processamento de borda) **volta como serviço operacional para o campus inteiro**.

Uma escola de engenharia que pesquisa redes e opera a própria rede com o que pesquisa fecha um ciclo que
poucas instituições fecham. É esse ciclo que o campus da Lapa materializa.

| # | Ponto de inovação | Origem | Problema que resolve | Eixo de sustentabilidade |
| :-: | :--- | :--- | :--- | :--- |
| **I-1** | **QKD como serviço de segurança do campus** | Lab 01 | Criptografia dos enlaces com chaves de origem física | Reuso de ativo de pesquisa |
| **I-2** | **Network slicing SDN sobre WDM** | Lab 01 | Tráfego clássico e quântico na **mesma fibra** | Não lançar fibra nova |
| **I-3** | **Science DMZ com IDS passivo** | R-04 / premissa 2d | Segurança **×** desempenho, sem escolher um dos dois | Menos *appliances* no caminho |
| **I-4** | **Data Center virtualizado e NFV** | R-06 | Consolidação de funções de rede | Energia, espaço, e-waste |
| **I-5** | **Borda computacional e não-terrestre** (fog + NTN/LEO) | Lab 04 | Bytes que não precisam existir no *backbone* | Menos transporte, menos energia |
| **I-6** | **Continuidade intercontinental de missão crítica** (SD-WAN *multi-homed* + gêmeo digital) | Lab 03 | O limite físico da velocidade da luz | Menos deslocamento humano |
| **I-7** | **IPv6 nativo com NAT64/DNS64 como piloto institucional** | R-03 / premissa 2c | Migração de uma universidade inteira, com risco contido | Longevidade da planta lógica |

---

### I-1 · QKD como serviço de segurança do campus — *a pesquisa vira infraestrutura*

**O que é.** O **KMS (Key Management System)** desenvolvido e operado pelo **Lab 01** — que hoje seria um
artefato acadêmico de bancada — é integrado por API à infraestrutura de produção. Ele **fornece material
de chaveamento para o MACsec dos enlaces de campus e para o IPsec dos enlaces WAN** (contrato §7). As
chaves derivadas de QKD passam a proteger os mesmos enlaces OS2 que percorremos nos percursos A e B —
inclusive o **LAG 2×10G Acadêmico 2 ↔ Data Center** e o *backbone* de 151,2 m que carrega o vídeo
cirúrgico.

**Por que é inovador.** A esmagadora maioria dos projetos de campus trata QKD como item de vitrine, isolado
numa bancada com duas bobinas de fibra. Aqui há **acoplamento operacional real**: um indicador de física
experimental — o **QBER, com teto de 11%** — vira **métrica de disponibilidade de um serviço de rede**,
vigiada no painel do NOC (§7.2.2). Se o QBER degrada, o KMS deixa de emitir chaves novas e a rede cai
graciosamente para a rotação de chaves clássica, com alarme. Essa **degradação graciosa projetada** é o
que separa integração de encenação.

**Problema que resolve.** O contrato exige criptografia de enlace no campus e na WAN. A pergunta que
sempre sobra é *de onde vêm as chaves e com que frequência giram*. A resposta aqui é: de uma fonte de
entropia de origem física, com rotação frequente e independente de segredo pré-compartilhado — e, no
horizonte, resistente a adversário com computação quântica, que é precisamente a ameaça contra a qual
dados de pesquisa com décadas de validade (as séries climáticas do Lab 02) precisam ser protegidos.

**Sustentabilidade.** Reuso máximo de ativo: o equipamento comprado com verba de pesquisa presta serviço
de produção; a infraestrutura de segurança do campus não exige um segundo parque de hardware. E há um
argumento de longevidade: proteger hoje, com chaves de origem quântica, dados climáticos cuja relevância
científica é medida em décadas.

---

### I-2 · Network slicing SDN sobre WDM — clássico e quântico na mesma fibra

**O que é.** O **controlador SDN** do Lab 01 (ONOS/OpenDaylight) orquestra a multiplexação óptica **WDM** e
aplica ***network slicing***, permitindo que **qubits e bits coexistam na mesma fibra física**, em
comprimentos de onda distintos e com *slices* logicamente isolados.

**Por que é inovador.** O canal quântico é extraordinariamente frágil: um único fóton espúrio de um canal
clássico vizinho, por espalhamento Raman, envenena a medição e eleva o QBER. Fazer os dois coexistirem
**exige controle fino, dinâmico e programável do plano óptico** — não é um patch cord a mais, é uma
política de plano de controle. E o resultado prático é direto: **a infraestrutura óptica já instalada
serve simultaneamente à produção e ao experimento**.

**Problema que resolve.** O contrato prevê **12 fibras por lance com apenas 2 ativas** (D-06). Dedicar
pares inteiros permanentemente ao experimento quântico consumiria a reserva de escalabilidade que o §7.6
usa como gatilho de capacidade. O *slicing* sobre WDM **desacopla o crescimento da pesquisa do consumo de
fibra**, preservando as 10 escuras para o que elas foram projetadas.

**Sustentabilidade.** O ativo mais caro, mais duradouro e mais invasivo de instalar de todo o projeto é a
planta óptica — **340 m de duto subterrâneo, 9 caixas de passagem, 484,8 m de OS2**. Extrair mais
capacidade lógica da mesma fibra é literalmente **evitar obra civil**, que é onde mora o grosso da pegada
ambiental e do custo de uma rede de campus.

---

### I-3 · Science DMZ com IDS passivo *out-of-band* — dissolvendo o falso dilema

**O que é.** Um **caminho de dados dedicado** (`142.107.195.0/24`) que liga os laboratórios de baixo
atraso ao roteador de borda **sem atravessar firewall *stateful***. A segurança é reconstruída em três
camadas fora do caminho crítico: **ACL sem estado em hardware** na borda, **IDS passivo por espelhamento**
(*out-of-band*), e **segurança no host + autenticação forte no *endpoint*** (contrato §7).

**Por que é inovador.** É o único dos sete pontos que responde a uma **contradição literal do enunciado**:
a **premissa 2d** afirma, na mesma frase, que há "grande preocupação com segurança" **e** que os labs de
banda larga e baixo atraso não podem passar por firewall tradicional (**R-04**). A leitura preguiçosa
dessa premissa é *"o laboratório fica sem segurança"*. A
leitura de engenharia é: **o firewall *stateful* é uma implementação, não um requisito**. O que se quer é
controle de acesso, detecção e resposta — e os três podem ser obtidos sem uma tabela de estado no caminho
de dados. O modelo Science DMZ tem pedigree: é o padrão de fato das redes de e-Science (ESnet) e o que
mantém a EEC compatível com os parceiros de Internet2.

**Problema que resolve.** Dois requisitos simultaneamente: o **< 1 ms** do Lab 02 e o **< 80 ms
intercontinental com jitter < 1 ms** do Lab 03. Um firewall *stateful* no caminho adicionaria atraso e —
o que é pior para tráfego isócrono — **jitter que varia com a carga da tabela de estado**. Como mostra o
orçamento do percurso B, a margem controlável é de menos de 20 ms; não há espaço para desperdício.

**Sustentabilidade.** Menos *appliances* de inspeção dimensionados para taxa de linha de 10 Gbps significa
menos hardware especializado, menos consumo elétrico e menos calor a dissipar no Data Center. O IDS
passivo pode ser dimensionado por amostragem e roda como **VNF**, e não como caixa dedicada.

---

### I-4 · Data Center virtualizado e NFV — a rede como software

**O que é.** O Data Center é **vão livre, sem divisórias, com piso elevado e infraestrutura inteiramente
virtualizada** (**R-06**), em malha **leaf-spine 40/100GbE**. As funções de rede e segurança são entregues
como **VNFs**: NGFW, RADIUS/NAC, DNS64/DNS institucional, gateway NAT64, controlador Wi-Fi, IDS, SIEM,
coletor NetFlow/IPFIX, Prometheus/Grafana, brokers MQTT/CoAP e o *cluster* Kubernetes do Lab 04.

**Por que é inovador no contexto deste projeto.** Não é a virtualização em si — é **onde ela é aplicada**.
Note quantas peças dos percursos A e B são software rodando no mesmo *cluster*: o DNS64, o NAT64, o
RADIUS que atribuiu a VLAN 110, o IDS que espelha a Science DMZ, o Grafana que mede o SLA. Um projeto
tradicional compraria seis a dez *appliances* físicos distintos, cada um com seu contrato, seu ciclo de
*refresh*, seu rack, seu par redundante e sua fonte. Aqui há **um substrato**, com elasticidade,
*snapshot*, teste em réplica *canary* (§7.7) e recuperação em minutos.

**Problema que resolve.** O crescimento do campus é imprevisível — 4 laboratórios hoje, uma 5ª sala
cabeada em reserva (D-13), e demandas de pesquisa que mudam a cada projeto financiado. Escalar por
software é o que permite ao §7.6 ter um gatilho tão simples quanto *"CPU do cluster > 70% → novo nó no
leaf"*, em vez de um processo de compra de *appliance* com meses de prazo.

**Sustentabilidade — este é o ponto mais diretamente amarrado ao foco da EEC.** Consolidação significa
menos servidores físicos ligados, maior taxa de utilização por watt, menos volume de ar condicionado —
a maior fatia do consumo de um Data Center depois da própria TI — e menos *e-waste* no *refresh*. Soma-se
a isso o **PoE+ gerenciado**: os **53 APs** e demais dispositivos alimentados por PoE podem ter potência
reduzida ou ser desligados por agenda em áreas comprovadamente vazias (jardins de madrugada, andares
administrativos fora do expediente), com a política aplicada e auditada pelos mesmos painéis do §7.2.
Sustentabilidade aqui não é um selo na capa: é uma linha na configuração.

---

### I-5 · Borda computacional e não-terrestre — *fog computing* + NTN/LEO no Lab 04

**O que é.** Dois movimentos complementares do **Lab 04**:
1. **Fog computing nos gateways IoT.** Os gateways **LoRaWAN e NB-IoT** dos tetos não são meros
   conversores de protocolo: eles **filtram, agregam, deduplicam e comprimem na borda**, aplicando
   pré-processamento e detecção local de eventos **antes** de injetar qualquer byte no *backbone*
   (VLANs **130 LAB04-IOT** e **310 IOT-CAMPUS**).
2. **NTN com satélites LEO.** Sensores em áreas sem cobertura terrestre são coletados por constelação de
   órbita baixa, com antenas de rastreamento no campus, estendendo a rede da EEC **para fora da planta
   física** sem lançar um metro de cabo.

**Por que é inovador.** Inverte a arquitetura reflexa de IoT — *"mande tudo para a nuvem e decida lá"*.
Milhares de sensores urbanos produzem esmagadoramente **redundância**: um sensor de qualidade do ar que
repete o mesmo valor por 30 minutos não precisa gerar 30 minutos de pacotes. O *fog* transforma isso em
um delta e um *heartbeat*. E preserva o que realmente importa: o **evento crítico** (falha elétrica,
colapso estrutural) tem seu próprio caminho com requisito de **< 50 ms**, e o alerta **V2X** vive na
**VLAN 131**, marcado **EF**, na **Classe 1** — a mesma fila de prioridade do comando cirúrgico. A
distinção entre *"o bueiro está normal"* e *"a ponte está cedendo"* é feita **na borda**, não no core.

**Problema que resolve.** Escala. Uma cidade instrumentada gera volume agregado capaz de saturar o
*backbone* com dados de valor marginal, competindo — mesmo em BE — por *buffer* e por recurso de
comutação com fluxos de Classe 1 e 2. O *fog* é o mecanismo que impede que o Lab 04 se torne o vizinho
barulhento dos Labs 02 e 03.

**Sustentabilidade — dupla.** (a) **O byte mais sustentável é o que não é transmitido**: processar na
borda reduz transporte, ocupação de *backbone* e energia de comutação ponta a ponta. (b) O **caso de uso
é sustentabilidade urbana** — qualidade do ar, iluminação adaptativa, integridade estrutural de pontes,
semáforos adaptativos e alertas V2X. Este é, dos sete, o ponto em que "Tecnologias Digitais **e**
Sustentabilidade" deixa de ser metáfora arquitetural e vira o objeto da pesquisa.

---

### I-6 · Continuidade intercontinental de missão crítica — SD-WAN *multi-homed* + gêmeo digital cirúrgico

**O que é.** Duas defesas encadeadas contra a única variável do projeto que a engenharia não controla — a
distância física até os EUA:
1. **SD-WAN *multi-homed* com cabos submarinos distintos.** BGP com ASN próprio e **dois provedores de
   trânsito internacional em cabos submarinos fisicamente diferentes**, com *overlay* SD-WAN medindo
   ativamente cada caminho e **comutando a Classe 1 primeiro** em caso de degradação — antes que o
   usuário perceba, e antes que o relatório mensal de SLA seja escrito.
2. **Gêmeo digital cirúrgico.** Um modelo em tempo real do braço robótico que **prediz a posição alguns
   milissegundos à frente**, compensando o atraso residual de propagação e apresentando ao cirurgião um
   retorno háptico coerente.

**Por que é inovador.** Reconhece com honestidade o que o orçamento de atraso do percurso B demonstra: dos
~80 ms disponíveis, **60 a 70 ms são a velocidade da luz** — não são negociáveis por QoS, por compra de
banda ou por equipamento melhor. A partir daí, só restam dois caminhos: **encurtar o que sobra** (o
*multi-homing* garante que os 10–20 ms restantes não virem 200 ms por uma rota subótima) e **prever o
que falta** (o gêmeo digital devolve à percepção do operador parte do tempo que a física tomou). É
computação sendo usada para comprar tempo que a rede não tem como entregar.

**Problema que resolve.** O requisito mais duro do projeto inteiro: **perda 0% absoluta, jitter < 1 ms,
< 80 ms intercontinental**, em tráfego de suporte à vida. Um único rompimento de cabo submarino — evento
documentadamente recorrente no Atlântico Sul — encerraria a sessão. A diversidade **física** de cabo é o
que diferencia redundância real de redundância contratual: dois provedores no mesmo cabo são um provedor.

**Sustentabilidade.** É a dimensão **social** da sustentabilidade, e ela é legítima: telemedicina de alta
complexidade **substitui deslocamento intercontinental** de equipes cirúrgicas e de pacientes, com a
pegada de carbono correspondente, e leva competência médica a onde ela não existe fisicamente. Um enlace
de 10 Gbps bem projetado é, aqui, um substituto direto de voos transatlânticos.

---

### I-7 · IPv6 nativo com NAT64/DNS64 — o campus como piloto de migração institucional

**O que é.** O Acadêmico 2 opera **IPv6 nativo puro** (`20a1:db8:0:0200::/56`, **R-03**), sem pilha dupla.
A coexistência com o restante da universidade, ainda IPv4, é resolvida por **DNS64 + NAT64** com prefixo
**`64:ff9b::/96`** e pool de tradução **`142.107.36.0/24`**, ambos implementados como **VNF no Data
Center**. O plano de endereçamento IPv6 já está desenhado **para toda a universidade** —
`20a1:db8:0::/48` Lapa, `:1::/48` Perdizes, `:2::/48` Vila Mariana, `:ffff::/48` WAN — com hierarquia
**/32 → /48 por campus → /56 por prédio → /64 por VLAN**, sem exceção.

**Por que é inovador.** A prática comum na migração para IPv6 é a pilha dupla universal, que na verdade
**dobra o trabalho**: dois planos de endereçamento, duas tabelas de roteamento, duas políticas de ACL,
duas superfícies de ataque, dois conjuntos de bugs — indefinidamente, porque nunca há um momento natural
para desligar o IPv4. A escolha aqui é oposta e mais corajosa: **um prédio inteiro em IPv6 puro**, com
toda a complexidade da coexistência **concentrada em duas VNFs** onde há equipe, redundância e telemetria.
O prédio de pesquisa vira o **piloto de produção** da migração dos outros quatro prédios e, depois, dos
outros dois campi — cujos prefixos **já estão reservados**. A restrição do enunciado foi convertida em
estratégia institucional.

**Problema que resolve.** Cumpre a **R-03** de forma verificável e, mais que isso, transforma um requisito
artificial do enunciado no ativo mais valioso do projeto: **um caminho de migração testado em produção,
com risco contido a um único prédio e reversível**. Se o NAT64 falhar, falha um prédio — não a
universidade.

**Sustentabilidade.** Longevidade da planta lógica. IPv6 elimina a necessidade de camadas de NAT
sucessivas, de *appliances* CGNAT e da manutenção de tabelas de tradução em escala institucional —
menos estado, menos hardware, menos energia e menos complexidade operacional a carregar por décadas. A
rede que não precisa ser refeita é a mais sustentável de todas.

---

### Inovações complementares

Não entraram na lista principal por serem consequência de decisões já registradas, mas são defensáveis se
a banca perguntar:

| Ponto | Descrição | Amarração |
| :--- | :--- | :--- |
| **Fibras escuras como redundância manobrável no DIO** | **12 fibras por lance, 2 ativas** (D-06) em 13 lances verticais e 4 rotas de campus. Rompimento é resolvido por **manobra de patch cord no DIO**, sem novo lançamento; e cada duplicação de capacidade consome só mais um par — **até 5 duplicações sucessivas por lance** (§7.6). **Disponibilidade e escalabilidade a custo zero de obra**, porque o duto, as 9 caixas de passagem e as fusões já foram pagos | Sustentabilidade: obra civil evitada é a maior economia ambiental de uma rede de campus |
| **Telemetria de pesquisa promovida a monitoramento institucional** | A stack **Grafana/Prometheus do Lab 01** vira o painel do NOC, com métricas **por classe de serviço** e verificação ativa de SLA por TWAMP/Y.1731 (§7.2) | Mesma tese do I-1: pesquisa vira infraestrutura, sem duplicar investimento |
| **Federação eduroam / CAFe** | Pesquisadores dos parceiros internacionais dos Labs 02 e 03 autenticam-se com a credencial da instituição de origem, sem conta local e sem exceção de firewall | Habilita a colaboração internacional exigida pela **R-09** sem criar dívida de identidade |
| **Severidade de incidente derivada da classe de serviço** | S1 é definido pelo **DSCP afetado**, não pelo volume de reclamações (§7.1). A política de QoS governa também o processo operacional | Coerência entre projeto e operação — o que o projeto priorizou é o que a operação prioriza |

---

## Fechamento

O projeto do campus da Lapa se sustenta em três afirmações verificáveis, e todas as três foram
demonstradas acima com números do contrato congelado:

1. **A rede tem dono e tem processo.** 20 operadores, 3 turnos, 4 níveis de severidade derivados das 4
   classes de serviço, janelas de manutenção que respeitam a agenda cirúrgica, gatilhos numéricos —
   80% de portas, P95 de 50% em uplink, qualquer descarte no *policer* EF — que dizem exatamente **quando**
   acionar os **41 pontos de reserva** e as **10 fibras escuras por lance**.
2. **A rede entrega o que prometeu, salto a salto.** ~30–35 µs entre a estação do Lab 02 e o *cluster* HPC,
   contra um requisito de < 1 ms; ~70–80 ms até os EUA, contra um requisito de < 80 ms, com 60–70 ms deles
   sendo a velocidade da luz. As tabelas do §7.8 mostram VLAN, DSCP, fila e meio em **cada** salto.
3. **A rede é uma consequência da escola que a abriga.** As chaves que cifram os enlaces vêm do laboratório
   de redes quânticas; os painéis do NOC vêm do mesmo laboratório; a fibra é compartilhada por *slicing*
   SDN; o Data Center é virtualizado; a borda IoT filtra antes de transportar; o prédio de pesquisa é o
   piloto de IPv6 da universidade inteira.

**Tecnologias Digitais e Sustentabilidade** não foi tratado como slogan de abertura, e sim como critério
de decisão recorrente: reusar o ativo de pesquisa em vez de comprar o segundo parque; extrair capacidade
lógica da fibra existente em vez de lançar duto novo; consolidar funções de rede em software em vez de
enfileirar *appliances*; processar na borda para não transportar o que não precisa existir; e escolher um
plano de endereçamento que não precise ser refeito na próxima década.
