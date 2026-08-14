# 06b — Projeto da Solução de Segurança (Etapa 6, Bloco B)

> **Cobre a parte 6 (a–c) do enunciado:** (a) Política de Segurança, (b) Serviços de Segurança, (c) Equipamentos de Segurança.
> **Vira o Slide 9** da apresentação final.
> **Contrato de consistência:** todos os IDs de VLAN, sub-redes, classes de serviço, DSCP e decisões de
> arquitetura vêm de `contexto/08-parametros-congelados.md` §4 e §7. Nenhum valor foi alterado.

---

## 0. A tensão central do projeto (leia antes de tudo)

O enunciado impõe duas exigências que, tomadas ingenuamente, se contradizem:

| Origem | Texto | ID |
| :--- | :--- | :--- |
| Premissa 2d | "Há **grande preocupação com segurança**." | — |
| Premissa 2d | "Os laboratórios de pesquisa com requisito de **banda larga e baixo atraso NÃO poderão estar ligados a firewalls tradicionais** devido à perda de desempenho." | **R-04** |

**A contradição é aparente, e a resolução é o eixo deste documento.** Ela se desfaz quando se separa
*onde* o controle é aplicado de *se* o controle existe:

> Um firewall stateful é **um** mecanismo de segurança, não **a** segurança. Removê-lo do caminho de
> dados de 6 das 31 VLANs não remove o controle — transfere-o para camadas que não custam latência:
> a ACL sem estado em hardware (custo: 0 µs), a detecção fora do caminho (custo: 0 µs no dado),
> a criptografia de enlace e de aplicação (custo: 0 µs adicionais, feita no ASIC/FPGA) e o host.

### Por que o firewall tradicional é tecnicamente incompatível com esses fluxos

| Requisito do laboratório | Valor exigido | O que um NGFW stateful/DPI faz com ele |
| :--- | :--- | :--- |
| **Lab 03 — controle háptico** (VLAN 121, Classe 1, EF) | atraso < 20 ms no campus, **jitter < 1 ms, perda 0% absoluto** | A latência de um NGFW com DPI varia com a profundidade de inspeção e com a ocupação da tabela de estado. É justamente a *variabilidade* (jitter), não a média, que mata o fluxo. Um único descarte por *buffer* cheio viola "perda 0% absoluto" num comando de bisturi robótico. |
| **Lab 03 — vídeo cirúrgico 4K** (VLAN 120, Classe 2, AF41) | 25–50 Mbps/câmera, jitter < 2 ms, perda < 0,1% | O fluxo é UDP com FEC/ARQ customizados. O NGFW não consegue inspecioná-lo de forma útil (é criptografado ponta a ponta) e ainda assim paga o custo de mantê-lo em tabela. Inspeção sem benefício, latência com custo. |
| **Lab 02 — Lab ↔ Cluster HPC** (VLAN 110 → 210, Classe 3) | 10 Gbps sustentados, **atraso < 1 ms**, perda zero | *Elephant flows* de alto produto banda-atraso. O NGFW é o gargalo clássico: descarta em micro-rajada, e cada perda em TCP de alto BDP colapsa a janela de congestionamento. O throughput efetivo despenca muito antes do limite nominal do appliance. |
| **Lab 04 — alertas V2X** (VLAN 131, Classe 1, EF) | **< 10 ms**, jitter < 5 ms, perda 0% absoluto | Rajadas de pacotes pequenos e numerosos. O custo do NGFW é por *pacote* (lookup de estado), não por byte — é o pior padrão de tráfego possível para ele. |
| **Todos os acima** | disponibilidade de missão crítica | O NGFW **em série** é um ponto único de falha adicional. Numa sessão cirúrgica intercontinental, o *failover* de um par de firewalls (reconvergência de tabela de estado, ordem de segundos) é uma interrupção inaceitável. |

**Conclusão de projeto:** para esses fluxos o firewall não é apenas caro em desempenho — ele é
**inócuo em benefício** (o tráfego é criptografado ponta a ponta e a lista de interlocutores é
fechada e conhecida) e **nocivo em disponibilidade**. A arquitetura correta é a **Science DMZ**
(arquitetura de referência ESnet), detalhada na seção **6b.4**.

### Mapa de decisão: quem passa e quem não passa pelo firewall

| VLAN | Nome | Classe | Caminho | Passa por NGFW stateful? |
| ---: | :--- | :-: | :--- | :-: |
| 100 | LAB01-QUANT | 2 | Fluxo de pesquisa (instrumentação ↔ KMS/SDN no DC) no caminho rápido; acesso a Internet e serviços gerais pelo NGFW | **Parcial** |
| 101 | LAB01-CTRL | **1** | PTP + sinalização SDN, intra-campus, sem saída para Internet | **NÃO** |
| 110 | LAB02-CLIMA | 3 | Caminho rápido para VLAN 210 (HPC) e para a Science DMZ internacional | **NÃO** |
| 120 | LAB03-TELEMED | 2 | Science DMZ → borda internacional (RNP/ANSP ↔ Internet2) | **NÃO** |
| 121 | LAB03-HAPTICO | **1** | Science DMZ → borda internacional, fila LLQ | **NÃO** |
| 130 | LAB04-IOT | 4 | AF11, sem requisito de baixo atraso → **passa** pelo NGFW e pelo gateway de aplicação | **SIM** |
| 131 | LAB04-V2X | **1** | Caminho rápido, ACL sem estado | **NÃO** |
| 210 | DC-HPC | 3 | Contraparte do Lab 02 no Data Center, SR-IOV sem firewall distribuído | **NÃO** |
| *demais 23 VLANs* | 10, 20–22, 30–32, 40–41, 200–203, 211, 220, 300–302, 310, 400, 410, 500, 999 | 1–4 | Caminho comum | **SIM** |

> **Número para a banca:** a exceção do R-04 cobre **6 VLANs de 31 (19%)** integralmente e 1 parcialmente.
> **24 VLANs (77%) continuam com inspeção stateful completa.** A exceção é cirúrgica, não sistêmica —
> é o princípio do **menor privilégio aplicado à própria exceção**.

---

# 6a — POLÍTICA DE SEGURANÇA DA UNIVERSIDADE

**Documento:** POLSEG-EEC-2026 · **Versão:** 1.0 · **Aprovação:** Comitê de Segurança da Informação (CSI)
**Revisão obrigatória:** anual, ou a cada mudança arquitetural relevante.

**Referências normativas adotadas:** ABNT NBR ISO/IEC 27001:2022 (SGSI) e 27002:2022 (controles);
ISO/IEC 27701 (privacidade); ISO 22301 (continuidade); NIST SP 800-61r2 (resposta a incidentes);
NIST SP 800-63B (autenticação); **Lei nº 13.709/2018 (LGPD)**; **Resolução CFM nº 2.314/2022**
(telemedicina) e **Resolução CFM nº 1.821/2007** (guarda de prontuário); política de uso aceitável da
**RNP** e do **eduroam**.

---

## 6a.1 Escopo e abrangência

| Dimensão | Cobertura |
| :--- | :--- |
| **Geográfica** | Os **3 campi**: Lapa (EEC), Perdizes (Administração e Economia) e Vila Mariana (Artes e Design), os enlaces MAN/WAN que os interligam e a conectividade internacional via RNP/ANSP. |
| **Física** | 5 prédios do campus Lapa, 18 locais técnicos, o Data Center, os jardins e as caixas de passagem subterrâneas das 4 rotas de backbone de campus. |
| **Lógica** | As **31 VLANs** do contrato, os blocos `142.107.0.0/16` e `20a1:db8::/32`, a infraestrutura virtualizada do Data Center e todas as NFVs. |
| **Informacional** | Dados institucionais, dados pessoais dos **1.579 usuários**, dados de pesquisa dos 4 laboratórios e **dados de saúde** tratados pelo Lab 03. |

### Sujeitos e regimes aplicáveis

| Perfil | Qtd. (campus Lapa) | Regime de acesso | Instrumento vinculante |
| :--- | ---: | :--- | :--- |
| **Alunos** (graduação, pós, biblioteca) | 1.350 | VLANs 20–22, 30, 41, 203, 301 · BYOD permitido | Termo de uso aceitável no ato da matrícula |
| **Professores e pesquisadores** | 95 | VLANs 31, 32, 100–131, 300 · MFA em acesso remoto | Termo de responsabilidade + termo específico por laboratório |
| **Administrativos** (incl. CPD) | 134 | VLANs 10, 40, 200–202, 220, 300 · MFA obrigatório | Contrato de trabalho + termo de confidencialidade |
| **Visitantes** | variável | **VLAN 302 exclusivamente**, isolada, sem acesso a recurso interno | Aceite no portal cativo |
| **Parceiros internacionais** | ~10 instituições | Acesso **federado** (eduroam/CAFe) para pessoas; **Science DMZ com allow-list** para fluxos de dados | Acordo de cooperação + **Registro de Fluxo Científico** aprovado pelo CSI |
| **Terceiros e prestadores** | variável | Acesso nominal, temporário, com prazo de expiração automático | Contrato com cláusula de segurança e LGPD |

> **Regra de escopo:** nenhum dispositivo, usuário ou fluxo existe na rede da EEC sem estar
> classificado em exatamente um dos perfis acima. Porta de switch sem classificação é atribuída à
> **VLAN 999 (BLACKHOLE)** e permanece administrativamente desligada.

---

## 6a.2 Princípios

| Princípio | Como se materializa neste projeto |
| :--- | :--- |
| **Confidencialidade** | MACsec nos enlaces de campus, IPsec nos enlaces WAN, TLS/mTLS nas aplicações, criptografia em repouso nos volumes de dados sensíveis. Nenhum dado institucional trafega em claro fora do host. |
| **Integridade** | Assinatura digital de firmware e de configuração, RPKI/ROA para as rotas do `142.107.0.0/16`, DNSSEC, checksums fim-a-fim nas transferências do Lab 02 (perda zero é requisito de QoS *e* de integridade). |
| **Disponibilidade** | Core e distribuição redundantes (VRRP + OSPF), malha WAN completa entre os 3 campi, multi-homing internacional em cabos submarinos distintos, anti-DDoS upstream, backup 3-2-1. |
| **Menor privilégio** | ACL inter-VLAN *default-deny*; microssegmentação no Data Center; a própria exceção do R-04 é concedida somente às 6 VLANs que provam o requisito, e não ao laboratório inteiro. |
| **Defesa em profundidade** | Nenhum controle é único. Onde o firewall sai (R-04), **entram cinco camadas independentes** — ACL de hardware, detecção passiva, criptografia de enlace, criptografia de aplicação e endurecimento de host. |
| **Segregação de redes** | 31 VLANs por tipo de integrante e localidade; VLAN 500 de gerência **out-of-band**; VLAN 302 de visitantes completamente isolada; Science DMZ em sub-rede própria (`142.107.195.0/24`). |
| **Fail-secure, nunca fail-open** | Falha de mecanismo criptográfico degrada para um mecanismo criptográfico mais fraco, **jamais para texto claro** (ver a máquina de estados do KMS em 6b.7). Falha de autenticação nega acesso. |
| **Segurança não interrompe a vida** | Nenhuma ação automatizada de contenção pode derrubar uma sessão da VLAN 121 (controle háptico cirúrgico) em curso. Ver 6a.9. |

---

## 6a.3 Papéis e responsabilidades

| Papel | Responsabilidade | Vinculado a |
| :--- | :--- | :--- |
| **Comitê de Segurança da Informação (CSI)** | Aprovar a política, as exceções formais e os Registros de Fluxo Científico; revisar riscos aceitos trimestralmente. | Reitoria |
| **CISO** | Operar o SGSI, presidir a resposta a incidentes S1/S2, manter o registro de riscos. | CSI |
| **Encarregado de Dados (DPO)** | Art. 41 da LGPD. Canal com titulares e com a ANPD; parecer obrigatório em toda transferência internacional de dados pessoais. | Reitoria |
| **NOC / CPD** (20 funcionários, VLAN 220) | Operação diária, monitoramento, aplicação de correções, gestão de configuração, backup. | CISO |
| **CSIRT institucional** | Tratamento técnico de incidentes; interlocução com o **CAIS/RNP** e com os CSIRTs dos parceiros. | CISO |
| **Gestor de laboratório** (1 por lab, conforme `04-labs-e-qos.md` §0) | **Dono do risco aceito** da exceção R-04 no seu laboratório. Responde pelo endurecimento dos hosts, pela lista de fluxos autorizados e pela revisão trimestral. | CSI |
| **Usuário** | Cumprir o uso aceitável, proteger credenciais, comunicar incidentes em até 24 h. | — |

---

## 6a.4 Política de uso aceitável

