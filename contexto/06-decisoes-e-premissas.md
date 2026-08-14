# 06 — Decisões, Premissas e Questões em Aberto

> **Livro-razão do projeto.** Toda escolha que não vem literalmente do enunciado mora aqui, com justificativa.
> Serve para dois fins: (1) manter coerência entre as etapas e entre agentes; (2) **municiar a defesa oral** — na apresentação cada membro deve saber responder por qualquer parte.
>
> **Convenção:** `D-nn` = decisão tomada · `Q-nn` = questão em aberto (precisa de resposta humana) · `R-nn` = restrição herdada que não pode ser violada.

---

## Restrições invioláveis (vindas do enunciado)

| ID | Restrição | Origem |
| :--- | :--- | :--- |
| **R-01** | Switches **apenas de 16, 24 ou 48 portas**, configuráveis e com auto-sense (Ethernet / Fast / Gigabit). | Premissa 3 |
| **R-02** | Faixa IPv4 **`142.107.0.0/16`** e IPv6 **`20a1:db8::/32`**. Nenhum outro bloco. | Enunciado 4a / 5d |
| **R-03** | **Só o Prédio de Pesquisa e Extensão (Acadêmico 2) tem IPv6** num primeiro momento; os demais são IPv4. Logo, **é obrigatória uma solução de integração IPv4↔IPv6**. | Premissa 2c |
| **R-04** | **Laboratórios com banda larga e baixo atraso NÃO podem passar por firewall tradicional.** | Premissa 2d |
| **R-05** | Interconexão dos 3 campi **usando serviços de concessionárias de telecomunicações** (não é enlace próprio). | Premissa 1d |
| **R-06** | Data Center é **vão livre, sem divisórias**, com infraestrutura **virtualizada**. | Premissa 3 |
| **R-07** | Usar **Wi-Fi e BT5** quando aplicável. | Premissa 3 |
| **R-08** | **Um único desenho topológico**, indicando de onde vem cada grupo de micros, **as tecnologias e velocidades** e **a quantidade de portas por equipamento ativo**. | Premissa 3 |
| **R-09** | Colaboração internacional envolvendo **pelo menos 2 laboratórios**. | Premissa 2b |
| **R-10** | Apresentação de **20 min**, **5 min por membro**; cada membro responde por **qualquer** parte. | Regras |

---

## Decisões já tomadas nas etapas concluídas

