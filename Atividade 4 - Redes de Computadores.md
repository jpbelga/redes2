**Atividade 4 \- Redes de Computadores II**

**Leonardo Dias do Carmo \- 14588256 (Lab 1\)**

**João Pedro Londe Franco Belga \- 14747260 (Lab2)**

**Leonardo Santos de Camargo \- 14615266 (Lab3)**

**Pedro Sarmento Lins \- 14603627 (Lab4)**

**Lab 01 \- Pesquisa em redes quânticas**

**Definição das frentes de pesquisa:**

- Distribuição quântica de chaves (QKD): projeto para medir a resiliência do protocolo de criptografia quântica conforme a distância e a atenuação do canal aumentam;  
- Protocolos de roteamento para repetidores quânticos: projeto para avaliar a eficácia de novos algoritmos de roteamento quântico, avaliando os impactos das trocas de emaranhamento (entanglement swapping) em roteadores quânticos;   
- Redes híbridas utilizando SDN (Software Defined Networks): projetos com controladores SDN para gerenciar dinamicamente a multiplexação óptica (WDM) e aplicar fatiamento de rede (network slicing), permitindo coexistir o tráfego clássico (bits) e o tráfego quântico (qubits) na mesma fibra ótica; 


**Infraestrutura de rede e computacional**

* **Componentes quânticos:** geradores de fótons (lasers atenuados), detectores de fótons únicos SPADs (Single-Photon Avalanche Diodes) e módulos FPGA dedicados ao processamento de sinal em baixo nível (captura de *timestamps* e tradução de pulsos em bits);  
* **Meio de transmissão:** bobinas de fibra óptica escura (20 km a 100 km) e atenuadores ópticos variáveis para simulação de ruído e atenuação.   
* **Equipamentos de rede:** switches ópticos e elétricos, multiplexadores WDM e roteadores com suporte a PTP (*Precision Time Protocol*) para sincronização em nanossegundos.   
* **Monitoramento:** equipamentos de bancada como o analisador de espectro óptico para medir o vazamento de ruído entre canais; 

**Aplicações e serviços**

* **KMS (*Key Management System*):** software central que atua como cofre, recebendo as chaves geradas pelos equipamentos de QKD, realizando o gerenciamento do seu ciclo de vida e disponibilizando-as via API para os equipamentos de rede;  
* **Controlador SDN:** aplicação centralizada (ONOS/OpenDaylight) para orquestração dinâmica da infraestrutura, gerenciando rotas ópticas e o fatiamento de rede (*network slicing*);  
* **Simuladores (NetSquid):** instâncias de software emulam o comportamento de repetidores quânticos, permitindo o teste de algoritmos de roteamento antes da implementação física;  
* **Stack de telemetria:** ferramentas (Grafana/Prometheus) para monitoramento em tempo real do QBER (quantum bit error), vazão de dados criptografados e integridade da rede.  
* **Gateway de acesso:** implementação de tradução NAT64/DNS64 para conexão entre a rede de pesquisa (IPv6 nativo) e a infraestrutura do campus (IPv4);

### **Especificação de requisitos de QoS (Qualidade de Serviço)**

Para garantir a integridade dos experimentos, a estratégia de QoS implementa o isolamento de fluxos através de filas de prioridade e marcações DSCP, assegurando que o tráfego crítico de pesquisa não seja degradado por cargas acadêmicas.

* **Classe crítica (controle e sinalização):** engloba o protocolo PTP (sincronização de relógio) e mensagens de controle SDN.  
  * **Requisitos:** Latência \< 5ms, Jitter \< 500µs, perda zero.  
  * **Marcação:** DSCP EF (Expedited Forwarding).  
* **Classe de pesquisa (dados quânticos/QKD):** engloba o tráfego de chaves entre nós e telemetria bruta de rede.  
  * **Requisitos:** Largura de banda garantida de 1 Gbps, prioridade estrita.  
  * **Marcação:** DSCP AF41.  