1. A rede da EEC destina-se a atividades de **ensino, pesquisa, extensão e administração**. Uso pessoal
   incidental é tolerado desde que não consuma banda de classe superior à Classe 4 nem viole a lei.
2. **Vedado:** tentar contornar controles de acesso; executar varreduras ou testes de intrusão sem
   autorização escrita do CSI; conectar equipamento de rede não homologado (roteador, AP, switch) a
   qualquer ponto; compartilhar credenciais; utilizar a rede para violar direito autoral.
3. **BYOD** é permitido nas VLANs 300, 301 e 302, sujeito a **perfilamento pelo NAC**. Dispositivo BYOD
   nunca recebe VLAN de servidor, de laboratório, de gerência ou de VoIP.
4. **Segregação de finalidade dos laboratórios:** as estações das VLANs 101, 110, 120, 121 e 131 são
   **appliances de missão**, não estações de uso geral. Nelas é **vedado** navegação web, correio
   eletrônico, mensageria e instalação de software fora do catálogo aprovado. O pesquisador usa uma
   estação separada, na VLAN 100/130 ou na VLAN 300 (Wi-Fi corporativo), para o trabalho comum.
   *Esta regra é o que torna a exceção do R-04 sustentável: a superfície de ataque das VLANs sem
   firewall é mínima porque a função delas é única.*
5. **Portas de rede desocupadas** permanecem desligadas e associadas à VLAN 999. Os 41 pontos de
   reserva do contrato ficam terminados em patch panel **sem** patch cord para switch.
6. Monitoramento: o tráfego é registrado por metadados (NetFlow/IPFIX) e por logs de autenticação. Não
   há inspeção de conteúdo de comunicações pessoais. A finalidade do monitoramento é declarada aos
   titulares (LGPD, art. 6º, I — finalidade, e art. 9º — transparência).

---

## 6a.5 Política de senhas e autenticação

**Baseline: NIST SP 800-63B.** Adotam-se explicitamente as recomendações atuais e **rejeita-se a
expiração compulsória periódica**, que comprovadamente degrada a qualidade das senhas.

| Regra | Valor |
| :--- | :--- |
| Comprimento mínimo | **12 caracteres** (usuário comum) · **16** (administrador) |
| Composição | Sem exigência de classes de caracteres; frases-senha incentivadas |
| Verificação | Contra lista de senhas vazadas e contra dicionário institucional, **no momento da definição** |
| Expiração | **Não há expiração periódica.** Troca obrigatória apenas em suspeita de comprometimento |
| Bloqueio | 10 tentativas falhas → bloqueio progressivo; alerta ao SIEM a partir da 5ª |
| Armazenamento | Hash com função de derivação com custo (Argon2id ou PBKDF2 com ≥ 600.000 iterações) |
| Reuso entre sistemas | Proibido para contas administrativas; SSO obrigatório para eliminar a necessidade |

### Matriz de autenticação por perfil

| Perfil | Autenticação de rede (802.1X) | Autenticação de aplicação | **MFA** |
| :--- | :--- | :--- | :-- |
| Aluno | PEAP-MSCHAPv2 ou EAP-TLS | SSO SAML/OIDC | Opcional (incentivado) |
| Professor / pesquisador | **EAP-TLS** (certificado de usuário) | SSO | **Obrigatório em acesso remoto** |
| Administrativo | **EAP-TLS** | SSO | **Obrigatório** |
| Administrador de rede / DC | EAP-TLS + certificado **de máquina** | Bastion com PAM, sessão gravada | **Obrigatório — FIDO2/WebAuthn** |
| **Operador do Lab 03 (cirúrgico)** | EAP-TLS com certificado de máquina | mTLS + reautenticação **a cada sessão cirúrgica** | **Obrigatório — FIDO2**, com segundo operador de contingência já autenticado |
| Visitante | Portal cativo (VLAN 302) | — | OTP por SMS/e-mail; validade 24 h |
| Parceiro internacional | **eduroam** (802.1X via federação) | SSO federado CAFe/eduGAIN | Obrigatório, delegado à instituição de origem |
| Dispositivo IoT (Lab 04) | Não faz 802.1X — quem faz é o **gateway** | mTLS no broker MQTT | N/A (autenticação de dispositivo, ver 6b.10) |

**Contas privilegiadas:** nominais (proibida conta genérica compartilhada), com *checkout* via PAM,
duração máxima de 8 h, gravação de sessão e revisão de acessos semestral.

---

## 6a.6 Política de acesso remoto e VPN

| Cenário | Solução | Regra |
| :--- | :--- | :--- |
| Docente / administrativo em casa | **VPN IPsec IKEv2** (concentrador como VNF no Data Center) | MFA obrigatório; **verificação de postura pelo NAC** (SO atualizado, disco cifrado, antimalware ativo) antes de atribuir a VLAN lógica |
| Administrador de rede | VPN + **bastion host** com PAM na VLAN 500 | **Split tunneling proibido.** Acesso à gerência somente a partir do bastion, nunca direto |
| Pesquisador acessando o cluster HPC | VPN → *jump host* do Lab 02 → VLAN 210 | O acesso interativo é sempre pelo caminho comum (com firewall). **Só o fluxo de dados em massa usa o caminho rápido** |
| **Parceiro internacional — pessoas** | **eduroam / CAFe** (federação) | Autenticação na instituição de origem; a EEC recebe apenas atributos (eduPersonAffiliation) |
| **Parceiro internacional — dados** | **Science DMZ com allow-list**, não VPN | Decisão explícita: uma VPN de acesso remoto reintroduziria terminação stateful no caminho e violaria o R-04. O controle é a ACL de hardware + mTLS entre DTNs |
| Fornecedor / suporte de terceiro | VPN nominal com janela temporal e gravação | Aprovação prévia do NOC; expiração automática |

**Regra transversal:** nenhum serviço administrativo é publicado diretamente na Internet. O que é
público fica na **DMZ institucional (`142.107.194.0/24`)**, atrás de WAF; o que é interno exige VPN.

---

## 6a.7 Classificação e tratamento de dados

### Níveis de classificação

| Nível | Definição | Exemplos no projeto | Controles mínimos |
| :--- | :--- | :--- | :--- |
| **N0 — Público** | Divulgação irrestrita | Site institucional, editais, publicações | Integridade (assinatura, DNSSEC), WAF |
| **N1 — Interno** | Uso institucional | Intranet, dashboards climáticos do Lab 02, e-mail comum | Autenticação, TLS, VLANs 200/203 |
| **N2 — Restrito** | Dano relevante se vazado | Dados pessoais dos 1.579 usuários, notas, folha, contratos, bases brutas de pesquisa | LGPD, criptografia em repouso, ACL *default-deny*, log de acesso, VLANs 201/202 |
| **N3 — Sensível/Crítico** | Dano grave, irreversível ou risco à vida | **Dados de saúde do Lab 03**, biometria de acesso físico, chaves criptográficas, configurações de rede | Todos os de N2 + criptografia fim-a-fim, MFA FIDO2, segregação física, trilha de auditoria imutável, HSM |

### LGPD — tratamento dos dados pessoais dos 1.579 usuários

| Exigência legal | Implementação |
| :--- | :--- |
| **Art. 6º** — finalidade, necessidade, segurança, prevenção | Coleta mínima; VLAN por finalidade; log de acesso a base pessoal |
| **Art. 37** — registro das operações de tratamento | Inventário mantido pelo DPO, revisado anualmente |
| **Art. 41** — encarregado | DPO nomeado, canal público de contato |
| **Art. 46** — medidas técnicas e administrativas | Este documento integral é o instrumento de comprovação |
| **Art. 48** — comunicação de incidente | Notificação à ANPD e aos titulares em **prazo razoável**, disparada pelo procedimento S1 (6a.9) |
| **Art. 16** — eliminação após o término do tratamento | Rotina de expurgo por classe, com registro |

### Dados de saúde do Lab 03 — sensibilidade máxima (N3)

Os dados do laboratório de cirurgia robótica são **dado pessoal sensível** (LGPD, art. 5º, II) e
**prontuário médico** (CFM). São, ainda, objeto de **transferência internacional** (Brasil ↔ EUA),
o que aciona o art. 33 da LGPD. Regras específicas e inegociáveis:

| # | Regra | Fundamento |
| :-: | :--- | :--- |
| 1 | **Pseudonimização na origem.** O fluxo que cruza a fronteira (VLANs 120 e 121) carrega apenas um **identificador opaco de caso**. Nome, CPF, prontuário e imagem identificável do paciente **nunca saem do Brasil**. A tabela de correspondência caso↔paciente permanece em base cifrada na VLAN 202, acessível apenas no campus. | LGPD art. 12 e 13; mitiga o art. 33 reduzindo o dado transferido |
| 2 | **Base legal e instrumento de transferência internacional** documentados antes do primeiro procedimento: cláusulas contratuais específicas com a instituição parceira + parecer do DPO. | LGPD art. 33, IV e art. 35 |
| 3 | **Criptografia fim-a-fim obrigatória** do vídeo cirúrgico e do canal háptico (DTLS-SRTP / SRT com AES-GCM), **independente** da criptografia de enlace. A confidencialidade não depende de nenhum elemento de rede intermediário. | LGPD art. 46; **é também o que torna a ausência de firewall irrelevante para a confidencialidade** |
| 4 | **Consentimento específico e destacado** do paciente, incluindo a menção expressa à teleoperação transnacional e ao registro do procedimento. | LGPD art. 11, I |
| 5 | **Retenção:** prontuário e registro audiovisual do ato guardados por **20 anos**; cópia em mídia *air-gapped* (LTO) com dupla custódia. | Res. CFM 1.821/2007 |
| 6 | **Trilha de auditoria imutável (WORM)** de todo acesso ao dado de saúde, retida por 5 anos e correlacionada no SIEM. | ISO 27002 8.15; CFM 2.314/2022 |
| 7 | **Vedado** o uso de dados de saúde reais em ambiente de desenvolvimento ou de simulação (VLAN 203, gêmeo digital). Somente dados sintéticos ou anonimizados. | LGPD art. 6º, III |

### Dados de pesquisa dos demais laboratórios

| Lab | Dado | Classificação | Observação |
| :-: | :--- | :-: | :--- |
| 01 | Material de chave quântica, QBER, telemetria | **N3** | Chave é ativo criptográfico: nunca sai do KMS em claro, nunca é registrada em log |
| 02 | Bases climáticas históricas, matrizes de modelo | **N1** (dado ambiental, não pessoal) | Transferência internacional **não** aciona a LGPD; exige integridade (perda zero), não sigilo. Isso é o que autoriza a *allow-list* aberta do Science DMZ para este fluxo |
| 04 | Telemetria urbana, mensagens V2X | **N2** | Placa, rota e geolocalização de veículo **são** dado pessoal. Agregação e pseudonimização obrigatórias no gateway de aplicação, antes da persistência |

---

## 6a.8 Política de backup e continuidade

**Regra 3-2-1-1:** 3 cópias, 2 mídias distintas, 1 fora do campus, **1 imutável/offline**.

| Camada | Implementação |
| :--- | :--- |
| Cópia primária | Snapshot do ambiente virtualizado do Data Center da Lapa (R-06), diário, retenção 30 dias |
| Cópia secundária | Replicação para o **campus de Perdizes** pelo enlace MAN de 1 Gbps, cifrada por IPsec |
| Cópia imutável | Object storage com *object lock* / WORM — **defesa direta contra ransomware**, que hoje ataca o backup antes de atacar o dado |
| Cópia *air-gapped* | Fita **LTO** para dados N3 (saúde do Lab 03), com dupla custódia e cofre fora do Data Center |
| Configuração de rede | Versionada em repositório a cada mudança; restauração de switch/roteador em ≤ 1 h |
| Teste de restauração | **Trimestral e documentado.** Backup não testado não conta como backup |

### RPO / RTO por classe de sistema

| Sistema | VLAN | RPO | RTO | Justificativa |
| :--- | :-: | :--- | :--- | :--- |
| Dados de saúde e sessão do Lab 03 | 120/121, 202 | **0** (replicação síncrona) | **1 h** | Risco à vida e obrigação de prontuário |
| Bancos de dados institucionais | 202 | 1 h | 4 h | Sustentam sistemas administrativos |
| Sistemas administrativos escolares | 201 | 1 h | 4 h | Impacto operacional direto |
| Intranet (e-mail, web, arquivos) | 200 | 4 h | 8 h | Degradação tolerável |
| Cluster HPC / bases do Lab 02 | 210 | 24 h | 24 h | Reprocessável a partir da base original |
| Ambiente de desenvolvimento de alunos | 203 | 24 h | 72 h | Classe 4, melhor esforço |
| Infraestrutura de rede (configs) | 500 | por mudança | 1 h | Pré-requisito de todo o resto |

