#### **João Pedro Londe Franco Belga \- 14747260**

#### **Pedro Sarmento Lins \- 14603627**

#### **Leonardo Santos de Camargo \- 14615266**

#### **Leonardo Dias do Carmo \- 14588256**

#### 

#### **1- Cabeamento Horizontal**

#### **1.1. Definição da Escalabilidade do Projeto**

Para garantir a longevidade da infraestrutura e mitigar custos com readequações precoces, adotou-se uma taxa de escalabilidade de **20%** sobre a quantidade base de usuários e estações. Esse valor atende à premissa normativa de manter a projeção de reserva entre 10% e 30%. Com essa margem de segurança, o projeto totaliza **468 pontos** de rede projetados/excedentes.

#### **1.2. Tipologia de Passagem e Rotas**

A definição das rotas e do confinamento dos cabos considerou as restrições físicas de cada prédio:

* **Distribuição por Teto e Parede:** Nos edifícios Administrativo, Biblioteca e Acadêmico 1, a espinha dorsal do cabeamento correrá pelo teto em eletrocalhas suspensas, com as ramificações descendo pelas paredes através de canaletas aparentes até as áreas de trabalho.  
* **Distribuição por Piso Elevado:** O Data Center (ambiente de vão livre) e o 2º Andar do Prédio Acadêmico 2 (Laboratório de Pesquisa Climática) utilizarão piso elevado. Isso facilita o manejo de rotas com alta densidade de cabos e o resfriamento dos equipamentos.  
* **Infraestrutura Passiva:** Para suportar toda essa estrutura de passagem em ambos os métodos, foi dimensionado um total de **1.543 metros** de eletrocalhas e canaletas.

#### **1.3. Categorias de Cabeamento e Desempenho**

A especificação do tipo de cabo de par trançado foi dividida de acordo com os requisitos de Qualidade de Serviço (QoS) das aplicações de cada setor:

* **Cabo UTP CAT 6:** Destinado às salas de aula, biblioteca e áreas administrativas. É perfeitamente capaz de sustentar conexões Gigabit Ethernet para sistemas web, ERPs e tráfego de escritório padrão. Foram projetados **6.746,3 metros** desta categoria.  
* **Cabo F/UTP CAT 6A Blindado:** Uso exclusivo no cluster do Data Center e no Laboratório de Modelagem Climática. A blindagem atua mitigando interferências eletromagnéticas, garantindo a performance de 10 Gbps em 500 MHz exigida pela tolerância rigorosa de atraso (microssegundos) no tráfego Leste-Oeste e zero perda de pacotes. O projeto demanda **7.260 metros** deste cabo.

#### **1.4. Localização da Sala de Equipamentos**

Em conformidade com a arquitetura estabelecida, a consolidação do cabeamento horizontal ocorrerá centralizada no espaço delimitado como "Local Técnico" no desenho de cada respectivo andar, minimizando distâncias assimétricas e concentrando os Racks de distribuição.

#### **1.5. Metodologia de Cálculo e Levantamento de Materiais**

A metragem linear dos cabos foi estimada utilizando a norma da distância média geométrica a partir do Local Técnico, onde soma-se o cabo mais longo com o mais curto, divide-se por dois, e multiplica-se pelo número de pontos, aplicando um fator de folga técnica de 10% (multiplicador de 1,1) para descidas, curvas e acomodação nos racks.

| Resumo | Tipo de Material | Total |
| ----- | :---- | ----- |
| **Pontos (Excedente)** |  | 468 |
| **Metragem Total (m)** | CAT 6 | 6746,3 |
|  | CAT 6A blindado | 7260 |
| **Patch Panels** | CAT 6 | 17 |
|  | CAT 6A blindado | 9 |
| **Conectores Keystone** |  | 394 |
| **Patch Cords** |  | 936 |
| **Espelhos Duplos** |  | 234 |
| **Eletrocalhas (m)** |  | 1543 |

