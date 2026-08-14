# 05 — Projeto de Cabeamento Estruturado (consolidado)

> **Fonte:** `Projeto de Cabeamento Estruturado.md`.
> Corresponde à **entrega de 30/06/2026** — ✅ concluída.
> Este arquivo é a **restrição física** que a Etapa 5 (LAN/VLAN) precisa respeitar: quantos pontos existem, onde estão os racks, quais mídias e velocidades o meio físico suporta.

---

## 1. Cabeamento Horizontal

### Premissas
- **Escalabilidade adotada: 20%** sobre a base de usuários/estações (norma pede 10–30%) → **468 pontos** projetados.
- **Consolidação:** todo o horizontal termina no **"Local Técnico"** de cada andar (racks de distribuição).
- **Método de cálculo:** distância média geométrica a partir do Local Técnico — `((cabo mais longo + cabo mais curto) / 2) × nº de pontos × 1,1` (10% de folga técnica para descidas, curvas e acomodação em rack).

### Tipologia de passagem
| Ambiente | Método |
| :--- | :--- |
| Administrativo, Biblioteca, Acadêmico 1 | Eletrocalhas suspensas no teto + canaletas aparentes descendo pelas paredes |
| **Data Center** (vão livre) e **2º andar do Acadêmico 2** (Lab Climático) | **Piso elevado** — alta densidade de cabos + resfriamento |

### Mídias por área
| Cabo | Onde | Justificativa | Metragem |
| :--- | :--- | :--- | ---: |
| **UTP CAT 6** | Salas de aula, biblioteca, áreas administrativas | Gigabit Ethernet suficiente para web, ERPs e tráfego de escritório | **6.746,3 m** |
| **F/UTP CAT 6A blindado** | **Cluster do Data Center** e **Lab de Modelagem Climática** | Blindagem mitiga EMI; **10 Gbps em 500 MHz**; exigido pela tolerância de atraso em microssegundos do tráfego Leste-Oeste e perda zero | **7.260 m** |

### Resumo de materiais — horizontal
| Resumo | Tipo | Total |
| :--- | :--- | ---: |
| Pontos (com excedente de 20%) | | **468** |
| Metragem total | CAT 6 | 6.746,3 m |
| | CAT 6A blindado | 7.260 m |
| Patch Panels | CAT 6 | **17** |
| | CAT 6A blindado | **9** |
| Conectores Keystone | | 394 |
| Patch Cords | | 936 |
| Espelhos Duplos | | 234 |
| Eletrocalhas/canaletas | | 1.543 m |