**Continuidade (ISO 22301):** o campus de Perdizes é o sítio de contingência. A saída de Internet de
contingência já sai por Perdizes (contrato §7). A malha WAN completa garante que a queda de qualquer
enlace único não parte a rede. Plano de recuperação de desastres exercitado anualmente.

---

## 6a.9 Política de resposta a incidentes

**Ciclo (NIST SP 800-61r2):** preparação → detecção e análise → contenção, erradicação e recuperação →
lições aprendidas. Interlocução externa com o **CAIS/RNP**.

| Sev. | Definição | Exemplos | Tempo de resposta | Escalonamento |
| :-: | :--- | :--- | :--- | :--- |
| **S1** | Risco à vida, ou vazamento de dado sensível (N3) | Interrupção/adulteração de sessão cirúrgica; exfiltração de dados de saúde; comprometimento do KMS | **15 min** | CISO + DPO + Reitoria; **ANPD e titulares** (art. 48); parceiro internacional |
| **S2** | Indisponibilidade de serviço essencial ou comprometimento de servidor | Ransomware, DDoS volumétrico, comprometimento de host no Data Center, esgotamento do pool de chaves QKD | **1 h** | CISO + NOC |
| **S3** | Comprometimento contido de estação, malware bloqueado | Endpoint infectado, credencial vazada de usuário único | **4 h** | NOC |
| **S4** | Violação de uso aceitável, varredura, ruído | AP não homologado, varredura externa | **1 dia útil** | NOC |

### Regras especiais de contenção

1. **Regra da não interrupção clínica (crítica e vai ser perguntada).** Nenhuma ação automatizada de
   contenção — bloqueio de ACL, *shutdown* de porta, quarentena de NAC, desvio para *scrubbing* —
   pode ser aplicada às VLANs **120 e 121 com sessão cirúrgica em curso**. Para essas VLANs, a
   resposta automatizada limita-se a **alertar e isolar os demais segmentos**. A contenção do
   segmento cirúrgico é **manual**, autorizada conjuntamente pelo CISO e pelo responsável clínico.
   *Justificativa: em sistema de suporte à vida, a disponibilidade é um requisito de segurança de
   igual hierarquia à confidencialidade; um bloqueio automático equivocado é, ele próprio, o
   incidente de maior severidade possível.*
2. **Contenção automatizada nas demais VLANs de laboratório** (101, 110, 131, 210): o SIEM aciona,
   via SOAR, atualização da ACL de borda ou *blackhole* — **meta de contenção < 60 s** a partir da
   detecção. Este é o controle compensatório que substitui o bloqueio *inline*.
3. **Preservação de evidência** antes de reinstalar: imagem de memória e disco, cadeia de custódia
   registrada.
4. **Comunicação:** o DPO decide sobre notificação a titulares e à ANPD em todo incidente S1 e em
   S2 que envolva dado pessoal.

---

## 6a.10 ⭐ EXCEÇÃO FORMAL EXC-01 — Laboratórios de baixo atraso (R-04)

> Esta é a seção que resolve a premissa 2d. Ela **não** dispensa controle: ela registra um **risco
> aceito, delimitado, com controles compensatórios nomeados, dono identificado e prazo de revisão** —
> exatamente o que a ISO 27001 exige de uma exceção de política (cláusulas 6.1 e 8.3).

### Ficha da exceção

| Campo | Conteúdo |
| :--- | :--- |
| **Identificador** | **EXC-01 / POLSEG-EEC-2026** |
| **Regra excepcionada** | "Todo tráfego que cruza fronteira de confiança deve passar por inspeção *stateful* em NGFW." |
| **Escopo exato** | VLANs **101, 110, 120, 121, 131 e 210**, e apenas os fluxos registrados no Registro de Fluxo Científico. **Não** se estende às VLANs 100 (parcial), 130, nem a qualquer outra. |
| **Justificativa técnica** | Requisitos de QoS incompatíveis com inspeção *stateful*: atraso < 1 ms a < 20 ms, jitter < 1 ms a < 5 ms, perda **0% absoluto** nas Classes 1 e 3 (`04-labs-e-qos.md` §5). Ver a tabela da seção 0. |
| **Ameaça residual aceita** | Um pacote que satisfaça a ACL de borda **chega ao host**. Não há bloqueio *inline* de exploração de aplicação, de malware em trânsito nem de C2 nesses fluxos. |
| **Dono do risco** | Gestor de cada laboratório, com homologação do CSI. |
| **Revisão** | **Trimestral** pelo CSI; reavaliação obrigatória a cada novo fluxo registrado ou mudança de parceiro. |
| **Condição de revogação automática** | Detecção confirmada de comprometimento de host no escopo, ou reprovação em duas auditorias consecutivas de endurecimento. |

### Controles compensatórios (o que entra no lugar do firewall)

| ID | Controle | Camada | Custo em latência | O que cobre |
| :--- | :--- | :--- | :--- | :--- |
| **CC-01** | **ACL sem estado em hardware (TCAM)** no roteador de borda e nos switches core/leaf, *default-deny*, com allow-list de prefixos de parceiro e portas de DTN | Rede (L3/L4) | **~0** (lookup em ASIC, a taxa de linha) | Superfície de rede: nega tudo que não é fluxo científico registrado |
| **CC-02** | **IDS passivo out-of-band** (Zeek/Suricata) alimentado por **TAP óptico passivo + SPAN** — o sensor **não está em série** | Detecção | **0** (derivação, não inserção) | Visibilidade total do que passa, sem estar no caminho |
| **CC-03** | **Endurecimento de host**: imagem mínima (só o serviço da missão), CIS Benchmark, EDR, `auditd`, sem shell interativo remoto de uso geral, correção em janela de 15 dias | Host | 0 na rede | Move a defesa para onde o dado termina |
| **CC-04** | **Autenticação forte no endpoint**: 802.1X **EAP-TLS com certificado de máquina** + MFA FIDO2 para o operador; **mTLS entre DTNs** | Identidade | 0 (handshake fora do fluxo de dados) | Impede dispositivo não autorizado de sequer entrar na VLAN |
| **CC-05** | **Criptografia obrigatória em duas camadas independentes**: MACsec no enlace (linha, no ASIC) + DTLS-SRTP/SRT ou TLS na aplicação | Cripto | **0 adicional** (MACsec é *wire-speed*; a cifra de aplicação já existiria) | Confidencialidade e integridade **sem depender do perímetro** |
| **CC-06** | **Segregação estrita**: VLAN dedicada, sub-rede dedicada (`142.107.195.0/24`), tabela de roteamento separada; **sem NAT**, sem trânsito para VLAN de usuário comum | Arquitetura | 0 | Um comprometimento no Science DMZ não alcança a rede administrativa |
| **CC-07** | **Registro de Fluxo Científico (RFC-Sci)**: todo fluxo autorizado tem origem, destino, protocolo, porta, instituição, pesquisador responsável e **validade máxima de 12 meses**, aprovado pelo CSI | Governança | 0 | Transforma a allow-list num processo auditável, não num arquivo esquecido |
| **CC-08** | **Telemetria integral**: NetFlow/IPFIX com **amostragem 1:1** (viável porque são poucos fluxos, de longa duração) + **perfSONAR** para linha de base de desempenho | Detecção | 0 | Desvio de padrão em fluxo científico é altamente detectável — o tráfego é previsível |
| **CC-09** | **Contenção reativa automatizada**: SIEM → SOAR → atualização de ACL / RTBH via BGP FlowSpec, **meta < 60 s** (exceto VLANs 120/121, ver 6a.9) | Resposta | 0 no regime normal | Substitui o bloqueio *inline* por bloqueio reativo rápido |
| **CC-10** | **Superfície mínima por política**: as estações dessas VLANs não navegam, não recebem e-mail e não executam software fora do catálogo (6a.4, regra 4) | Política | 0 | **Elimina os vetores que o NGFW justamente bloquearia** |
| **CC-11** | **Auditoria e teste ativo**: varredura de vulnerabilidade mensal e teste de intrusão anual **direcionado ao Science DMZ** | Verificação | 0 | Valida que os controles acima continuam eficazes |

### O trade-off, declarado sem eufemismo

> **O que se perde:** o bloqueio *inline*. Um pacote malicioso que satisfaça a ACL chega ao host.
> **O que se ganha:** 0 µs de latência adicionada, 0 de jitter introduzido, 0 ponto de falha em série
> no caminho de suporte à vida, e 10 Gbps efetivamente entregues.
> **Como o risco é gerido:** ele é *transferido* — do perímetro para o host (CC-03), para a identidade
> (CC-04), para a criptografia (CC-05) e para a detecção rápida (CC-02, CC-08, CC-09) — e é
> *delimitado* a 6 VLANs cuja função é única e cujo conjunto de interlocutores é fechado e conhecido.
> Isso não é ausência de controle; é **escolha de controles compatíveis com o requisito de QoS**.

---

# 6b — SERVIÇOS DE SEGURANÇA

## 6b.1 Controle de acesso à rede — 802.1X, RADIUS e NAC

**Princípio:** nenhuma porta física ou SSID entrega conectividade antes de autenticar e classificar
quem se conectou. A VLAN **não** é configurada na porta — é **atribuída dinamicamente** pelo RADIUS.

| Componente | Especificação | Onde |
| :--- | :--- | :--- |
| **Autenticador** | Os 20 switches de acesso e os 53 APs 802.11ax, com 802.1X habilitado em todas as portas de usuário | Todos os locais técnicos |
| **Servidor de autenticação** | **RADIUS** (RFC 2865/3579) em **par redundante como VNF**, VLAN 500 | Data Center |
| **Repositório de identidade** | Diretório LDAP/AD institucional + PKI interna (certificados EAP-TLS) | Data Center, VLAN 201 |
| **NAC** | Perfilamento de dispositivo (DHCP fingerprint, HTTP User-Agent, MAC OUI, varredura ativa leve), verificação de postura e quarentena | VNF, VLAN 500 |
| **Métodos EAP** | **EAP-TLS** (padrão institucional), PEAP-MSCHAPv2 (legado, alunos), **MAB** apenas para dispositivos incapazes (impressoras, gateways IoT), com MAC em lista fechada | — |

### Atribuição dinâmica de VLAN — matriz de decisão do NAC

| Resultado da autenticação | VLAN atribuída | Observação |
| :--- | :---: | :--- |
| Certificado de máquina + usuário docente/pesquisador, postura OK | 31 / 100 / 110 / 120 / 130 / 300 | Conforme o grupo do diretório |
| Certificado de máquina de **estação de missão** do laboratório | **101 / 121 / 131 / 110** | Somente máquina em inventário; **nunca** por credencial de usuário isolada |
| Usuário administrativo, postura OK | 10 / 40 / 201 / 220 | — |
| Aluno autenticado, BYOD | 301 (Wi-Fi) / 20–22 (cabeado) | — |
| **Postura reprovada** (SO desatualizado, EDR inativo) | **Quarentena** | VLAN de remediação com acesso apenas ao servidor de atualização |
| Visitante | **302** | Portal cativo, isolamento de cliente, sem rota para VLANs internas |
| Parceiro internacional via **eduroam** | 300 ou 302 conforme atributo recebido | Autenticação delegada à origem |
| Dispositivo desconhecido / falha | **999 (BLACKHOLE)** | Porta bloqueada, evento ao SIEM |

**Controles complementares de porta (camada 2), em todos os switches de acesso:**
*port security* com limite de MAC, **DHCP Snooping**, **Dynamic ARP Inspection**, **IP Source Guard**,
**RA Guard e DHCPv6 Guard** (essenciais no Acadêmico 2, que é IPv6 nativo — R-03), BPDU Guard e Root
Guard (impedem que um switch pirata assuma a raiz do STP), *storm control* de broadcast/multicast.

---

## 6b.2 Segmentação — VLANs, ACLs inter-VLAN e microssegmentação

### Camada 1 — as 31 VLANs do contrato

A segmentação já está congelada em `08-parametros-congelados.md` §4. Aqui ela é lida como **controle
de segurança**: cada VLAN é um domínio de falha e um ponto de aplicação de política.

| Zona de segurança | VLANs | Postura |
| :--- | :--- | :--- |
| **Gerência** (mais confiável) | 500 | **Out-of-band**, CS6, acessível só do bastion; nenhuma rota para VLAN de usuário |
| **Servidores institucionais** | 200, 201, 202, 203, 211, 220 | Inspeção stateful + microssegmentação; 202 (BD) não aceita conexão de VLAN de usuário, só de 200/201 |
| **Laboratórios — caminho rápido** | 101, 110, 120, 121, 131, 210 | **EXC-01**: ACL de hardware, sem stateful |
| **Laboratórios — caminho comum** | 100 (parcial), 130 | NGFW + gateway de aplicação |
| **Usuários corporativos** | 10, 31, 32, 40, 300, 400 | NGFW, ACL inter-VLAN |
| **Usuários não confiáveis** | 20, 21, 22, 30, 41, 203, 301 | NGFW com filtro de conteúdo e *policing* |
| **Periféricos** | **410** (18 impressoras) | Admissão por **MAB** com MAC em lista fechada (não fazem 802.1X); NGFW e ACL inter-VLAN; sem rota para a Internet nem para a VLAN 500 |
| **Não confiável / isolada** | **302** (visitantes), **310** (IoT) | *Default-deny* total para o interior; 302 só alcança a Internet; 310 só alcança o broker |
| **Nula** | 999 | VLAN nativa dos troncos e das portas mortas; **sem SVI, sem sub-rede** |