* **Classe Acadêmica (Simulações e Acesso):** Engloba o tráfego de usuários, simulações em *containers* e videocolaboração.  
  * **Requisitos:** Latência \< 100ms, tráfego *best-effort* com limitação de banda (*policing*).  
  * **Marcação:** DSCP Default (0).  
* **QBER (*Quantum Bit Error Rate*):** A métrica de fidelidade primária. O sistema exige uma QBER máxima de **11%**; 

**Lab2 \-  Monitoramento e Modelagem Climática**  
**Definição das frentes de Pesquisa:**

O laboratório atua na recepção, processamento e modelagem preditiva de dados climáticos. A pesquisa envolve a coleta contínua de telemetria de sensores oceânicos, o pré-processamento rápido desses dados nas estações locais do laboratório, e o acionamento de modelos de simulação numérica. O escopo também engloba a colaboração internacional, com a troca periódica de grandes volumes de bases históricas e resultados com institutos parceiros no exterior.

**Aplicações e Serviços**

* **Ingestão e Tratamento:** Serviços executados nas máquinas do laboratório responsáveis por receber, filtrar e normalizar o fluxo de dados brutos emitidos pelos sensores remotos.  
* **Computação de Modelos:** Aplicações de comunicação direta entre as estações do laboratório e o cluster, encarregadas de transferir as matrizes de dados já preparadas para a execução das simulações climáticas pesadas.  
* **Dashboards de Séries Históricas (Intranet):** Sistemas web para acesso interno, permitindo que os pesquisadores visualizem graficamente os dados dos sensores e o cruzamento com o histórico climático.  
* **Transferência Internacional:** Serviços de rede configurados para a exportação maciça das bases de dados e resultados das simulações para outras universidades.

**Infraestrutura de Rede e Computacional**

* **No Laboratório (Prédio de Pesquisa e Extensão):** Estações de trabalho operando como o ponto de entrada da arquitetura, rodando com endereçamento IPv6 nativo.  
* **No Data Center:** Um cluster computacional equipado com CPUs e GPUs, montado sobre a infraestrutura virtualizada do campus, dedicado exclusivamente a processar os modelos matemáticos alimentados pelo laboratório.  
* **Conectividade Backbone (Lab \<\> Data Center):** O tráfego crítico da pesquisa flui entre o Prédio Acadêmico 2 (onde fica o laboratório) e o prédio do Data Center. A rede precisa garantir que o repasse de dados da máquina local para o cluster ocorra de forma imediata e fluida.

**Especificação de Requisitos de QoS**

* **Comunicação Lab \<\> Data Center:** A comunicação contínua entre as máquinas do laboratório e o Data Center exige métricas que excedem a Tabela ITU padrão. O atraso deve ficar na casa dos microssegundos \< 1ms, com variação (jitter) praticamente nula e perda de pacotes zero, para que o cluster não fique ocioso esperando I/O.  
* **Acesso aos Dashboards:** Baseado nos requisitos para "Intranet (Web)" e "Web-browsing \- HTML".  
  * **Vazão:** 45 Kbps em média por estação.  
  * **Atraso fim-a-fim:** Preferido \< 2s/página, aceitável \< 4s/página.  
  * **Perda de pacotes:** Zero.  
* **Colaboração Internacional:** Baseado nos requisitos para "Transferência / Recuperação de Arquivos".  
  * **Vazão:** 10 Kbps a 100 Mbps.  
  * **Atraso fim-a-fim:** Preferido \< 15s, aceitável \< 60s.  
  * **Perda de pacotes:** Zero tolerância à perda de pacotes para garantir a integridade das bases de dados.

**Lab 03 \- Telemedicina Avançada e Cirurgia Robótica de Longa Distância**

**Definição das frentes de pesquisa:**

Transmissão de Vídeo Cirúrgico em Ultra-Alta Definição (4K/8K) com Baixíssima Latência: Projeto voltado para o estudo de codecs de vídeo compressivos e protocolos de transporte que permitam enviar o feed visual do campo cirúrgico (frequentemente estereoscópico/3D) do Brasil para o cirurgião nos EUA sem causar fadiga visual ou atraso na tomada de decisão.