📎 Planilha: [Cabeamento Estruturado](https://docs.google.com/spreadsheets/d/1_G-08RiVxRjrPAncnTYQ7kSfTgp8ONaFMwmzCcCFg1k/edit?usp=sharing)

---

## 2. Cabeamento Vertical (backbone intra-prédio)

### Arquitetura
Topologia **estrela** em dois níveis:
1. **Intra-prédio:** Local Técnico de cada andar → sala de equipamentos do térreo. **13 lances** (4 Administrativo, 6 Acadêmico 1, 2 Acadêmico 2, 1 Biblioteca). O Data Center é vão livre de pavimento único e **não possui vertical**.
2. **De campus:** térreo de cada prédio → sala de equipamentos do Data Center. **4 rotas subterrâneas.**

### Mídia e justificativa (parâmetros de QoS)
- **Vazão:** os lances verticais agregam andares inteiros (até 80 micros num andar de laboratório) → uplinks em **Gigabit / 10 Gigabit Ethernet**.
- **Taxa de erro:** fibra imune a EMI, **BER ~10⁻¹²** → perda de pacotes ≈ zero.
- **Latência:** velocidade de propagação de 2×10⁸ m/s → a maior rota do campus (160 m) adiciona **~0,8 µs**, desprezível frente aos limites da tabela ITU.

| Tipo | Onde | Motivo |
| :--- | :--- | :--- |
| **OM4 multimodo 12F (LSZH)** | Lances intra-prédio | Distâncias curtas (máx. 44 m), transceivers multimodo mais baratos |
| **OS2 monomodo 12F** | Rotas externas de campus | Distâncias maiores, lançamento subterrâneo |

### Escalabilidade e disponibilidade
Cada lance usa **12 fibras com apenas 2 ativas** (1 par por uplink). As 10 fibras escuras servem para **escalabilidade** (acima dos 20% do projeto) e **redundância** — rompimento de uma fibra é remanejado no próprio DIO, sem novo lançamento.

### Rotas
- **Nos prédios:** shaft junto à área do elevador (adjacente ao Local Técnico em todos os andares), em eletrocalha vertical dedicada.
- **No campus:** dutos subterrâneos acompanhando os passeios dos jardins internos, caixas de passagem a cada 40 m.

### Metodologia de cálculo
`Comprimento do lance = (pé-direito 4 m × nº pavimentos + 2 × 5 m horizontal + 2 × 3 m de sobra de rack) × 1,1`
Terminação por **fusão em pigtails LC** em DIO: 1 DIO 12F por rack de andar, 1 DIO consolidador no térreo de cada prédio, 1 rack 12U dedicado no Data Center para as 4 rotas de campus.

### Resumo de materiais — vertical
| Item | Quantidade |
| :--- | ---: |
| Cabo óptico OM4 12F LSZH (intra-prédio) | 382,8 m |
| Cabo óptico OS2 12F monomodo (campus) | 484,8 m |
| DIO 12F (andares) | 13 |
| DIO consolidador (térreo dos prédios) | 4 |
| DIO 48F (Data Center) | 1 |
| Fusões / Pigtails LC | 408 |
| Cordões ópticos LC-LC | 68 |
| Duto subterrâneo | 340 m |
| Caixas de passagem | 9 |
| Rack 12U (Data Center) | 1 |
| Eletrocalha vertical de shaft | 348 m |

📎 Planilha: [Premissas do Cabeamento Vertical (Backbone)](https://docs.google.com/spreadsheets/d/1MB8Qf6R7PUv9lWQZrxqka808vfULqOJutrOdVJXMrFU/edit?usp=sharing)

---

## 3. Cabeamento de Campus

Interconecta os DIOs dos racks do térreo de cada edificação ao **rack consolidador no Data Center**, em **topologia estrela com 4 rotas externas**.

### Mídia: Fibra Óptica Monomodo OS2, 12 fibras
- **Vazão e distância:** todas as rotas ultrapassam os 100 m normativos do par trançado (Biblioteca 160 m, Acadêmico 2 110 m). OS2 garante uplinks de **10 Gbps ou superiores**.
- **Imunidade eletromagnética:** meio dielétrico, imune a EMI e descargas atmosféricas — mandatório para rotas em áreas abertas; BER ~10⁻¹².
- **Latência:** rota mais longa (160 m) adiciona ~0,8 µs.

### Escalabilidade
4 lances × 12 fibras, **2 ativas** por lance → 10 fibras escuras por cabo para expansão e manobra de redundância no DIO.

### Rotas e infraestrutura
- Rota **inteiramente subterrânea**, saindo dos shafts e cruzando os jardins internos.
- **Dutos de PEAD corrugado** (proteção contra esmagamento, umidade e roedores).
- **Caixas de passagem** em alvenaria/concreto a cada 40 m ou em curvas → **9 caixas** para 340 m de linha.

### Cálculo
`Comprimento = (Distância Linear + 10 m subida/descida + 6 m de sobra no rack) × 1,2`
A folga de 20% absorve sinuosidade dos dutos e desvios de terreno.

| Origem (Térreo) | Destino | Dist. Linear | Subidas + Sobras | Folga (20%) | **Metragem Final** |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Prédio Administrativo | Data Center | 30 m | 16 m | +9,2 m | **55,2 m** |
| Prédio Acadêmico 1 | Data Center | 40 m | 16 m | +11,2 m | **67,2 m** |
| Prédio Acadêmico 2 | Data Center | 110 m | 16 m | +25,2 m | **151,2 m** |
| Biblioteca | Data Center | 160 m | 16 m | +35,2 m | **211,2 m** |

### Materiais exclusivos do campus
- Cabo OS2 12F externo: **484,8 m**
- Rack 19" 12U no Data Center: **1**
- DIO 48F no Data Center: **1** (unifica 4 × 12 fibras)
- DIO 12F no térreo de cada prédio: **4**
- Pigtails LC + fusões: **96** (4 × 12 × 2)
- Patch cords ópticos LC-LC monomodo: **16** (4 lances × 2 fibras ativas × 2 extremidades)
- Duto PEAD corrugado: **340 m**
- Caixas de passagem subterrâneas: **9**

---

## 4. Rede Wireless — Jardins e Espaços Públicos

- **8 Access Points externos** cobrindo o jardim central (≈ 6.400 m²), instalados em **postes de 4 m** de altura, distribuídos pelo jardim e próximos às entradas dos prédios.
- **Até os postes:** fibra monomodo do Data Center até a base de cada poste (distâncias > 100 m; imune a EMI e raios).
- **No poste:** na base, a fibra entra em caixa blindada e converte para cobre — **UTP CAT 6A blindado com capa UV** até o AP no topo.
- **Rota:** inteiramente subterrânea em eletrodutos PEAD corrugados, caixa de passagem a cada 30 m ou em curvas.

### Materiais
| Item | Quantidade |
| :--- | ---: |
| Rack de Telecom 19" dedicado ao Wi-Fi do jardim (Data Center) | 1 |
| DIO 24 portas (patch panel de fibra) | 1 |
| Cabo de fibra óptica externo | ~800 m |
| UTP CAT 6A blindado/UV | ~40 m (5 m por poste) |
| Eletroduto PEAD subterrâneo | ~800 m |
| Pigtails/conectores de fibra | 32 |
| Conectores RJ-45 blindados | 16 |
| Switch de fibra no Data Center | 1 |
| Caixas herméticas nos postes (conversor fibra→cobre + injetor PoE) | 8 |

---

## 5. ⭐ O que isso impõe à Etapa 5 (LAN/VLAN)

| Restrição herdada | Consequência para o projeto lógico |
| :--- | :--- |
| **468 pontos** de rede, **17 patch panels CAT 6 + 9 CAT 6A** | O total de portas de acesso dos switches deve ser compatível. Switches de 16/24/48 portas (premissa do enunciado). |
| **18 locais técnicos** (5 Admin + 7 Acad1 + 3 Acad2 + 2 Biblioteca + 1 DC) | Cada um recebe pelo menos 1 switch de acesso → define a camada de acesso. |
| **Fibra OM4 nos 13 lances verticais, 2 fibras ativas** | Uplinks de andar → térreo em **1 GbE ou 10 GbE** (SFP+/SR). |
| **Fibra OS2 nas 4 rotas de campus, 2 fibras ativas** | Uplinks prédio → Data Center em **10 GbE** (SFP+ LR). Topologia lógica **estrela com core no Data Center**. |
| **CAT 6A blindado no Lab Climático e no cluster do DC** | Suporta **10 GbE até a estação** — habilita o requisito de < 1 ms do Lab 02. |
| **CAT 6 (Gigabit) no restante** | Acesso a **1 GbE** para estações comuns. |
| **8 APs externos + fibra dedicada + rack próprio** | VLAN de Wi-Fi público/visitantes separada; APs alimentados por PoE nas caixas herméticas. |
| **Data Center = vão livre + piso elevado + virtualizado** | Topologia interna do DC pode ser **leaf-spine**; habilita **NFVs** (item da entrega de 14/07). |
| **10 fibras escuras por lance** | Argumento pronto de **escalabilidade e redundância** para os slides 5 e 6. |

## 6. ⚠️ Lacunas do cabeamento a fechar na etapa final

- O projeto de cabeamento cobre **horizontal, vertical, campus e wireless externo**. O enunciado da entrega de 30/06 pedia "Prédio Acadêmico 2 **e** a rede backbone de interconexão de todos os prédios" — coberto.
- **Não há Wi-Fi interno dimensionado** nos prédios (apenas os 8 APs dos jardins). A premissa 3 do enunciado exige "quando aplicável, redes sem fio: **WIFI e BT5**". → Tratar na Etapa 5.
- **BT5 não aparece em lugar nenhum do projeto até agora.** → Amarrar ao Lab 04 (IoT) na Etapa 5.
- **LoRaWAN / NB-IoT** (estações base nos tetos, exigidas pelo Lab 04) não foram dimensionadas no cabeamento. → Tratar na Etapa 5.