### Camada 2 — ACLs inter-VLAN nos SVIs (distribuição e core)

Política base: **`deny ip any any` implícito, allow-list explícita.** Regras estruturais:

| # | Regra | Motivo |
| :-: | :--- | :--- |
| 1 | Nenhuma VLAN de usuário alcança a **VLAN 500** | Isolar o plano de gerência é o controle de maior retorno da rede inteira |
| 2 | **VLAN 302** (visitantes) → apenas *default gateway* → Internet. Bloqueio de RFC1918/`142.107.0.0/16` inteiro | Visitante não é usuário interno |
| 3 | **VLAN 310 / 130** (IoT) → apenas VLAN 211 (DC-EDGE), porta 8883 (MQTT/TLS) e 5684 (CoAP/DTLS) | Sensor não tem por que falar com mais nada |
| 4 | **VLAN 203** (dev de alunos) não alcança 201 nem 202 | Ambiente de aluno é hostil por definição |
| 5 | **VLAN 202** (BD) só aceita de 200, 201 e do *jump host* | Reduz o alvo mais valioso |
| 6 | **VLAN 110 → 210** liberada em ACL de hardware para as portas do escalonador HPC; nada mais | Fluxo do Lab 02, EXC-01 |
| 7 | **VLAN 101** não tem rota para a Internet nem para VLAN de usuário | PTP e controle SDN são estritamente internos |
| 8 | **VLAN 121/131** só falam com a borda internacional e com o próprio par | Classe 1, superfície mínima |
| 9 | Anti-spoofing **uRPF** e filtro **BCP38** em toda interface de borda e de acesso | Impede origem forjada |

### Camada 3 — microssegmentação no Data Center virtualizado (R-06)

O Data Center é vão livre e virtualizado; a ameaça relevante é o **movimento lateral leste-oeste**
entre VMs da mesma VLAN, que a ACL de SVI não enxerga.

| Aspecto | Solução |
| :--- | :--- |
| Mecanismo | **Firewall distribuído no hipervisor** (política aplicada na vNIC de cada VM), com regras por *workload* e não por IP |
| Modelo de política | Zero trust leste-oeste: uma VM só fala com as VMs de que depende, na porta de que depende |
| Exemplo | O servidor web (VLAN 200) alcança o BD (202) apenas em 5432/TCP; nenhuma VM alcança outra na mesma VLAN 200 |
| ⚠️ **Exceção obrigatória** | **O firewall distribuído também é stateful.** Aplicá-lo às VMs do **cluster HPC (VLAN 210)**, do **KMS (Lab 01)** e dos **DTNs** violaria o R-04 dentro do próprio Data Center. Essas VMs usam **SR-IOV/DPDK com passagem direta à NIC**, contornando o vSwitch, e sua política é aplicada em **ACL de hardware no switch leaf**. |

> **Ponto de defesa:** o R-04 não termina na borda. Ele se propaga para dentro do hipervisor. Quem
> desenha microssegmentação sem perceber isso reintroduz o firewall que a premissa proibiu, com uma
> etiqueta diferente.

---

## 6b.3 Perímetro — NGFW como VNF (o caminho comum)

Atende ao tráfego de **24 das 31 VLANs**: administrativo, acadêmico, biblioteca, Wi-Fi, VoIP,
impressoras, servidores institucionais e IoT.

| Função do NGFW | Configuração | Justificativa |
| :--- | :--- | :--- |
| Forma de implantação | **VNF** no cluster virtualizado do Data Center, em par ativo-ativo | Coerência com R-06 (DC virtualizado) e com a decisão do contrato §7 |
| Inspeção *stateful* | Tabela de estado, *default-deny* de entrada | Base do controle de perímetro |
| **IPS** | Assinaturas atualizadas diariamente, modo bloqueio no perímetro | Cobre exploração de serviço publicado |
| Controle de aplicação | Identificação em L7, bloqueio de P2P e de proxies de evasão nas VLANs 301/302 | Uso aceitável (6a.4) |
| Inspeção TLS | **Somente** para VLANs 20–22, 30, 41, 301 e após aviso aos titulares. **Nunca** em VoIP, saúde ou tráfego federado | LGPD art. 6º e proporcionalidade |
| Filtro de URL/DNS | *Sinkhole* de DNS para domínios de C2 conhecidos | Detecta host comprometido pela resolução |
| NAT / NAT64 | PAT IPv4 para os prédios IPv4; **NAT64 com o pool `142.107.36.0/24` e prefixo `64:ff9b::/96`** | Integração IPv4↔IPv6 (R-03) |
| Segmentação de zona | Zonas: `INTERNA`, `DMZ`, `WIFI`, `VISITANTE`, `IOT`, `EXTERNA` | Política legível e auditável |

> **Não confundir:** o NGFW **não** é o único caminho para a Internet do campus. Ele é o caminho do
> **tráfego comum**. O caminho científico é a Science DMZ, a seguir.

---

## 6b.4 ⭐ SCIENCE DMZ — o coração da solução (R-04)

Arquitetura de referência **ESnet Science DMZ**, adotada por praticamente toda rede acadêmica de alto
desempenho no mundo (ESnet, Internet2, GÉANT, RNP). Ela existe exatamente para o problema que a
premissa 2d descreve.

### 6b.4.1 Componentes

| # | Componente | Implementação neste projeto |
| :-: | :--- | :--- |
| 1 | **Caminho dedicado na borda** | Interface do roteador de borda ligada diretamente ao caminho internacional acadêmico (RNP/ANSP → Internet2/GÉANT, 10 Gbps), **fisicamente separada** do trânsito comercial de 2 Gbps. Não atravessa a VNF do NGFW. |
| 2 | **Aplicação de política sem estado** | ACL em **TCAM** no roteador de borda e nos switches leaf. *Wire-speed*, latência determinística, sem tabela de sessão. |
| 3 | **DTN — Data Transfer Node** | Hosts de propósito único para as transferências em massa do **Lab 02**, na sub-rede `142.107.195.0/24` (e IPv6 nativo em `20a1:db8:0:0205::/64`). Pilha TCP ajustada para alto BDP, sem serviço supérfluo. |
| 4 | **Medição de desempenho** | **perfSONAR** na Science DMZ, com testes agendados contra os pontos perfSONAR dos parceiros. Linha de base que permite provar de que lado está a degradação. |
| 5 | **Segurança fora do caminho** | **TAP óptico passivo + SPAN → sensor IDS** (Zeek/Suricata) → SIEM → SOAR. |
| 6 | **Endereçamento e roteamento próprios** | `142.107.195.0/24` anunciado pelo roteador de borda; sem NAT; IPv6 nativo fim a fim para o Acadêmico 2 (R-03). |

### 6b.4.2 A ACL sem estado — como se filtra sem tabela de sessão

O ponto técnico que a banca vai testar: **como se permite tráfego de retorno sem manter estado?**
Resposta: casando **bits de flag TCP** em hardware, não sessões em memória.

```
! ---- Ingresso da borda internacional para a Science DMZ (IPv4) ----
ip access-list extended SCIENCE-DMZ-IN
 ! 1. Anti-spoofing: nada com origem interna pode chegar de fora
 deny   ip 142.107.0.0 0.0.255.255 any
 ! 2. Fluxo RFC-Sci-002: parceiro climático -> DTN do Lab 02 (GridFTP/HTTPS)
 permit tcp <prefixo-parceiro-A> host 142.107.195.11 range 50000 51000
 permit tcp <prefixo-parceiro-A> host 142.107.195.11 eq 443
 ! 3. Fluxo RFC-Sci-004: retorno de sessoes iniciadas por nos, SEM estado:
 !    casa apenas segmentos com ACK/RST setados -> nao abre conexao nova
 permit tcp <prefixo-parceiro-A> host 142.107.195.11 established
 ! 4. Fluxo RFC-Sci-007: video cirurgico e canal haptico (UDP, DTLS-SRTP)
 permit udp host <PoP-parceiro-EUA> host 142.107.195.21 range 30000 30100
 permit udp host <PoP-parceiro-EUA> host 142.107.195.22 range 30200 30210
 ! 5. Medicao
 permit tcp <perfsonar-parceiros> host 142.107.195.5 eq 861
 permit icmp <perfsonar-parceiros> host 142.107.195.5 echo
 ! 6. Negacao final explicita, com log amostrado para o SIEM
 deny   ip any any log-input
!
interface <borda-internacional>
 ip access-group SCIENCE-DMZ-IN in
 ip verify unicast source reachable-via rx      ! uRPF estrito
 no ip redirects
```

Regras de engenharia da ACL:

| Regra | Valor | Motivo |
| :--- | :--- | :--- |
| Tamanho máximo | **≈ 200 ACEs** | Tem de caber na TCAM do roteador de borda; ACL que "estoura" a TCAM cai para processamento em software e destrói a latência — o erro clássico que anularia todo o projeto |
| Ordenação | Fluxos de maior volume primeiro | Reduz profundidade média de casamento |
| Origem das entradas | **Somente** RFC-Sci aprovados (CC-07) | Nenhuma ACE existe sem dono e sem prazo |
| Revisão | Trimestral; ACE vencida é removida automaticamente | Evita a "ACL fóssil" |
| IPv6 | ACL espelhada em `ipv6 access-list SCIENCE-DMZ-IN-V6`, obrigatória — o Acadêmico 2 é **IPv6 nativo** (R-03) | Esquecer o IPv6 aqui é abrir a rede inteira |

### 6b.4.3 Detecção fora do caminho

| Elemento | Especificação |
| :--- | :--- |
| **Derivação óptica** | **TAP óptico passivo** (divisor 90/10) nas fibras da borda internacional e da rota Acadêmico 2 ↔ Data Center. Componente **passivo**: não tem software, não tem estado, não falha em série — se o sensor morrer, o tráfego científico nem percebe |
| SPAN complementar | Espelhamento nos switches leaf para o tráfego leste-oeste VLAN 110 ↔ 210 |
| **Sensor** | Zeek (análise de protocolo e geração de metadados) + Suricata (assinaturas), em VM com **SR-IOV** e NIC 2×25G, agrupamento por fluxo entre múltiplos *workers* |
| Volume | A 10 Gbps não se guarda payload. Guardam-se **logs de conexão do Zeek** (conn.log, ssl.log, x509.log, files.log) e **IPFIX 1:1** |
| Detecção característica | Fluxo científico é **previsível**: mesmos pares, mesmas portas, mesmo perfil de volume, mesmos horários. Qualquer conexão nova é anomalia de alta confiança — a taxa de falso positivo aqui é muito menor do que numa rede de usuários |
| **Resposta** | SIEM correlaciona → SOAR aplica ACE de bloqueio ou **RTBH via BGP FlowSpec** no roteador de borda. **Meta: detecção → contenção em < 60 s**, com a exceção clínica de 6a.9 |

### 6b.4.4 Comparação honesta dos dois caminhos

| Critério | Caminho comum (NGFW VNF) | Science DMZ (EXC-01) |
| :--- | :--- | :--- |
| Latência adicionada | Centenas de µs a alguns ms, **variável** | **~0, determinística** |
| Jitter introduzido | Sim, proporcional à carga e à inspeção | **Não** |
| Vazão sustentada | Limitada pelo DPI da VNF | **Taxa de linha (10 Gbps)** |
| Ponto de falha em série | Sim (mitigado por par HA) | **Não** |
| Bloqueio *inline* de exploração | **Sim** | Não — substituído por CC-02/CC-09 (contenção < 60 s) |
| Inspeção de conteúdo | Sim (quando não cifrado) | Não — mas o tráfego é **cifrado ponta a ponta** de qualquer modo |
| Aplicável a | 23 VLANs, tráfego geral | 6 VLANs, fluxos registrados |

---

## 6b.5 Detecção — IDS/IPS, SIEM e telemetria de fluxo