* **Teleoperação Háptica Intercontinental:** Pesquisa focada na transmissão dos comandos de movimento do médico (nos EUA) para os braços robóticos no hospital receptor (no Brasil) e no retorno do feedback de força (tato). O objetivo é mitigar e compensar os efeitos do atraso de propagação física causado pela distância geográfica.  
* **Redundância Crítica e Failover de Sessão:** Projeto focado em arquiteturas de rede multi-homing (múltiplos provedores de trânsito internacional e cabos submarinos distintos) com comutação de pacotes em nanossegundos, garantindo que a sessão cirúrgica nunca caia, mesmo em caso de rompimento de um cabo de fibra óptica principal.

**Aplicações e Serviços:**

* **Sistema de Streaming Médico (WebRTC / SRT Modificado):** Protocolos adaptados para o transporte de streaming de vídeo 4K a 60fps sobre redes UDP com mecanismos customizados de ARQ (Automatic Repeat reQuest) e FEC (Forward Error Correction) para corrigir perdas de pacotes sem adicionar latência.  
* **Middleware de Teleoperação de Missão Crítica:** Software responsável por empacotar dados de sensores e atuadores robóticos, utilizando criptografia leve de fluxo (para não adicionar atraso) e carimbo de tempo de alta precisão.  
* **Console de Simulação Virtual e Gêmeo Digital Cirúrgico:** Aplicação executada na ponta do cirurgião que prevê visualmente a posição do robô em milissegundos no futuro, ajudando o médico a antecipar o movimento caso haja oscilações na rede.

**Infraestrutura de Rede e Computacional:**

* **No Laboratório / Hospital de Operação:**   
  * Conexão direta ao Core de uma rede acadêmica de alta performance (como a rede ANSP ou RNP no Brasil, conectada à Internet2 nos EUA).  
  * Roteadores de borda com suporte a Hardware-based Packet Forwarding e políticas estritas de enfileiramento (LLQ \- Low Latency Queuing).  
  * Servidores locais com placas de captura de vídeo médicas de grau cirúrgico e processamento FPGA para codificação de vídeo em tempo real na escala de microssegundos.

* **No Data Center / Nuvem de Borda (Edge Cloud):**   
  * Pontos de Presença (PoPs) internacionais estrategicamente localizados nas capitais e nos pontos de ancoragem dos cabos submarinos para monitoramento de rotas e processamento de segurança.

**Especificação de Requisitos de QoS:**

As métricas para este laboratório precisam ser rigorosas pois lidam com tráfego de suporte à vida (Life-Critical Traffic):

* **Vídeo Cirúrgico / Fluxo de Imagens (4K UHD):**  
  * **Vazão (Throughput):** Alta e estável (entre 25 Mbps e 50 Mbps por câmera/ângulo).  
  * **Atraso fim-a-fim (Latência):** Crítico (\< 100ms intercontinental). O atraso total perceptível pelo olho humano (vídeo \+ comando) deve ser inferior a 150ms para que a cirurgia seja segura. O limite físico da luz na fibra entre EUA-Brasil gira em torno de 60-70ms, restando pouca margem para processamento de rede.  
  * **Jitter:** Próximo a zero (\< 2ms). Variações na chegada dos frames de vídeo causam "engasgos", o que é inaceitável durante uma incisão.  
  * **Perda de pacotes:** \< 0.1% (Tolerância baixíssima; o uso de técnicas como FEC deve reconstruir os frames perdidos na camada de aplicação).

* **Sinais de Controle Robótico e Feedback Háptico:**  
  * **Vazão:** Baixa (500 Kbps a 1 Mbps), porém com alta frequência de pacotes pequenos.  
  * **Atraso fim-a-fim:** Ultra-Crítico (\< 20ms na rede interna do campus / \< 80ms no tráfego internacional).  
  * **Jitter:** \< 1ms.  
  * **Perda de pacotes:** Zero absoluto (0%). A perda de um comando de parada ou recuo do bisturi pode causar danos físicos irreversíveis ao paciente.