Link para a planilha detalhada: [Cabeamento Estruturado](https://docs.google.com/spreadsheets/d/1_G-08RiVxRjrPAncnTYQ7kSfTgp8ONaFMwmzCcCFg1k/edit?usp=sharing)

**2- Cabeamento Vertical**

**2.1. Arquitetura do Backbone**

Seguindo a topologia estrela do cabeamento estruturado, o backbone foi dividido em dois níveis: (i) **intra-prédio**, ligando o Local Técnico de cada andar à sala de equipamentos do térreo do prédio \- 13 lances no total (4 no Administrativo, 6 no Acadêmico 1, 2 no Acadêmico 2 e 1 na Biblioteca; o Data Center é um vão livre de pavimento único e não possui vertical); e (ii) **de campus**, ligando o térreo de cada prédio à sala de equipamentos do Data Center, em 4 rotas subterrâneas.

**2.2. Tipo de Cabo e Justificativa (parâmetros de QoS)**

A escolha da fibra óptica para todo o backbone decorre diretamente dos parâmetros de QoS vistos em aula:

* **Vazão:** os lances verticais agregam o tráfego de andares inteiros (até 80 micros em um andar de laboratório), de modo que os uplinks operam em Gigabit/10 Gigabit Ethernet \- acima do que seria confortável sustentar em par trançado ao longo de shafts e rotas externas.  
* **Taxa de erro:** a fibra é imune a interferências eletromagnéticas, mantendo BER na faixa de 10⁻¹² e, portanto, perda de pacotes próxima de zero, requisito das aplicações de dados da tabela ITU.  
* **Latência:** com velocidade de propagação de 2×10⁸ m/s na fibra, a maior rota do campus (160 m, Biblioteca → Data Center) adiciona apenas \~0,8 µs de atraso de propagação \- desprezível frente aos limites da tabela ITU (ex.: 150 ms para voz).

Foram especificados dois tipos: **OM4 multimodo 12 fibras (LSZH)** nos lances intra-prédio, pois as distâncias são curtas (máx. 44 m) e os transceivers multimodo são mais baratos; e **OS2 monomodo 12 fibras** nas rotas externas de campus, adequada a distâncias maiores e a lançamento subterrâneo.

**2.3. Escalabilidade e Disponibilidade**

Cada lance usa cabo de 12 fibras com apenas 2 ativas (1 par por uplink). As fibras excedentes cumprem dupla função: escalabilidade acima da margem de 20% adotada no projeto e redundância \- em caso de rompimento de uma fibra, o enlace é remanejado no próprio DIO, aumentando a disponibilidade da rede sem custo adicional de lançamento.

**2.4. Rotas dos Cabos**

Nos prédios, os cabos sobem por shaft junto à área do elevador (adjacente ao Local Técnico em todos os andares), em eletrocalha vertical dedicada. No campus, as rotas são subterrâneas em duto, acompanhando os passeios dos jardins internos, com caixas de passagem a cada 40 m. As distâncias adotadas (estimadas do diagrama de dimensões): Administrativo 30 m, Acadêmico 1 40 m, Acadêmico 2 110 m e Biblioteca 160 m até o Data Center.

**2.5. Metodologia de Cálculo**

Comprimento de cada lance \= (pé-direito de 4 m × nº de pavimentos \+ 2 × 5 m de lançamento horizontal \+ 2 × 3 m de sobra de rack) × 1,1 de folga técnica \- o mesmo critério de folga da Parte 1\. Nas rotas de campus, a folga aplicada é de 20%, cobrindo a sinuosidade dos dutos. Cada extremidade de cabo é terminada por fusão em pigtails LC acomodados em DIO: um DIO 12F no rack de cada andar (racks já previstos no cabeamento horizontal) e um DIO consolidador no térreo de cada prédio; no Data Center, um rack 12U dedicado termina as 4 rotas de campus.

**2.6. Resumo de Materiais**

| Item | Quantidade |
| ----- | ----- |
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

Link para a planilha detalhada: [Premissas do Cabeamento Vertical (Backbone)](https://docs.google.com/spreadsheets/d/1MB8Qf6R7PUv9lWQZrxqka808vfULqOJutrOdVJXMrFU/edit?usp=sharing)

### **3\. Cabeamento do Campus**

A conexão das salas de equipamentos do térreo de cada edifício (Prédio Acadêmico 1, Prédio Acadêmico 2, Prédio Administrativo e Biblioteca) com a sala de equipamentos centralizada no Data Center constitui o backbone de campus, distribuído em uma topologia estrela através de 4 rotas externas.

#### **3.1. Arquitetura do Backbone de Campus**

O sistema interconecta os Distribuidores Internos Ópticos (DIOs) localizados nos racks dos Locais Técnicos do térreo de cada edificação ao rack consolidador exclusivo do backbone de campus, situado no interior do Data Center.

#### **3.2. Tipo de Cabo e Justificativa (parâmetros de QoS)**

Para toda a interconexão externa do campus, adotou-se o uso de **Cabo de Fibra Óptica Monomodo (OS2) de 12 fibras**.

* **Vazão e Distância:** A distância entre as edificações e o Data Center ultrapassa o limite normativo de 100 metros estabelecido para o cabeamento metálico (par trançado). A Biblioteca encontra-se a 160 metros e o Prédio Acadêmico 2 a 110 metros. A fibra monomodo (OS2) garante a largura de banda necessária para uplinks de 10 Gbps ou superiores, agregando o tráfego de edifícios inteiros sem atenuação.  
* **Imunidade Eletromagnética (Taxa de Erro):** Por ser um meio totalmente dielétrico, a fibra óptica é imune a interferências eletromagnéticas externas e descargas atmosféricas, o que é mandatório para rotas que cruzam áreas abertas, mantendo a taxa de erro de bits (BER) na faixa de 10 elevado a \-12 (perda de pacotes próxima a zero).  
* **Latência:** Com a velocidade de propagação do sinal na fibra, a rota mais longa (Biblioteca, 160 m) adiciona um atraso de propagação de apenas \~0,8 µs, valor desprezível perante os requisitos da tabela ITU.

  #### **3.3. Escalabilidade e Disponibilidade**

Cada um dos 4 lances de campus utiliza um cabo de 12 fibras, sendo que apenas 2 fibras estarão ativas inicialmente (1 par para o uplink óptico). As 10 fibras escuras (excedentes) em cada cabo garantem uma escalabilidade futura muito superior à margem base de 20% do projeto, além de prover redundância imediata: no caso de rompimento de uma via, o enlace pode ser manobrado no próprio DIO sem necessidade de novo lançamento de cabos.

#### **3.4. Rotas dos Cabos**

* **Trajeto e Confinamento:** O cabeamento adotará uma rota inteiramente subterrânea, saindo dos shafts dos prédios e cruzando os jardins internos até o Data Center.  
* **Tubulação:** Os cabos serão alojados em dutos subterrâneos de PEAD (Polietileno de Alta Densidade) corrugado, oferecendo proteção mecânica contra esmagamento, umidade e roedores.  
* **Caixas de Passagem:** Para viabilizar o puxamento dos cabos dentro dos limites de tração mecânica e permitir manutenções, previu-se a instalação de caixas de passagem em alvenaria/concreto no piso a cada 40 metros de linha reta ou em pontos com curvaturas. Diante da distância linear total de 340 metros, foram dimensionadas 9 caixas de passagem distribuídas pelo campus.

  #### **3.5. Metodologia de Cálculo**

O cálculo da metragem de compra dos cabos ópticos externos seguiu a fórmula:

*Comprimento do Cabo \= (Distância Linear \+ 10 m de subida/descida \+ 6 m de sobra no rack) × 1,2 (folga de sinuosidade)*

A folga de 20% (multiplicador 1,2) é adotada especificamente para o cabeamento de campus para absorver as curvas e desvios naturais do terreno e dos dutos subterrâneos.

**Tabela de Dimensionamento do Comprimento de Cabos (Campus):**

| Origem (Térreo) | Destino | Dist. Linear | Subidas \+ Sobras (Rack) | Folga Sinuosidade (20%) | Metragem Final do Cabo |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Prédio Administrativo | Data Center | 30 m | 16 m | \+ 9,2 m | **55,2 m** |
| Prédio Acadêmico 1 | Data Center | 40 m | 16 m | \+ 11,2 m | **67,2 m** |
| Prédio Acadêmico 2 | Data Center | 110 m | 16 m | \+ 25,2 m | **151,2 m** |
| Biblioteca | Data Center | **160 m** | 16 m | \+ 35,2 m | **211,2 m** |

#### 

#### **3.6. Resumo de Materiais do Campus**

Abaixo estão discriminados os quantitativos e especificações de materiais passivos demandados exclusivamente pela execução do Backbone de Campus (cujos totais consolidam a lista geral do projeto):

* **Cabo Óptico OS2 12F Monomodo (Uso Externo):** 484,8 metros.  
* **Rack de Telecomunicações de 19" (12U):** 1 unidade instalada no Data Center, dedicada à terminação e organização das rotas externas.  
* **Distribuidor Interno Óptico (DIO) 48 Portas / 48F:** 1 unidade instalada no rack 12U do Data Center, unificando a chegada dos 4 cabos de campus (4 lances $\\times$ 12 fibras).  
* **Distribuidor Interno Óptico (DIO) 12 Portas / 12F:** 4 unidades, sendo uma instalada no rack do andar térreo de cada edifício para a terminação individual do respectivo cabo de campus.  
* **Pigtails LC e Fusões Ópticas:** 96 unidades, calculadas a partir da fusão de todas as 12 fibras de cada um dos 4 cabos em ambas as extremidades ($4 \\times 12 \\times 2$).  
* **Cordões Ópticos (Patch Cords) LC-LC Monomodo:** 16 unidades. Utilizados para conectar as fibras ativas dos DIOs aos switches de rede (4 lances $\\times$ 2 fibras ativas $\\times$ 2 extremidades).  
* **Duto Subterrâneo PEAD Corrugado:** 340 metros (equivalente à soma das distâncias lineares estimadas).  
* **Caixas de Passagem Subterrâneas (Alvenaria/Concreto):** 9 unidades instaladas ao longo dos jardins.

### 

### **4- Rede Wireless – Jardins e Espaços Públicos**

**4.1. Localização dos pontos de acesso** O jardim central é grande (cerca de 6.400 m²). Para cobrir tudo sem deixar "pontos cegos", vamos usar **8 Access Points (APs) externos**.. Eles ficarão bem distribuídos pelo jardim e perto da entrada dos prédios. Para o sinal espalhar bem, os APs serão instalados em postes com uns 4 metros de altura.

**4.2. Tipo de cabo**: como a distância do Data Center até as pontas do jardim (como a Biblioteca) passa de 100 metros, o cabo de rede comum não serve. Vamos fazer o seguinte:

* **Até os postes:** Cabo de **Fibra Óptica (Monomodo)** ligando o Data Center até a base de cada poste. A fibra não sofre interferência nem queima com raios.  
* **No poste (até o AP):** Na base do poste, a fibra entra numa caixa blindada e vira cabo de rede normal. Dali até o AP (no alto do poste), vamos usar um cabo **UTP Categoria 6A Blindado e com proteção solar (capa UV)**.

**4.3. Rota dos cabos**: tudo subterrâneo. A fibra óptica sai do Data Center e vai por baixo da terra, contornando o jardim até chegar nos postes. Os cabos vão passar por dentro de tubos de plástico bem resistentes (eletrodutos PEAD corrugados). A cada 30 metros, ou onde houver curva, vamos colocar uma caixa de passagem no chão para facilitar a manutenção.

**4.4. Cálculo das quantidades (Estimativa)**

**I. Racks no Data Center:**

* **1 Rack de Telecom** (padrão 19") só para organizar os cabos e equipamentos do Wi-Fi do jardim, separado dos servidores principais.

**II. Materiais e Equipamentos:**

* **Patch Panel de Fibra:** 1 DIO de 24 portas (vai no rack do Data Center para organizar as pontas das fibras).  
* **Cabo de Fibra Óptica (Externo):** \~ 800 metros (somando a ida do Data Center até os 8 postes, já com sobras).  
* **Cabo de Rede (UTP Cat 6A Blindado/UV):** \~ 40 metros (uns 5 metros por poste para subir até o AP).  
* **Tubulação subterrânea:** \~ 800 metros de Eletroduto PEAD.  
* **Conectores:** 32 pigtails/conectores de fibra (para o DC e para os postes) e 16 conectores RJ-45 blindados para o cabo de rede.  
* **Equipamentos:** 1 Switch de fibra no Data Center e 8 caixas herméticas (uma em cada poste, contendo o conversor de fibra para cabo de rede e o injetor de energia PoE).