| Serviço | Implementação | Cobertura |
| :--- | :--- | :--- |
| **IPS inline** | Módulo do NGFW VNF | Apenas o caminho comum |
| **IDS passivo** | Zeek + Suricata, TAP/SPAN | Science DMZ, borda internacional, leste-oeste do DC |
| **SIEM** | VNF com armazenamento dedicado; retenção **90 dias online, 1 ano em arquivo, 5 anos** para trilhas N3 | Todo o campus |
| **NetFlow / IPFIX** | Amostragem **1:1000** nas VLANs de usuário (volume alto, fluxos curtos) e **1:1** nas VLANs de laboratório (poucos fluxos, longa duração) | Todo o campus |
| **Telemetria de rede** | gNMI/streaming telemetry dos switches na VLAN 500; contadores de erro, descarte e ocupação de fila **por classe DiffServ** | Todo o campus |
| **UEBA / anomalia** | Linha de base por VLAN; alerta em desvio de volume, de destino ou de horário | Foco nas VLANs 100–131 e 200–211 |

### Fontes obrigatórias de log no SIEM

RADIUS/NAC (toda autenticação e toda atribuição de VLAN) · NGFW (sessões negadas e permitidas) ·
IDS · logs de ACL de borda (`log-input` amostrado) · syslog de switches e roteadores · **KMS do
Lab 01 (QBER, entrega de chave, esgotamento de pool)** · controle de acesso físico e CFTV ·
autenticação de aplicação e SSO · hipervisor e orquestrador · **trilha de acesso a dado de saúde
(N3, imutável)**.

### Casos de correlação de alto valor (regras de detecção)

| # | Cenário correlacionado | Severidade |
| :-: | :--- | :-: |
| 1 | Credencial autentica no Wi-Fi da Lapa e, em < 10 min, na VPN a partir de outro país | S2 |
| 2 | **QBER do Lab 01 sobe acima de 11% sem manutenção agendada** → possível interceptação no canal quântico | **S1** |
| 3 | Host da VLAN 110 abre conexão para destino fora da allow-list do RFC-Sci | S2 |
| 4 | Gateway IoT (VLAN 310) gera tráfego de saída acima de 3σ da linha de base → possível recrutamento em botnet | S2 |
| 5 | Acesso a dado de saúde (N3) fora do horário do procedimento agendado | S1 |
| 6 | Porta de switch em local técnico muda de MAC + sensor de abertura do rack dispara | S2 |
| 7 | Anúncio BGP de prefixo mais específico do `142.107.0.0/16` por outro ASN | S1 |

---

## 6b.6 Criptografia — MACsec, IPsec e TLS

| Camada | Tecnologia | Escopo | Cifra | Observação |
| :--- | :--- | :--- | :--- | :--- |
| **L2 — enlace de campus** | **MACsec (IEEE 802.1AE)** | 4 rotas de backbone de campus (incl. o LAG 2×10G Acadêmico 2 ↔ DC), a fibra dos jardins e os enlaces leaf-spine-core do DC | **GCM-AES-256**, e **GCM-AES-XPN-256** nos enlaces ≥ 10 Gbps | XPN usa número de pacote de 64 bits: a 10/100 Gbps o PN de 32 bits se esgotaria em minutos, forçando rechaveamento constante |
| **L3 — WAN** | **IPsec IKEv2** (ESP, modo túnel) | Os 3 enlaces MAN entre Lapa, Perdizes e Vila Mariana | AES-256-GCM; IKE com **grupo híbrido X25519 + ML-KEM-768 (RFC 9370)** | Metro Ethernet/MPLS da concessionária é rede de terceiro — cifrar é obrigatório, não opcional |
| **L4/L7 — aplicações** | **TLS 1.3** / **mTLS** | Todos os serviços; mTLS entre DTNs, entre gateways IoT e broker, e no acesso ao KMS | AEAD apenas; TLS ≤ 1.1 desabilitado | HSTS, DNSSEC e DANE/CAA nos domínios públicos |
| **Mídia crítica** | **DTLS-SRTP / SRT com AES-GCM** | Vídeo cirúrgico (VLAN 120) e canal háptico (VLAN 121) | AES-256-GCM | **Ponto-chave:** a confidencialidade do dado de saúde **não depende de nenhum elemento de rede**, o que é precisamente o que autoriza a ausência de firewall |
| **Em repouso** | Criptografia de volume + de banco | Dados N2 e N3, backups | AES-256 | Chaves no HSM |

**Por que MACsec e não apenas cifra de aplicação:** as 4 rotas de campus passam por **caixas de
passagem subterrâneas** (6b.11). Um TAP físico nessas caixas capturaria todo o backbone. O MACsec
cifra na PHY, a taxa de linha, **sem adicionar latência mensurável** — é o único mecanismo de
confidencialidade compatível com o R-04 no enlace.

---

## 6b.7 ⭐⭐ PONTO DE INOVAÇÃO — QKD como serviço de segurança da própria infraestrutura

> **A tese:** o Lab 01 pesquisa distribuição quântica de chaves. Em vez de a pesquisa ser apenas
> consumidora de rede, **o KMS do Lab 01 passa a ser o provedor de material de chave do MACsec e do
> IPsec do campus**. A pesquisa vira produção. Este é o ponto de inovação mais forte do projeto
> (`08-parametros-congelados.md` §7).

### 6b.7.1 Arquitetura física do canal quântico

| Elemento | Especificação | Coerência com o projeto |
| :--- | :--- | :--- |
| Meio | **1 par de fibras escuras** do cabo **OS2 12F** da rota Acadêmico 2 → Data Center (110 m lineares / 151,2 m de cabo) | O cabo tem 12 fibras (D-06); nessa rota **4 estão ativas** (o LAG de 2 × 10G exige um par por membro), restando **8 escuras** já lançadas e pagas. O canal quântico **não exige obra nova** |
| Por que fibra escura e não WDM | Fótons únicos são destruídos pelo **espalhamento Raman** dos canais clássicos de alta potência na mesma fibra | A coexistência clássico/quântico por WDM é **objeto de pesquisa** do Lab 01 (`04-labs-e-qos.md` §1), não premissa de produção |
| Distância | 151 m — **duas ordens de grandeza abaixo** das bobinas de 20–100 km que o Lab 01 usa em bancada | A taxa de chave secreta em distância tão curta é altíssima; o enlace de produção é o caso fácil do laboratório |
| Protocolo | **BB84 com estados isca (decoy-state)**, geradores de fótons por laser atenuado e detectores SPAD | Infraestrutura já listada no Lab 01 |
| Métrica de saúde | **QBER ≤ 11%** (métrica de fidelidade primária do Lab 01) | Acima disso a chave é descartada — e o evento vira **alerta de segurança S1** |
| Topologia | **Nó confiável (trusted node)** no Data Center: o KME do DC recebe chave por QKD do Lab 01 e a **retransmite** para os demais enlaces de campus pelos canais já protegidos por MACsec | Modelo dos casos reais (SECOQC, Tokyo QKD Network). **Assunção declarada:** a segurança dos enlaces retransmitidos reduz-se à confiança no KME do DC, que é protegido por HSM e por segurança física de sala cofre |

### 6b.7.2 Como a chave chega ao equipamento de rede — a cadeia completa

```
 [ Emissor QKD ]===fibra escura OS2, 151 m===[ Receptor QKD ]
   Lab 01, Acad.2 2o andar                      Data Center
        |                                            |
        +--> [ KMS / KME ]  <--- ETSI GS QKD 014 --->[ KME do DC ]
                  |   API REST sobre mTLS
                  v
        [ Agente de chaves ]  (roda no controlador SDN ONOS do Lab 01, no DC)
                  |   NETCONF/YANG ou gNMI sobre mTLS, na VLAN 500 (out-of-band)
                  v
        [ Switches core / distribuicao / leaf ]  --> instala CAK/CKN
                  |
                  v
              MKA (IEEE 802.1X-2010) deriva o SAK  -->  MACsec GCM-AES-XPN-256
```

| Etapa | Mecanismo | Detalhe técnico |
| :-: | :--- | :--- |
| 1 | **Entrega da chave pelo KMS** | **ETSI GS QKD 014** (API REST de entrega de chave). O consumidor é um SAE (*Secure Application Entity*) com `SAE_ID` próprio. `GET /api/v1/keys/{slave_SAE_ID}/enc_keys?number=1&size=256` devolve `{key_ID, key}`; o par remoto obtém a mesma chave com `POST .../dec_keys` informando o `key_ID`. Transporte: **HTTPS com mTLS** e certificado emitido pela PKI interna |
| 2 | **Autorização** | Cada enlace MACsec é um par de SAEs registrado no KMS. Um SAE só pode requisitar chave para os pares que constam da sua política — **menor privilégio aplicado ao material de chave** |
| 3 | **Tradução para o equipamento** | Switches não falam ETSI 014. Um **agente de chaves** roda no **controlador SDN do Lab 01 (ONOS/OpenDaylight)**, já previsto na infraestrutura, e instala o par **CAK/CKN** via **NETCONF/YANG** ou **gNMI**. *Fechamento elegante: a sinalização desse agente é exatamente o tráfego da **VLAN 101 (Classe 1, EF)** — a VLAN que provisiona as chaves é a VLAN que o próprio Lab 01 gera* |
| 4 | **Do CAK ao SAK** | O **MKA** (MACsec Key Agreement, IEEE 802.1X-2010) usa o CAK de 256 bits para derivar o **SAK**, que é a chave que efetivamente cifra os quadros. O SAK é rotacionado pelo próprio MKA por esgotamento de número de pacote ou por mudança de membro |
| 5 | **Instalação sem interrupção** | O MKA faz *rollover* de CAK **hitless**: a nova associação é instalada e comutada atomicamente, **sem descarte de quadro**. Isso é obrigatório — a rota Acadêmico 2 ↔ DC carrega a Classe 1, com perda 0% absoluto |
| 6 | **IPsec na WAN** | A chave QKD entra no IKEv2 como **PPK (Post-quantum Preshared Key, RFC 8784)**, misturada em `SK_d`, **complementando** — nunca substituindo — o *key exchange* híbrido X25519 + ML-KEM-768. Assim, mesmo que a criptografia assimétrica seja quebrada no futuro, o tráfego gravado hoje permanece protegido (*harvest-now-decrypt-later*) |
| 7 | **Higiene do material de chave** | A chave nunca é registrada em log, nunca é persistida em disco fora do HSM, existe em memória bloqueada (`mlock`) e é apagada com sobrescrita após o uso. O KMS mantém trilha do `key_ID` e do consumidor, **jamais do valor** |

### 6b.7.3 Taxa de renovação e orçamento de chave

| Grupo de enlaces | Qtd. de associações (CA) | Período de renovação do CAK | Consumo |
| :--- | ---: | :--- | ---: |
| Rota Acadêmico 2 ↔ DC (LAG 2×10G — carrega Classes 1, 2 e 3) | 2 | **60 s** | 8,53 bit/s |
| Demais rotas de campus (Administrativo, Acadêmico 1, Biblioteca, jardins) e malha leaf-spine-core do DC | 12 | **3.600 s (1 h)** | 0,85 bit/s |
| IPsec WAN (PPK, 3 túneis) | 3 | **28.800 s (8 h)** | 0,03 bit/s |
| **Total** | **17** | — | **≈ 9,4 bit/s** |

> **A conta que fecha o argumento:** o consumo total é de **~9,4 bit/s** de material de chave. Um enlace
> BB84 decoy-state em 151 m de fibra entrega tipicamente **dezenas de kbit/s** de chave secreta.
> **Mesmo assumindo o pior caso pessimista de 1 kbit/s, a margem é superior a 100×.** O canal quântico
> do Lab 01 é largamente suficiente para chavear o campus inteiro — e ainda sobra taxa para a pesquisa.

**Reserva (key pool):** o KMS mantém **10.000 chaves de 256 bits (320 kB)** em cofre respaldado por
HSM. Consumo em regime: ~2,2 chaves/min → **autonomia de aproximadamente 75 horas (≈ 3 dias)** sem
canal quântico. Isso cobre, com folga, uma manutenção de fibra ou uma parada do laboratório.

### 6b.7.4 O que acontece se o canal quântico cair — máquina de estados

Esta é a pergunta que a banca vai fazer. **A resposta nunca é "a rede fica em claro".**