**Lab 04 \- Internet das Coisas (IoT) em Larga Escala e Infraestruturas Urbanas Inteligentes**

**Definição das frentes de pesquisa:**

* **Monitoramento de Cidades Inteligentes e Redes Sensoras Densas:** Projeto focado no desenvolvimento de algoritmos de agregação de dados e protocolos de roteamento eficientes para coletar, em tempo real, informações de milhares de sensores espalhados pela infraestrutura urbana (bueiros inteligentes, qualidade do ar, iluminação pública e sensores de integridade estrutural em pontes).  
* **Sistemas de Transporte Inteligente (ITS) e Comunicação V2X (Vehicle-to-Everything):** Pesquisa voltada para a comunicação direta e coordenada entre veículos autônomos/conectados e a sinalização urbana (semáforos de fluxo adaptativo e alertas de acidentes na pista), visando a otimização do tráfego urbano e segurança viária.  
* **Redes Não-Terrestres (NTN) e Integração com Constelações de Satélites LEO (Low Earth Orbit):** Projeto para integrar o ecossistema de IoT da universidade com comunicação via satélites de órbita baixa, garantindo cobertura de conectividade para sensores de pesquisa em áreas remotas ou rurais onde a infraestrutura terrestre de telecomunicações é inexistente.

**Aplicações e Serviços:**

* **Brokers de Mensageria Massiva (MQTT / CoAP Clusterizado):** Plataformas de software altamente escaláveis, configuradas no modelo Publish-Subscribe, otimizadas para processar milhões de conexões simultâneas e gerenciar o estado de dispositivos IoT com restrição de energia e processamento.  
* **Bancos de Dados de Séries Temporais (TimescaleDB / InfluxDB):** Sistemas gerenciadores de banco de dados otimizados para armazenar e indexar fluxos contínuos de telemetria baseados em carimbos de tempo (*timestamps*), permitindo consultas analíticas rápidas sobre o histórico da cidade.  
* **Motores de Processamento de Eventos em Tempo Real (Complex Event Processing \- CEP):** Softwares de análise preditiva (como Apache Flink) que filtram e cruzam os dados dos sensores urbanos ao vivo para disparar alertas automáticos de enchentes, congestionamentos ou falhas de energia.

**Infraestrutura de Rede e Computacional:**

**No Laboratório / Campus Universitário:** \* Estações base baseadas em redes de longo alcance e baixa potência (**LoRaWAN** e **NB-IoT**) instaladas nos tetos dos prédios do campus para criar a cobertura de rádio que coletará os dados dos sensores externos.

* Gateways industriais de rede com capacidade de processamento em névoa (*Fog Computing*), capazes de filtrar e compactar os dados recebidos antes de enviá-los para o backbone principal da faculdade.  
* Antenas receptoras de rastreamento satelital automatizado para comunicação em tempo real com redes de microssatélites.

**No Data Center / Nuvem de Borda (Edge Cloud):** \* Um cluster de computadores de alto rendimento configurado para hospedar as plataformas de gerenciamento urbano, utilizando virtualização por containers (Kubernetes) para escalar dinamicamente as réplicas dos servidores de mensageria à medida que novos sensores entram na rede.

**Especificação de Requisitos de QoS:**

As métricas para este laboratório lidam com os desafios de **Massive IoT (MTC \- Massive Machine Type Communication)**, caracterizado pelo volume absurdo de conexões e tráfego intermitente:

**Telemetria de Redes Sensoras Densas (Sinais MQTT / CoAP):**