| ID | Decisão | Justificativa | Etapa |
| :--- | :--- | :--- | :--- |
| **D-01** | **Acadêmico 2:** Térreo = 5 salas de aula (250 alunos); 1º andar = 5 salas de professores (15 prof.) + 5 servidores; 2º andar = 5 labs de pesquisa (25 pesquisadores). | A tabela "Visão Geral da Distribuição" do PDF coloca as salas de aula no 1º andar, mas as **plantas baixas** (slides 14–16) rotulam explicitamente "Térreo – Salas de Aula", "1º andar – Salas de Profs." e "2º andar – Salas de Laboratório de Pesquisa". Adotada a leitura das plantas, que é mais específica. | 4 |
| **D-02** | Foram definidos **4 laboratórios de pesquisa** (um por membro do grupo). | O enunciado prevê 5 salas e a regra manda 1 lab por aluno; o grupo tem 4 membros. → Resolvido em **D-12**. | 2 |
| **D-03** | **Escalabilidade de 20%** sobre a base de pontos → **468 pontos**. | Norma admite 10–30%; 20% equilibra longevidade e custo. | 4 |
| **D-04** | **UTP CAT 6** nas áreas comuns; **F/UTP CAT 6A blindado** no Data Center e no Lab de Modelagem Climática. | CAT 6 basta para Gigabit em escritório; CAT 6A blindado entrega 10 Gbps/500 MHz e imunidade a EMI, exigidos pelo requisito de < 1 ms e perda zero do Lab 02. | 4 |
| **D-05** | **Fibra OM4 multimodo 12F** no vertical intra-prédio; **OS2 monomodo 12F** nas rotas de campus. | Intra-prédio tem lances curtos (máx. 44 m) e transceiver multimodo é mais barato; campus tem rotas de até 160 m, subterrâneas, exigindo monomodo. | 4 |
| **D-06** | **12 fibras por lance, 2 ativas.** | As 10 fibras escuras servem simultaneamente de escalabilidade (> 20%) e de redundância manobrável no DIO, sem custo de novo lançamento. | 4 |
| **D-07** | Folga técnica de **10%** no cabeamento interno e **20%** nas rotas de campus. | 10% cobre descidas, curvas e sobra de rack; 20% cobre sinuosidade de dutos subterrâneos e desvios de terreno. | 4 |
| **D-08** | **Piso elevado** no Data Center e no 2º andar do Acadêmico 2. | Alta densidade de cabos + necessidade de resfriamento. | 4 |
| **D-09** | **8 APs externos** em postes de 4 m para os jardins (≈ 6.400 m²), alimentados por fibra + conversor + PoE em caixa hermética. | Distância do DC até as pontas do jardim ultrapassa 100 m; fibra é imune a EMI e a descargas atmosféricas. | 4 |
| **D-10** | Tráfego da EEC unificado em **4 classes de serviço** (Crítica, Tempo Real, Dados em Lote, Serviços Gerais). | Evita interferência mútua entre labs; base para VLANs, 802.1p e DiffServ. | 3 |
| **D-11** | Colaboração internacional atribuída ao **Lab 02** (bases climáticas) e ao **Lab 03** (cirurgia Brasil↔EUA). | Atende R-09 com dois labs cujo caso de uso é naturalmente transnacional. | 2 |
| **D-12** | **Não existe 5º laboratório de pesquisa.** O projeto detalha **4 laboratórios**, ocupando 4 das salas do 2º andar do Acadêmico 2. | Decisão da equipe (13/08/2026): o enunciado dimensionou o 2º andar para grupos de **5 alunos** (regra "cada aluno responsável por um laboratório"); o grupo tem **4 membros**, logo 4 laboratórios. Resolve Q-02. | 5 |
| **D-13** | A **infraestrutura física** do 2º andar permanece dimensionada conforme a tabela do enunciado (5 salas, 25 pesquisadores, total de 1.579 usuários do campus). A 5ª sala é tratada como **capacidade cabeada não alocada / reserva de expansão**. | Os números do enunciado são dado de projeto e já sustentam os 468 pontos da Etapa 4; alterá-los criaria inconsistência com o cabeamento já entregue. Tratar a 5ª sala como reserva reforça o argumento de escalabilidade (D-03, D-06) sem inventar uma linha de pesquisa. ⚠️ *Assunção — a equipe pode optar por reduzir o dimensionamento para 4 salas / 20 pesquisadores / 1.574 usuários.* | 5 |

---

## ⚠️ Questões em aberto — precisam de resposta humana

| ID | Questão | Impacto | Quem responde |
| :--- | :--- | :--- | :--- |
| ~~Q-01~~ | ~~Qual a data real da apresentação final?~~ | ✅ **RESOLVIDO (13/08/2026):** a apresentação é **nos próximos dias**. **Modo corrida.** Prioridade: Etapas 5 e 6 no mínimo viável **defensável** (tabelas + diagramas prontos para slide), documento Word depois. | — |
| ~~Q-02~~ | ~~O que ocupa a 5ª sala de laboratório?~~ | ✅ **RESOLVIDO (13/08/2026):** não há 5ª sala. Ver **D-12** e **D-13**. | — |
| **Q-03** | **A lista de slides da professora termina no slide 9 (segurança)?** O `.txt` transcrito para em "Slide 9 - solução de segurança", mas o enunciado exige modus-operandi e pontos de inovação. | Define a estrutura final do deck. Assumimos slides 10 e 11 adicionais. | Equipe / Profa. Tereza |
| **Q-04** | **Existe orçamento/fabricante preferido para a seleção de equipamentos?** (Cisco, Juniper, HPE Aruba, Huawei, MikroTik…) | A Etapa 5 exige "seleção de equipamentos" com quantidade de portas; um fabricante de referência torna a especificação concreta. | Equipe |
| **Q-05** | **As planilhas do Google Sheets do cabeamento estão acessíveis e devem ser anexadas ao Word final?** | Afeta a completeza da documentação. | Equipe |
| **Q-06** | **A divisão de 5 min por membro na apresentação segue a divisão por laboratório ou por parte do projeto?** | Define o roteiro de `07-roteiro-apresentacao-final.md`. Proposta atual: por parte do projeto. | Equipe |

