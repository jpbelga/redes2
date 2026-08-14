# 02 — Dados do Campus (normalizados para dimensionamento)

> Derivado dos slides 8–18 do `PCS3724-+Redes+II+2026+ProjetoRede (1).pdf`.
> Este arquivo é a **base numérica única** para dimensionar VLANs, sub-redes, portas de switch e enlaces.
> Toda contagem marcada com ⚠️ é **inferida** e está registrada em `06-decisoes-e-premissas.md`.

---

## 1. Os 5 prédios da EEC (campus Lapa)

| # | Prédio | Níveis | Função | Dimensões (m) |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Administrativo** | 5 andares | Administração | 20 × 20 |
| 2 | **Acadêmico 1** (Graduação) | Térreo + 6 andares | Salas de aula, laboratórios de ensino, pós-graduação | 40 × 40 |
| 3 | **Acadêmico 2** (Pós-graduação, Pesquisa e Extensão) | Térreo + 1º + 2º | Aulas, salas de professores, **5 labs de pesquisa** | 70 × 40 |
| 4 | **Biblioteca** | Térreo + 1º | Acervo, consulta, administração | 70 × 40 |
| 5 | **Data Center** | 1 pavimento, **vão livre sem divisórias** | Servidores virtualizados, CPD | ≈ 40 × 20 ⚠️ |

**Layout do campus:** Biblioteca (NO) e Acadêmico 2 (NE) ao norte; Acadêmico 1 (SO), Data Center (S/centro) e Administrativo (SE) ao sul; **jardins internos** ao centro.

---

## 2. Distribuição detalhada por prédio

### 2.1 Prédio Administrativo — 5 andares

| Andar | Ocupação | Micros |
| :--- | :--- | ---: |
| 1 a 5 | 20 usuários/andar, **todos possuem micro** | 20 / andar |
| **Total** | 100 funcionários | **100** |

- **5 locais técnicos** (1 por andar) → 5 racks de andar.
- **4 lances de backbone vertical** (andares 2–5 → sala de equipamentos do térreo).

### 2.2 Prédio Acadêmico 1 — Térreo + 6 andares (Graduação)

| Nível | Função | Salas | Micros/sala | Micros | Alunos |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Térreo | Pós-graduação | 5 salas de aula | 1 | 5 | — |
| 1, 2, 3, 5, 6 | Salas de aula | 4 salas/andar (20 salas) | 1 | 20 | 1.000 (50/sala) |
| 4 | Laboratórios | 4 laboratórios | 20 | 80 | 80 (20/lab) |
| **Total** | | **29 salas** | | **105** | **1.080** |

- **7 locais técnicos** (térreo + 6 andares) → 7 racks.
- **6 lances de backbone vertical.**
- ⚠️ O **andar 4 concentra 80 micros** — é o andar de maior densidade do prédio; exige agregação dedicada.

### 2.3 Prédio Acadêmico 2 — Térreo + 1º + 2º (Pesquisa e Extensão) ⭐

**Prédio crítico do projeto:** único com **IPv6 nativo**, abriga os **5 laboratórios de pesquisa** e foi o alvo do projeto de cabeamento estruturado detalhado.

| Nível | Função | Composição | Micros | Servidores | Pessoas |
| :--- | :--- | :--- | ---: | ---: | ---: |
| Térreo | Salas de aula | 5 salas × 50 alunos | ⚠️ 5 | — | 250 alunos |
| 1º andar | Salas de professores (Pesquisa e Extensão) | 5 salas × 3 professores | 15 | **5** (1 por sala de prof.) | 15 professores |
| 2º andar | **Laboratórios de pesquisa** | **5 salas** — *"Dimensionar"* → **4 alocadas + 1 reserva** (D-12/D-13) | ⚠️ até 80 | ⚠️ a definir | 25 pesquisadores (5/sala) |
| **Total** | | | **~100** | **≥ 5** | **290** |

- **3 locais técnicos**; **2 lances de backbone vertical**.
- O **2º andar usa piso elevado** (decisão do projeto de cabeamento) e **F/UTP CAT 6A blindado**.
- ⚠️ **Conflito de fonte:** a tabela "Visão Geral da Distribuição" coloca as 5 salas de aula no **1º andar**; as plantas baixas colocam "Salas de Aula" no **Térreo** e "Salas de Profs." no **1º andar**. Adotamos a leitura das plantas. Ver `06-decisoes-e-premissas.md` (D-01).
- ✅ **Resolvido (D-12/D-13):** o enunciado dimensionou o 2º andar para grupos de **5 alunos**; o grupo tem **4 membros**, logo **4 laboratórios de pesquisa**. A 5ª sala **não existe no escopo do projeto** — a infraestrutura física continua dimensionada conforme a tabela do enunciado, e a sala remanescente é tratada como **reserva de expansão cabeada**.

### 2.4 Biblioteca — Térreo + 1º

| Função | Quantidade | Micros |
| :--- | :--- | ---: |
| Administração | 14 funcionários | 14 |
| Usuários | 20 baias de consulta | 20 |
| **Total** | | **34** |

- Térreo: acervo, baias de consulta, mesas de leitura, bibliotecários, recepção/atendimento, administração, guarda-volumes.
- 1º andar: salas de estudo (5×5), acervo, baias de consulta, mesas de leitura.
- **2 locais técnicos**; **1 lance de backbone vertical**.
- É o prédio **mais distante do Data Center (160 m)**.

### 2.5 Data Center — vão livre, infraestrutura virtualizada