| Estado | Gatilho | Comportamento do KMS e da rede | Alerta |
| :--- | :--- | :--- | :-: |
| 🟢 **VERDE** | QBER ≤ 11% e pool > 60% | Chave QKD fresca, renovação no período nominal (60 s / 1 h / 8 h) | — |
| 🟡 **AMARELO** | Canal indisponível (manutenção, corte de fibra) **ou** pool entre 20% e 60% | KMS serve **do pool**. Renovação da rota crítica estendida de 60 s → 300 s para preservar reserva. Nada mais muda | S3 ao NOC; aciona o Lab 01 |
| 🟠 **LARANJA** | Pool < 20% | **Racionamento**: só as 2 CAs da rota Acadêmico 2 ↔ DC continuam com chave QKD. As outras 15 migram para CAK derivado de **EAP-TLS (802.1X)** com a PKI interna | S2; NOC abre incidente |
| 🔴 **VERMELHO** | Pool esgotado **ou** KMS indisponível | **Fallback automático total e *hitless*:** MACsec passa a usar CAK via **MKA/EAP-TLS**; IPsec passa a **IKEv2 híbrido X25519 + ML-KEM-768** sem PPK. **O enlace continua cifrado com GCM-AES-256. Em nenhum estado o enlace cai para texto claro.** | S2 |
| ⚫ **ALERTA DE INTERCEPTAÇÃO** | **QBER > 11% sem manutenção agendada** | O KMS **para de emitir** chave derivada daquele lote e **descarta** o material suspeito. Rede migra ao estado VERMELHO. Dispara inspeção física da rota e das caixas de passagem | **S1 — CSIRT** |

> **A vantagem que só a física oferece:** num enlace clássico, um TAP óptico bem-feito é
> **indetectável**. No canal quântico, medir o fóton **necessariamente** perturba o estado e eleva o
> QBER. **A degradação do serviço é, ela própria, o detector de intrusão.** O Lab 01 não fornece
> apenas chave: fornece **evidência física de integridade do meio**.

### 6b.7.5 Limites declarados (honestidade técnica que a banca valoriza)

| Limite | Consequência assumida |
| :--- | :--- |
| O QKD cobre o **campus da Lapa**, não a MAN/WAN | Os enlaces para Perdizes e Vila Mariana passam por Metro Ethernet da concessionária, com **regeneração óptico-elétrica-óptica**, que destrói o estado quântico. Para eles usa-se PPK a partir do material QKD relançado sobre o túnel já estabelecido, mais criptografia **pós-quântica clássica (ML-KEM-768)** — a proteção é computacional, não incondicional |
| O modelo é de **nó confiável** | A segurança dos 15 enlaces retransmitidos depende da integridade do KME do Data Center. Mitigação: HSM FIPS 140-3 nível 3, sala cofre, dupla custódia, trilha imutável |
| O agente de chaves manipula chave em claro em memória | Mitigação: VM endurecida e dedicada, atestação de integridade, autorização por SAE por enlace (compromisso é **limitado** aos enlaces daquele SAE), e o MACsec não dá acesso retroativo ao tráfego passado |
| Roadmap | Repetidores quânticos e coexistência WDM são pesquisa ativa do Lab 01. Quando maduros, estendem o QKD à MAN metropolitana — **o campus vira o primeiro cliente da própria pesquisa** |

---

## 6b.8 AAA, identidade e federação

| Serviço | Implementação | Alcance |
| :--- | :--- | :--- |
| **Diretório central** | LDAP/AD como fonte única de identidade dos 1.579 usuários; provisionamento e **desprovisionamento automáticos** no desligamento | Todos |
| **SSO** | SAML 2.0 / OpenID Connect para todas as aplicações institucionais | Todos |
| **AAA de rede** | RADIUS (autenticação e autorização) + *accounting* completo ao SIEM | Todos |
| **AAA de equipamento** | TACACS+ para o login administrativo em switches e roteadores, com **autorização por comando** e log integral | NOC |
| **PKI interna** | CA raiz **offline**, CA emissora online respaldada por **HSM**. Emite certificados de usuário (EAP-TLS), de máquina, de servidor (mTLS) e de dispositivo (gateways IoT) | Todos |
| **eduroam** | SSID institucional com 802.1X; usuário da EEC autentica em qualquer instituição do mundo e vice-versa, via hierarquia de proxies RADIUS | **Parceiros internacionais** — atende diretamente ao R-09 |
| **CAFe / eduGAIN** | Federação de identidade acadêmica: o parceiro internacional acessa serviços da EEC com a credencial da instituição dele; a EEC recebe **apenas atributos** (`eduPersonAffiliation`, `eduPersonEntitlement`), **nunca a senha** | Parceiros dos Labs 02 e 03 |

> **Por que a federação é um controle de segurança e não só uma comodidade:** sem ela, cada
> colaboração internacional exigiria criar contas locais para pesquisadores estrangeiros — contas que
> ninguém desativa quando o projeto acaba. A federação **elimina a conta órfã**, que é uma das
> principais causas de comprometimento em ambiente acadêmico.

---

## 6b.9 Proteção de serviços expostos

| Serviço | Ameaça | Controle | Onde |
| :--- | :--- | :--- | :--- |
| **Anti-DDoS volumétrico** | Saturação do enlace de 2 Gbps de Internet | **Serviço de *scrubbing* da operadora** (upstream), acionado por sinalização; + **RTBH e BGP FlowSpec** no roteador de borda | Operadora + borda |
| | | ⚠️ Um appliance local **não resolve** ataque volumétrico: se o link já saturou, o appliance está do lado errado do gargalo. A mitigação **tem** de ser upstream | — |
| | | **Regra crítica:** o caminho internacional acadêmico (RNP/ANSP) **não é desviado para scrubbing** em regime normal — isso reintroduziria latência e violaria o R-04. Desvio das VLANs 120/121 exige autorização manual (6a.9) | — |
| **Web institucional** (DMZ `142.107.194.0/24`) | OWASP Top 10, injeção, XSS | **WAF** como VNF em frente à DMZ, com *rate limiting* e proteção de bot | DC |
| **E-mail** | Phishing, spoofing, malware | Gateway de e-mail seguro: antispam, antimalware, *sandbox* de anexo; **SPF + DKIM + DMARC em `p=reject`** no domínio institucional | DC / DMZ |
| **DNS** | Envenenamento de cache, exfiltração por DNS | **DNSSEC** nas zonas autoritativas; resolvedor recursivo interno com RPZ e *sinkhole*; DNS64 associado ao NAT64 | DC |
| **Roteamento BGP** | Sequestro de prefixo do `142.107.0.0/16` | **RPKI com ROA** publicado para o `/16` e o ASN próprio; validação de origem; **TCP-AO ou MD5** nas sessões; `max-prefix` com os provedores | Borda |
| **Plano de controle** | Ataque de exaustão à CPU do roteador | **CoPP** (Control Plane Policing); ACL de recepção; `ttl-security` no BGP | Borda e core |
| **Sincronismo** | Spoofing de NTP/PTP (adultera carimbo de tempo e trilha de auditoria) | NTP autenticado com fontes internas redundantes; **PTP confinado à VLAN 101**, com ACL restringindo ao *grandmaster* e MACsec no enlace | Campus |
| **VoIP (VLAN 400)** | Fraude de tarifação, escuta | SIP sobre TLS + **SRTP**; VLAN de voz separada; bloqueio de registro fora da VLAN 400 | Campus |

---

## 6b.10 Segurança de IoT — Lab 04 (milhares de dispositivos de baixa capacidade)

**O problema, dito claramente:** o Lab 04 introduz **milhares de dispositivos** (sensores urbanos,
nós V2X, medidores) que não têm CPU para TLS pesado, não suportam 802.1X, raramente recebem correção
de firmware e vivem 10 anos em campo. É a maior superfície de ataque do campus **em número de
dispositivos**, e o precedente histórico (Mirai) mostra que o risco não é o dado do sensor — é o
sensor virar arma.

### Princípio arquitetural: o dispositivo nunca toca a rede IP institucional

```
[ milhares de sensores ]--LoRaWAN / NB-IoT / BT5-->[ Gateway (teto) ]--Ethernet 1GbE-->[ VLAN 310 ]
   AES-128 nativo do radio            802.1X EAP-TLS com certificado do gateway            |
                                                                                            v
                                                     [ Gateway de aplicacao: broker MQTT com mTLS e ACL por topico ]
                                                                       VLAN 211 (DC-EDGE)   |
                                                                                            v
                                                          [ TimescaleDB / InfluxDB / Flink ]  VLAN 211
```

| Camada | Controle | Detalhe |
| :--- | :--- | :--- |
| **Rádio** | Criptografia nativa da tecnologia | **LoRaWAN 1.1**: AES-128 com `NwkSKey`/`AppSKey` distintos e *Join Server* dedicado; **OTAA obrigatório, ABP proibido** (ABP tem chave estática e sem proteção antirreplay). **NB-IoT**: autenticação mútua AKA pelo SIM/eSIM na rede da operadora. **BT5**: LE Secure Connections com ECDH P-256, pareamento fora de banda |
| **Identidade do dispositivo** | Certificado ou chave de dispositivo única, provisionada em fábrica ou no comissionamento | **Proibida chave compartilhada entre dispositivos** — é o erro que transforma um comprometimento em comprometimento de frota |
| **Gateway** | É **ele** quem se autentica na rede: **802.1X EAP-TLS com certificado de máquina**, entrando na **VLAN 310** | O dispositivo de baixa capacidade não precisa saber nada de 802.1X |
| **Segmentação** | **VLAN 310 (IOT-CAMPUS)** e **VLAN 130 (LAB04-IOT)** com ACL *default-deny*; saída permitida **apenas** para VLAN 211, portas 8883/TCP (MQTT sobre TLS) e 5684/UDP (CoAP sobre DTLS) | Um gateway comprometido **não alcança** servidor, banco de dados nem Internet aberta |
| **Isolamento intra-VLAN** | *Private VLAN* / *port isolation* entre gateways | Sensor comprometido não conversa com outro sensor: bloqueia a propagação em rede sensora densa |
| **Anti-DDoS de saída** | *Rate limit* e *storm control* por porta de gateway, dimensionados pela linha de base (a vazão IoT é estável e previsível) | Impede que a frota da EEC seja usada como origem de ataque — **responsabilidade externa, não só proteção própria** |
| **Gateway de aplicação** | **Broker MQTT com mTLS e ACL por tópico**: cada dispositivo publica **somente** no seu tópico e não assina nada | O dispositivo nunca fala com o banco. O broker é a única fronteira, e é ela que valida, normaliza e limita |
| **Ciclo de vida** | Inventário completo; **firmware assinado** e atualização OTA autenticada; revogação de certificado; **data de fim de vida registrada** | Dispositivo sem suporte de firmware é retirado, não "tolerado" |
| **Privacidade (LGPD)** | Pseudonimização e agregação **no gateway**, antes da persistência | Telemetria de trânsito e V2X contém localização de veículo = **dado pessoal** |
| **V2X (VLAN 131, Classe 1, EF)** | **Segurança na mensagem, não no perímetro**: assinatura **ECDSA** com certificados de curta duração e **pseudônimos rotativos** (modelo IEEE 1609.2) | Alerta V2X exige < 10 ms e perda 0% — **é impossível inspecioná-lo em linha**. A integridade e a autenticidade viajam **dentro** da mensagem. Este é o mesmo raciocínio do EXC-01, aplicado à camada de aplicação |

> **Coerência com o R-04:** a VLAN **130** é Classe 4 / AF11 — não tem requisito de baixo atraso, logo
> **passa** pelo NGFW normalmente. Só a VLAN **131** (V2X, EF) recebe a exceção. O controle acompanha
> o requisito, não o rótulo "laboratório".

---

## 6b.11 Segurança física