* **Vazão (Throughput):** Individualmente ultra-baixa (poucos Bytes a 5 Kbps por mensagem de sensor), mas o volume total exige largura de banda agregada estável no gateway devido à concorrência de milhares de dispositivos.  
* **Atraso fim-a-fim (Latência):** Tolerável (\< 1s para sensores rotineiros como umidade e temperatura; \< 50ms para sensores críticos como detecção de falha elétrica ou colapso estrutural).  
* **Jitter:** Não crítico (\< 500ms). Oscilações na chegada de pacotes isolados de sensores climáticos não quebram o sistema.  
* **Perda de pacotes:** \< 5% para dados históricos não urgentes (a perda de uma leitura de temperatura isolada é compensada pela leitura do minuto seguinte).

**Mensagens de Segurança de Trânsito / Comunicação V2X:**

* **Vazão:** Baixa a moderada (10 Kbps a 100 Kbps por veículo), porém enviadas em rajadas extremamente rápidas.  
* **Atraso fim-a-fim (Latência):** **Crítico (\< 10ms)**. Mensagens enviadas por um semáforo inteligente avisando um carro sobre um pedestre cruzando a rua precisam de prioridade máxima de transmissão.  
* **Jitter:** Baixo (\< 5ms).  
* **Perda de pacotes:** **Zero tolerância (0%)** para alertas de segurança e emergência urbana.

### **Parte 2: Especificação de requisitos de QoS das aplicações da EEC**

Para garantir que as aplicações de todos os laboratórios funcionem sem interferências mútuas na rede da EEC, o tráfego foi unificado e priorizado em **4 Classes de Serviços**, ordenadas da maior para a menor prioridade:

**1\. Classe Crítica (Alta Prioridade Absoluta)**

* **Aplicações:** Sinais de Controle Robótico (**Lab 03**) e Alertas de Segurança V2X (**Lab 04**).  
* **Objetivo:** Garantir latência ultra-baixa (\<5ms local) e perda zero para fluxos que envolvem segurança física e suporte à vida.

**2\. Classe de Tempo Real (Prioridade Alta)**

* **Aplicações:** Transmissão de Vídeo Cirúrgico 4K (**Lab 03**) e Sincronização e Controle SDN (**Lab 01**).  
* **Objetivo:** Garantir banda contínua e constante para fluxos de mídia e sinalização que não toleram variações de atraso (jitter).

**3\. Classe de Dados em Lote (Prioridade Média)**

* **Aplicações:** Comunicação Lab-Cluster de HPC (**Lab 02**), Transferências Internacionais (**Lab 02**) e Chaves Quânticas (**Lab 01**).  
* **Objetivo:** Suportar alta vazão de dados (Throughput), aceitando que o início da transmissão sofra pequenos atrasos em favor das classes de tempo real.

**4\. Classe de Serviços Gerais / Melhor Esforço (Prioridade Baixa)**

* **Aplicações:** Ingestão de Sensores IoT comuns (**Lab 04**), Dashboards de intranet (**Lab 02**) e navegação web geral da faculdade.  
* **Objetivo:** Consumir a banda residual da rede, operando sem garantias rígidas de desempenho.

| Classe de Serviço | Aplicações Associadas | Vazão (Throughput) | Atraso Máximo (Latência) | Perda de Pacotes Tolerável |
| :---- | :---- | :---- | :---- | :---- |
| **1\. Crítica** | Controle Robótico e Alertas V2X | Baixa (Até 2 Mbps) | \< 5ms (Local) / \< 80ms (Intercontinental) | **0% (Zero Tolerância)** |
| **2\. Tempo Real** | Vídeo 4K e Sincronização Quântica | Alta (25 a 50 Mbps) | \< 20ms (Local) / \< 100ms (Intercontinental) | \< 0.1% |
| **3\. Dados em Lote** | Dados de Modelagem e Chaves QKD | Altíssima (Até 1 Gbps) | \< 1ms (Local) / \< 15s (Internacional) | 0% (Garantia de integridade) |
| **4\. Serviços Gerais** | Sensores Urbanos e Web/Intranet | Baixa (Kbps por dispositivo) | \< 1s (Sensores) / \< 2s (Web) | \< 5% (Sensores) / \< 1% (Web) |