| Categoria | Detalhe | Quantidade |
| :--- | :--- | ---: |
| **Operação (CPD)** | 20 funcionários, 1 micro cada | 20 micros |
| **Servidores INTRANET** | 1 servidor por aplicação: Email, FTP, Web Institucional, File System (alunos) | 4 |
| **Sistemas Administrativos Escolares** | | 3 |
| **Banco de Dados** | | 2 |
| **Sistemas de Desenvolvimento (alunos)** | | 5 |
| **Total de servidores institucionais** | | **14** |

**Cargas adicionais trazidas pelos laboratórios de pesquisa (Atividade 4):**

| Origem | Carga no Data Center |
| :--- | :--- |
| Lab 01 | KMS (Key Management System), controlador SDN (ONOS/OpenDaylight), simuladores NetSquid, stack Grafana/Prometheus, gateway NAT64/DNS64 |
| Lab 02 | **Cluster HPC com CPUs + GPUs** para modelagem climática |
| Lab 03 | PoPs internacionais / edge cloud, monitoramento de rotas |
| Lab 04 | Cluster Kubernetes (edge cloud), brokers MQTT/CoAP, TimescaleDB/InfluxDB, Apache Flink (CEP) |

> **Toda essa infraestrutura é virtualizada** (premissa do enunciado) → habilita **NFVs** na Etapa 5.

---

## 3. Tabela consolidada de usuários (fonte: slide 9 do PDF)

| Tipo | Local | Detalhe | Sub-total | Total |
| :--- | :--- | :--- | ---: | ---: |
| **Alunos** | Acadêmico 1 | 5 andares × 4 salas × 50 alunos | 1.000 | **1.350** |
| | Acadêmico 1 | 1 andar × 4 labs × 20 alunos | 80 | |
| | Acadêmico 2 | 5 salas × 50 alunos | 250 | |
| | Biblioteca | | 20 | |
| **Professores** | Pesquisa e Extensão (Acad. 2, 1º andar) | 5 salas × 3 prof. | 15 | **95** |
| | Horistas | | 50 | |
| | Pós-graduação | | 5 | |
| | Pesquisa (Acad. 2, 2º andar) | 5 salas × 5 pesquisadores | 25 | |
| **Administrativos** | Prédio Administrativo | 5 andares × 20 func. | 100 | **134** |
| | CPD (Data Center) | | 20 | |
| | Biblioteca | | 14 | |
| **TOTAL GERAL** | | | | **1.579** |

---

## 4. Contagem de micros/estações cabeados (base para portas de switch)

| Prédio | Micros | Servidores | Locais técnicos | Lances verticais |
| :--- | ---: | ---: | ---: | ---: |
| Administrativo | 100 | — | 5 | 4 |
| Acadêmico 1 | 105 | — | 7 | 6 |
| Acadêmico 2 | ~20 + labs ⚠️ | 5 + labs ⚠️ | 3 | 2 |
| Biblioteca | 34 | — | 2 | 1 |
| Data Center | 20 (CPD) | 14 VMs + clusters | 1 (+2 racks dedicados) | 0 (vão livre) |
| **Subtotal base** | **~279 + labs** | **19+** | **18** | **13** |

**Valor já consolidado no projeto de cabeamento (Etapa 4, entregue):**

- **468 pontos** de rede projetados (base + **20% de escalabilidade**) → base implícita de **390 pontos**.
- **17 patch panels CAT 6** + **9 patch panels CAT 6A blindado**.
- 394 conectores keystone, 936 patch cords, 234 espelhos duplos.

> ⚠️ **Restrição de consistência para a Etapa 5:** a soma das portas de acesso dos switches selecionados **deve conversar com os 468 pontos e com os 26 patch panels já dimensionados**. Se a Etapa 5 chegar a um número muito diferente, é preciso ou justificar a diferença ou revisar a planilha de cabeamento.
> A diferença entre `~279 micros` de mesa e `390 pontos` base é absorvida por: pontos do 2º andar do Acadêmico 2 ("Dimensionar"), servidores, APs Wi-Fi, impressoras, telefonia IP e pontos de reserva por sala.

---

## 5. Distâncias e planta do campus

### 5.1 Distâncias ao Data Center (backbone de campus, rotas subterrâneas)

| Origem (sala de equipamentos do térreo) | Distância linear | Cabo dimensionado |
| :--- | ---: | ---: |
| Prédio Administrativo | 30 m | 55,2 m |
| Prédio Acadêmico 1 | 40 m | 67,2 m |
| Prédio Acadêmico 2 | 110 m | 151,2 m |
| Biblioteca | **160 m** | 211,2 m |
| **Total** | **340 m** | **484,8 m** |

> **Todas as rotas de campus excedem os 100 m normativos do par trançado** → fibra óptica obrigatória.

### 5.2 Jardins internos

- Área ≈ **6.400 m²** → cobertura Wi-Fi externa com **8 APs** em postes de 4 m (Etapa 4, entregue).

### 5.3 Pé-direito adotado

- **4 m por pavimento** (usado no cálculo do backbone vertical).

---

## 6. Referências cruzadas

| Precisa de… | Ver |
| :--- | :--- |
| Requisitos de QoS por laboratório e as 4 classes de serviço da EEC | `04-labs-e-qos.md` |
| Materiais, metragens e topologia física do cabeamento | `05-cabeamento-consolidado.md` |
| Premissas assumidas e ambiguidades da fonte | `06-decisoes-e-premissas.md` |
| Texto original do enunciado | `01-enunciado-oficial.md` |