| Ativo | Ameaça | Controle |
| :--- | :--- | :--- |
| **Data Center** (vão livre, sem divisórias — R-06) | Acesso indevido ao núcleo de tudo | **Sala cofre** com dupla autenticação (cartão + biometria), **eclusa/mantrap**, CFTV com 90 dias de retenção, detecção precoce de fumaça (VESDA), supressão por agente limpo, energia com no-break e grupo gerador, controle de temperatura e umidade. **Todo evento de acesso é enviado ao SIEM** e correlacionado com eventos de rede (regra #6 de 6b.5) |
| **Racks de servidores e do KMS** | Acesso ao HSM e ao material de chave | Racks trancados com **dupla custódia**; HSM em gaveta com lacre; abertura registrada |
| **18 locais técnicos** (1 por andar) | Ponto de acesso não vigiado à rede — o vetor mais subestimado | Rack fechado com **fechadura eletrônica com log**, **sensor de abertura reportando à VLAN 500**, sem tomada de rede exposta na parede, portas livres do switch em **VLAN 999** e administrativamente desligadas |
| **Caixas de passagem subterrâneas** (4 rotas de campus, 484,8 m de fibra) | **TAP óptico** no backbone — captura de todo o tráfego entre prédios | (1) Tampas com fechadura e **sensor de abertura**; (2) **MACsec fim a fim**, que torna o TAP inútil mesmo se bem-sucedido; (3) monitoramento de **potência óptica no DIO** e OTDR periódico — um divisor introduz perda de inserção detectável; (4) **no par de fibra quântica, o tapping eleva o QBER e é fisicamente detectável** (6b.7.4) |
| **APs externos dos jardins** (8 postes de 4 m) | Furto, adulteração, acesso à porta Ethernet | Caixa hermética lacrada, fixação antifurto, **alimentação por fibra + conversor + PoE** (não há cobre longo exposto), porta com 802.1X e MACsec quando suportado |
| **Estações de missão dos laboratórios** | Adulteração física, dispositivo USB malicioso | Sala com controle de acesso por cartão, **bloqueio de porta USB por política**, *Secure Boot* e disco cifrado |
| **Descarte** | Vazamento por mídia descartada | Destruição física certificada de discos e fitas; registro de descarte |

---

## 6b.12 Backup e disponibilidade (implementação técnica)

| Mecanismo | Implementação |
| :--- | :--- |
| Snapshots do ambiente virtualizado | Consistentes com aplicação, diários, retenção 30 dias, no cluster do DC (R-06) |
| Replicação entre campi | Assíncrona para **Perdizes** pelo enlace MAN de 1 Gbps, cifrada por IPsec; **síncrona** apenas para os volumes N3 do Lab 03 |
| Imutabilidade | *Object lock* / WORM na cópia secundária — anti-ransomware |
| *Air gap* | Fita **LTO** para dados N3, cofre externo, dupla custódia |
| Redundância de rede | 2 switches core em **VRRP + OSPF**; malha **leaf-spine**; **LAG 2×10G** Acadêmico 2 ↔ DC; malha WAN completa entre os 3 campi; **multi-homing internacional em cabos submarinos distintos** (Lab 03) |
| Redundância de serviços de segurança | RADIUS, NGFW VNF, SIEM e KMS em par redundante; **modo de falha do 802.1X definido**: em queda total do RADIUS, portas críticas caem para VLAN de acesso restrito com log, **jamais para acesso pleno** |
| Verificação | Teste de restauração **trimestral**; simulação de desastre **anual**; exercício de mesa de resposta a incidente semestral |

---

# 6c — EQUIPAMENTOS DE SEGURANÇA

## 6c.1 Tabela geral

**Legenda de tipo:** 🔩 **Físico** (appliance dedicado) · ☁️ **NFV/VNF** (função virtualizada no cluster
do Data Center, coerente com o R-06) · 🌐 **Serviço** (contratado de terceiro) · 🔀 **Híbrido**.

| # | Equipamento / Função | Tipo | Função | Localização | Justificativa técnica |
| :-: | :--- | :-: | :--- | :--- | :--- |
| 1 | **NGFW** (firewall de próxima geração, com IPS, controle de aplicação, filtro de URL, NAT/NAT64) | ☁️ **NFV** | Perímetro e política inter-zona do **tráfego comum** (23 VLANs) | Cluster virtualizado do Data Center, par ativo-ativo | R-06 exige DC virtualizado; a carga do tráfego comum (dezenas de Mbps agregados de Classe 4) cabe folgadamente numa VNF. Virtualizar dá elasticidade e *snapshot* de política |
| 2 | **Roteador de borda com ACL em hardware** | 🔩 **Físico** | Encaminhamento em hardware, **LLQ**, ACL em **TCAM**, uRPF, CoPP, BGP FlowSpec/RTBH | Data Center, borda do campus | **Não pode ser virtual.** O requisito do Lab 03 é *hardware-based packet forwarding* com LLQ; a filtragem sem estado do Science DMZ precisa de TCAM a taxa de linha. Este é o equipamento que **substitui o firewall** para as 6 VLANs do EXC-01 |
| 3 | **TAP óptico passivo** (divisor 90/10) | 🔩 **Físico** | Derivar cópia do tráfego para o IDS **sem estar em série** | Borda internacional + rota Acadêmico 2 ↔ DC | Componente **passivo**: sem software, sem estado, sem modo de falha que afete o tráfego. É o que permite ver 10 Gbps de tráfego científico sem tocar em 1 µs de latência |
| 4 | **Sensor IDS out-of-band** (Zeek + Suricata) | ☁️ **NFV** (VM com SR-IOV, NIC 2×25G) | Análise passiva, geração de metadados e assinaturas | Data Center, alimentado por TAP e SPAN | Está **fora do caminho**: pode ser virtual sem risco de virar gargalo. SR-IOV para dar taxa de captura sem passar pelo vSwitch |
| 5 | **IPS inline** | ☁️ **NFV** (módulo do NGFW) | Bloqueio de exploração **no caminho comum** | Data Center | Só existe onde o bloqueio *inline* é aceitável — **nunca** nas VLANs do EXC-01 |
| 6 | **Servidor RADIUS + NAC** | ☁️ **NFV** (par redundante) | 802.1X, perfilamento, postura, VLAN dinâmica, portal de visitantes | Data Center, VLAN 500 | Carga é de transações de autenticação, não de encaminhamento — perfil ideal para NFV. Redundância obrigatória: sem RADIUS, ninguém entra na rede |
| 7 | **PKI interna** (CA raiz offline + CA emissora) | 🔀 **Híbrido** (VNF + HSM) | Emissão de certificados EAP-TLS, mTLS, de máquina e de dispositivo IoT | Data Center; **raiz offline em cofre** | A CA emissora pode ser VNF; a **chave privada não pode existir dentro de uma VM** |
| 8 | **HSM** (Hardware Security Module) | 🔩 **Físico** | Raiz de confiança: chaves da CA, chaves do KMS, chaves de criptografia em repouso | Data Center, rack lacrado | **Impossível virtualizar.** Exige **FIPS 140-3 nível 3**: resistência física à violação e não exportabilidade da chave. Uma chave raiz em VM é uma chave copiável |
| 9 | **⭐ KMS / KME do Lab 01 (QKD)** | 🔀 **Híbrido** | Geração e cofre de chave quântica; entrega via **API ETSI GS QKD 014** ao MACsec e ao IPsec | **Emissor:** Lab 01 (Acadêmico 2, 2º andar) · **Receptor/KME:** Data Center | O hardware quântico (laser atenuado, SPAD, FPGA) é **necessariamente físico**; o software de gestão de chave é VNF respaldada por HSM. Ver 6b.7 |
| 10 | **Agente de chaves** (sobre o controlador SDN ONOS do Lab 01) | ☁️ **NFV** | Traduz ETSI 014 → NETCONF/gNMI e instala CAK/CKN nos switches | Data Center, VLAN 500 | Reaproveita o controlador SDN que o Lab 01 **já opera** — a pesquisa vira operação sem novo ativo |
| 11 | **Switches com MACsec** (core, distribuição, leaf, acesso do 2º andar) | 🔩 **Físico** | Cifra de enlace **GCM-AES-XPN-256** a taxa de linha | Data Center e locais técnicos | O MACsec é implementado na **PHY/ASIC**. Fazê-lo em software custaria latência e violaria o R-04. É por isso que a cifra de enlace é gratuita em desempenho |
| 12 | **SIEM + coletor de logs** | ☁️ **NFV** com armazenamento dedicado | Correlação, retenção, alerta, painel do NOC | Data Center | Carga de armazenamento e processamento em lote — perfil ideal para virtualização |
| 13 | **SOAR / motor de resposta** | ☁️ **NFV** | Automação da contenção (ACE, RTBH, quarentena NAC) em **< 60 s** | Data Center | É o **CC-09**: o que substitui o bloqueio *inline* do firewall no Science DMZ |
| 14 | **Concentrador VPN** (IPsec IKEv2 + TLS) | ☁️ **NFV** | Acesso remoto de docentes, administrativos e terceiros | Data Center | Tráfego de acesso remoto é de baixa vazão. **Não** está no caminho de nenhum fluxo científico |
| 15 | **WAF** | ☁️ **NFV** | Proteção da web institucional (OWASP Top 10, *rate limit*) | Em frente à **DMZ `142.107.194.0/24`** | Protege apenas serviço publicado; nunca toca tráfego de laboratório |
| 16 | **Anti-DDoS / scrubbing** | 🌐 **Serviço** da operadora + 🔩 sinalização no roteador | Mitigação volumétrica **upstream**; RTBH e BGP FlowSpec localmente | Nuvem da operadora + borda | Um appliance local não resolve saturação de um link de 2 Gbps: ele fica **depois** do gargalo. A mitigação tem de ser antes |
| 17 | **Gateway de e-mail seguro** (antispam, antimalware, sandbox) | ☁️ **NFV** ou 🌐 serviço | Filtragem de e-mail; SPF/DKIM/DMARC | DMZ | Phishing é o vetor de entrada mais provável no ambiente **administrativo** — não no científico |
| 18 | **Gateway de aplicação IoT** (broker MQTT com mTLS e ACL por tópico) | ☁️ **NFV** | Única fronteira entre a frota do Lab 04 e o Data Center | **VLAN 211 (DC-EDGE)** | Faz o que o firewall não sabe fazer com IoT: valida a **semântica** (tópico, esquema, taxa), não só a porta |
| 19 | **Bastion host + PAM** | ☁️ **NFV** | Acesso administrativo com gravação de sessão e autorização por comando | **VLAN 500 (out-of-band)** | Concentra e audita o acesso privilegiado, que é o alvo de maior valor da rede |
| 20 | **perfSONAR** | ☁️ **NFV** | Linha de base e diagnóstico de desempenho do caminho científico | Science DMZ (`142.107.195.0/24`) | Componente canônico do Science DMZ: sem medição, "a rede está lenta" nunca é atribuível |
| 21 | **DTN — Data Transfer Node** | 🔀 **Híbrido** (VM com SR-IOV ou host dedicado) | Transferência em massa do Lab 02 com parceiros internacionais | Science DMZ | Host de propósito único e superfície mínima — é o **CC-03** materializado em equipamento |
| 22 | **Backup: storage imutável + biblioteca de fitas LTO** | 🔩 **Físico** + ☁️ orquestrador VNF | Cópia WORM e cópia *air-gapped* dos dados N3 | Data Center + cofre externo | *Air gap* é, por definição, físico. Um backup alcançável pela rede é alcançável pelo ransomware |
| 23 | **Controle de acesso físico + CFTV** | 🔩 **Físico** | Cartão + biometria, sensores de rack, câmeras, sensores de caixa de passagem | DC, 18 locais técnicos, rotas subterrâneas | Integrado ao SIEM: **evento físico correlacionado com evento lógico** é o que detecta o ataque interno |

## 6c.2 ⛔ Por onde o tráfego dos laboratórios críticos NÃO passa

Fluxos das **VLANs 101, 110, 120, 121, 131 e 210** (e do fluxo de pesquisa da 100):

| Elemento | Passa? | Motivo |
| :--- | :-: | :--- |
| **NGFW (VNF) — inspeção stateful e DPI** | ❌ **NÃO** | Latência variável e tabela de estado incompatíveis com jitter < 1 ms e perda 0% (R-04 / EXC-01) |
| **IPS inline** | ❌ **NÃO** | Está dentro do NGFW; o bloqueio inline é substituído pelo par IDS passivo + SOAR (< 60 s) |
| **WAF** | ❌ **NÃO** | Serve à DMZ institucional; não há aplicação web nesses fluxos |
| **Concentrador VPN** | ❌ **NÃO** | Terminação de túnel é stateful; a autenticação do parceiro é feita por **mTLS entre DTNs** e ACL de borda |
| **Proxy web / secure web gateway** | ❌ **NÃO** | Essas VLANs não navegam — proibido por política (6a.4, regra 4) |
| **Firewall distribuído do hipervisor** (microssegmentação) | ❌ **NÃO** | Também é stateful. VMs de HPC, KMS e DTN usam **SR-IOV/DPDK**, contornando o vSwitch; a política vai para a ACL de hardware do leaf |
| **NAT / NAT64** | ❌ **NÃO** | O Acadêmico 2 é **IPv6 nativo** (R-03) e a Science DMZ é **roteada, não traduzida**. NAT quebraria a transparência fim a fim e adicionaria estado |
| **Scrubbing anti-DDoS** (regime normal) | ❌ **NÃO** | O caminho internacional acadêmico é separado do trânsito comercial. Desvio das VLANs 120/121 só com autorização manual (6a.9) |
| **Gateway de e-mail** | ❌ **NÃO** | Essas VLANs não recebem e-mail |
| — | — | — |
| **Roteador de borda com ACL em TCAM** | ✅ **SIM** | É o ponto de aplicação de política (**CC-01**), a custo ~0 de latência |
| **Switches com MACsec (ASIC)** | ✅ **SIM** | Cifra a taxa de linha (**CC-05**) |
| **TAP óptico passivo** | ⚠️ **Derivação, não série** | Copia o tráfego para o IDS (**CC-02**); não está no caminho — não pode atrasar nem derrubar nada |
| **Switch leaf com ACL de hardware** | ✅ **SIM** | Aplica a microssegmentação do HPC sem hipervisor |

> **Frase de fechamento para o slide:** *"O tráfego crítico não passa por nenhum dispositivo que
> mantenha estado. Ele passa por silício que decide em nanossegundos e por criptografia que não
> custa latência — e é observado, ponta a ponta, por um sensor que não está no caminho."*

---

## 7. Matriz de rastreabilidade — requisito → controle

| Origem | Requisito | Controles que o atendem |
| :--- | :--- | :--- |
| Premissa 2d (1ª metade) | "Grande preocupação com segurança" | Toda a seção 6a; 6b.1 a 6b.12; 24 de 31 VLANs com inspeção stateful completa |
| **R-04** (2ª metade) | Labs de banda larga e baixo atraso **sem firewall tradicional** | **EXC-01** (6a.10) + **Science DMZ** (6b.4) + CC-01 a CC-11 |
| R-01 | Switches 16/24/48 portas | Nenhum equipamento de segurança acrescenta portas de acesso; o IDS consome SPAN e TAP |
| R-02 | Endereçamento nos blocos congelados | DMZ `142.107.194.0/24` · Science DMZ `142.107.195.0/24` · NAT64 `142.107.36.0/24` |
| R-03 | IPv6 nativo só no Acadêmico 2 | ACL IPv6 espelhada no Science DMZ; RA Guard e DHCPv6 Guard; NAT64/DNS64 no NGFW para o tráfego comum |
| R-05 | WAN por concessionária | **IPsec obrigatório** nos 3 enlaces MAN — rede de terceiro nunca é confiável |
| R-06 | Data Center virtualizado | 15 dos 23 equipamentos de segurança são **NFV**; físico só onde há razão técnica (TCAM, PHY, HSM, óptica passiva, *air gap*) |
| R-07 | Wi-Fi e BT5 | 802.1X nos 53 APs; BT5 com LE Secure Connections (6b.10) |
| R-09 | Colaboração internacional (≥ 2 labs) | eduroam/CAFe para pessoas; Science DMZ com RFC-Sci para dados; LGPD art. 33 para o Lab 03 |
| Lab 01 | QKD, PTP, SDN | 6b.7 integral; PTP protegido em 6b.9 |
| Lab 02 | 10 Gbps, < 1 ms, perda zero | Science DMZ, DTN, perfSONAR, SR-IOV no HPC |
| Lab 03 | Suporte à vida, dado de saúde | EXC-01 + regra da não interrupção clínica (6a.9) + LGPD/CFM (6a.7) + RPO 0 / RTO 1 h |
| Lab 04 | Milhares de dispositivos, V2X < 10 ms | 6b.10 integral; segurança na mensagem (IEEE 1609.2) para o V2X |
| LGPD | Dados pessoais de 1.579 usuários e dados de saúde | 6a.7 integral; DPO; art. 33; art. 48 no fluxo S1 |

---

## 8. Decisões novas propostas (registrar em `06-decisoes-e-premissas.md`)

| ID | Decisão | Justificativa |
| :--- | :--- | :--- |
| **D-30** | **EXC-01** delimita a exceção do R-04 a **6 VLANs (101, 110, 120, 121, 131, 210)** + fluxo de pesquisa da 100, como **risco aceito com 11 controles compensatórios**, dono nomeado e revisão trimestral. | ISO 27001 exige que exceção de política seja formalizada, delimitada e revisada. Delimitar a 20% das VLANs é o menor privilégio aplicado à própria exceção. |
| **D-31** | Adotar a arquitetura **Science DMZ (ESnet)** como caminho científico, com ACL sem estado em TCAM, DTN, perfSONAR e IDS por TAP passivo. | É a arquitetura de referência mundial exatamente para o problema da premissa 2d. |
| **D-32** | O **KMS do Lab 01** provê CAK ao MACsec (17 associações) via **ETSI GS QKD 014**, com agente de chaves sobre o controlador SDN e instalação por NETCONF/gNMI. | Transforma a pesquisa em serviço de produção sem novo ativo; consumo de 9,4 bit/s contra taxa de chave de ordem kbit/s (margem > 100×). |
| **D-33** | **Fail-secure criptográfico:** máquina de estados VERDE/AMARELO/LARANJA/VERMELHO com fallback *hitless* para MKA/EAP-TLS e IKEv2 híbrido ML-KEM-768. **O enlace nunca cai para texto claro.** | Disponibilidade da Classe 1 exige rechaveamento sem descarte de quadro; QBER > 11% vira alerta S1 de interceptação. |
| **D-34** | **Regra da não interrupção clínica:** contenção automatizada é proibida nas VLANs 120/121 com sessão cirúrgica em curso. | Em sistema de suporte à vida, disponibilidade é requisito de segurança de igual hierarquia; bloqueio automático equivocado seria o próprio incidente S1. |
| **D-35** | **Microssegmentação com exceção:** o firewall distribuído do hipervisor não se aplica às VMs de HPC, KMS e DTN, que usam SR-IOV e política em ACL de leaf. | O R-04 se propaga para dentro do hipervisor; ignorá-lo reintroduziria o firewall proibido com outro nome. |
| **D-36** | **Pseudonimização obrigatória na origem** do fluxo do Lab 03: identificadores de paciente nunca cruzam a fronteira; a tabela de correspondência permanece na VLAN 202. | LGPD art. 33 (transferência internacional de dado sensível); reduz o dado transferido e, com ele, o risco jurídico e técnico. |
| **D-37** | **Registro de Fluxo Científico (RFC-Sci)** como instrumento de governança da allow-list: validade máxima de 12 meses, aprovação do CSI, teto de ~200 ACEs para caber na TCAM. | Impede a "ACL fóssil" e garante que a filtragem continue em hardware (se estourar a TCAM, cai para software e destrói a latência). |
| **D-38** | Adotar **NIST SP 800-63B** na política de senhas, **rejeitando a expiração periódica compulsória**. | Expiração forçada comprovadamente degrada a qualidade das senhas; a defesa correta é comprimento, verificação contra listas vazadas e MFA. |

---

## 9. Ressalvas para revisão

> Todos os valores congelados do contrato foram usados **exatamente como estão**. As observações
> abaixo são inconsistências ou riscos identificados durante a redação, registrados conforme a regra
> de consistência. **Nenhuma delas foi corrigida unilateralmente.** Os itens marcados com ✅ foram
> **resolvidos na atualização do contrato de 13/08** e o texto acima já reflete os novos valores.

| # | Observação | Onde | Gravidade | Sugestão |
| :-: | :--- | :--- | :-: | :--- |
| **1** | **Classe da VLAN 100 (LAB01-QUANT).** O contrato §4 marca a VLAN 100 como **Classe 2 / AF41**, mas `04-labs-e-qos.md` §5 classifica "Chaves Quânticas (Lab 01)" como **Classe 3**. Escrevi com o valor congelado (Classe 2 / AF41). | Contrato §4 vs. `04` §5 | Média | Alinhar os dois documentos antes da apresentação — é uma pergunta fácil de fazer e desconfortável de responder. |
| **2** | **Classe da VLAN 101 (LAB01-CTRL).** O contrato §4 a marca como **Classe 1 / EF**, mas `04-labs-e-qos.md` §5 coloca "Sincronização/Controle SDN (Lab 01)" na **Classe 2**. Escrevi com o valor congelado (Classe 1 / EF). | Contrato §4 vs. `04` §5 | Média | O valor congelado é o mais defensável (PTP exige < 5 ms e jitter < 500 µs), mas o `04` precisa ser corrigido para não haver duas versões. |
| **3** | **Inversão de requisito de atraso entre classes.** A Classe **3** (Dados em Lote) exige **< 1 ms local** enquanto a Classe **1** (Crítica) exige **< 5 ms local**. Formalmente, a classe de menor prioridade tem o requisito de atraso mais rígido. | `04` §5 e contrato §7 | **Alta — vai ser perguntada** | 📌 **O contrato já traz a resposta pronta** na seção *"As duas perguntas mais prováveis da banca sobre esta tabela"* (`08-parametros-congelados.md` §4, pergunta 1): o "< 1 ms" do Lab 02 é atendido pela **física do caminho** (10GBASE-T em CAT 6A, poucos saltos, 0,55 µs de propagação), não por prioridade de fila; o "< 5 ms" da Classe 1 é fim-a-fim através do campus, onde o enfileiramento domina. Usar aquela formulação. |
| **4** | **Alcance real do QKD.** O contrato §7 diz que o KMS "fornece chaves para o MACsec/**IPsec** dos enlaces". O MACsec de campus é plenamente atendido; o **IPsec da WAN não é**, porque o Metro Ethernet da concessionária faz regeneração óptico-elétrica-óptica, que destrói o estado quântico. Implementei como **PPK (RFC 8784) relançado sobre o túnel já estabelecido + ML-KEM-768 híbrido**, com o limite declarado em 6b.7.5. | Contrato §7 | Média | Manter a redação atual do contrato, mas **na apresentação declarar o limite antes de ser perguntado** — é um ganho de credibilidade, não uma fraqueza. |
| **5** | **Sub-rede da Science DMZ fora do agregado da Lapa.** `142.107.195.0/24` está em `142.107.192.0/18` (Infraestrutura comum e WAN), enquanto os DTNs ficam fisicamente no Acadêmico 2 e no Data Center (agregados `142.107.16.0/21` e `142.107.32.0/21`). | Contrato §5 | Baixa | Está **correto por desenho** (é um segmento ligado à borda, não a um prédio), mas implica que o `/24` da Science DMZ **não é sumarizável** no agregado da Lapa e precisa de anúncio próprio no OSPF/BGP. Vale uma linha no Bloco A. |
| **6** | ✅ **RESOLVIDO no contrato em 13/08.** A VLAN 301 (WIFI-ALUNOS) era um `/22` (1.022 endereços) para **1.350 alunos**, o que tornava a exaustão de DHCP um **vetor de negação de serviço trivial** (*starvation attack*). | Contrato §4 | — | A VLAN 301 passou a **`142.107.44.0/21`** (2.046 úteis), dimensionada para 1.350 alunos × ~1,5 dispositivos ≈ 2.025 endereços. As mitigações de segurança **permanecem recomendadas** de todo modo: *DHCP snooping* com limite de *lease* por porta/rádio, concessão curta (2 h) no Wi-Fi de alunos e monitoramento de utilização do pool no SIEM. |
| **7** | **Ausência da 5ª sala de laboratório.** D-12/D-13 mantêm a infraestrutura física de 5 salas e 1.579 usuários com apenas 4 laboratórios. Do ponto de vista de segurança, isso significa **capacidade cabeada não alocada** no 2º andar do Acadêmico 2. | `06-decisoes` D-13 | Baixa | Já tratado: esses pontos ficam em **VLAN 999**, administrativamente desligados, e não são patcheados em switch. Vale citar na apresentação como exemplo de aplicação da política (6a.4, regra 5). |
| **8** | **O contrato não fixa fabricante** (Q-04 continua aberta). Este documento foi escrito de forma **independente de fornecedor**, citando padrões (IEEE 802.1AE/802.1X, ETSI GS QKD 014, RFC 8784/9370, FIPS 140-3) em vez de nomes comerciais. | Q-04 | Baixa | Se a equipe fechar um fabricante, basta acrescentar uma coluna "Modelo de referência" à tabela 6c.1 — nenhuma justificativa técnica muda. |

---

## 10. Resumo defensável em 60 segundos (para o slide 9)

1. **A política existe e é normativa** — POLSEG-EEC-2026, com escopo nos 3 campi e nos 1.579 usuários,
   LGPD para os dados pessoais e sensibilidade máxima para os dados de saúde do Lab 03.
2. **A contradição da premissa 2d é resolvida, não contornada** — a exceção R-04 é **formalizada como
   EXC-01**, delimitada a **6 das 31 VLANs**, com **11 controles compensatórios nomeados**, dono e
   revisão trimestral. As outras 23 VLANs mantêm inspeção stateful completa.
3. **O substituto do firewall tem nome e arquitetura:** **Science DMZ** — ACL sem estado em TCAM
   (0 µs), IDS passivo por TAP óptico (fora do caminho), MACsec no ASIC (0 µs), mTLS no endpoint e
   contenção automatizada em < 60 s.
4. **A inovação fecha o círculo:** o **KMS de QKD do Lab 01 chaveia o MACsec do campus** por API
   ETSI 014, consumindo 9,4 bit/s contra uma oferta da ordem de kbit/s, com autonomia de 3 dias em
   cofre e *fallback* pós-quântico **que nunca cai para texto claro** — e com uma propriedade que
   nenhum enlace clássico tem: **o grampo é fisicamente detectável, porque eleva o QBER**.
5. **Quinze dos vinte e três equipamentos de segurança são NFV**, coerentes com o Data Center
   virtualizado. Os oito físicos são físicos por razão técnica declarada: TCAM, PHY, HSM, óptica
   passiva e *air gap*.