---

---

## Faixas de numeração das decisões (evita colisão entre documentos)

As Etapas 5 e 6 geraram dezenas de decisões novas, registradas **dentro dos próprios documentos**
(cada um tem uma seção de decisões e uma de ressalvas). Para que `D-nn` signifique uma coisa só no
documento Word consolidado, as faixas foram separadas:

| Faixa | Onde vive | Assunto |
| :--- | :--- | :--- |
| `D-01` … `D-13` | Este arquivo | Decisões das Etapas 2 a 4 e do escopo geral |
| `D-14` … `D-29` | `05-projeto-lan-vlan.md` | LAN, VLANs, endereçamento, NFVs |
| `D-30` … `D-49` | `06b-solucao-seguranca.md` | Política, serviços e equipamentos de segurança |
| `MO-01` … `MO-nn` | `07-modus-operandi-e-inovacao.md` | Propostas operacionais (NOC, janelas de manutenção) |

> ⚠️ As decisões de segurança foram **renumeradas de `D-14…D-22` para `D-30…D-38`** em 13/08/2026,
> porque colidiam com as decisões de LAN que tinham os mesmos identificadores e significados
> diferentes. Se algum material antigo citar `D-14` de segurança, some 16.

---

## Decisões a tomar nas próximas etapas (checklist de coerência)

Toda decisão nova deve ser registrada aqui como `D-nn`, com justificativa **em termos de QoS ou de norma** — é assim que o resto do projeto foi construído e é isso que o critério "Corretude da Solução" cobra.

### Etapa 5 — LAN/VLAN
- [ ] Modelo hierárquico (core / distribuição / acesso) vs. collapsed core.
- [ ] Velocidade de acesso (1 GbE) e de uplink (10 GbE) por prédio.
- [ ] Modelo e quantidade de switches por local técnico (respeitando **R-01**: 16/24/48 portas).
- [ ] Lista de VLANs com ID, nome, tipo de integrante, localidade e classe de prioridade (**R-08**).
- [ ] Esquema de sub-redes IPv4 dentro de `142.107.0.0/16` (**R-02**).
- [ ] Esquema IPv6 dentro de `20a1:db8::/32` (**R-02**, **R-03**).
- [ ] Mecanismo de integração IPv4/IPv6 (dual-stack + NAT64/DNS64) (**R-03**).
- [ ] Quais funções viram **NFV** na infraestrutura virtualizada do DC (**R-06**).
- [ ] Wi-Fi interno + BT5 + LoRaWAN/NB-IoT (**R-07**).
- [ ] Caminho de *bypass* de firewall para os labs de baixo atraso (**R-04**).

### Etapa 6 — MAN/WAN e Segurança
- [ ] Tecnologia de transporte entre campi via concessionária (**R-05**).
- [ ] Topologia entre Lapa, Perdizes e Vila Mariana (malha, estrela, anel) e redundância.
- [ ] Mapeamento das 4 classes → PHBs DiffServ (EF, AF4x/AF3x/AF2x, BE) com banda por classe.
- [ ] Endereçamento dos enlaces WAN e do acesso à Internet.
- [ ] Conectividade internacional (RNP/ANSP ↔ Internet2/GÉANT) para os labs 02 e 03.
- [ ] Política de segurança (documento normativo).
- [ ] Serviços de segurança (AAA, IDS/IPS, NAC 802.1X, VPN, criptografia, backup).
- [ ] Equipamentos de segurança e onde o **Science DMZ** substitui o firewall (**R-04**).

### Etapa 7 — Final
- [ ] Modus-operandi (como a rede opera no dia a dia: NOC, monitoramento, provisionamento, incidentes).
- [ ] Pontos de inovação (candidatos naturais: network slicing SDN + QKD, Science DMZ, NFV, fog computing, gêmeo digital cirúrgico, NTN/LEO).
- [ ] Unificação visual do deck.
- [ ] Documento Word consolidado.
