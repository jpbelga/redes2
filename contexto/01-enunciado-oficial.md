# 01 — Enunciado Oficial (transcrição fiel)

> **Fonte:** `PCS3724-+Redes+II+2026+ProjetoRede (1).pdf` — 27 slides, Versão 2026 (Maio/2026).
> Professores: Tereza Cristina Carvalho, Regina Melo Silveira, Fernando Frota Redigolo.
> Esta é a **fonte da verdade**. Em caso de conflito com qualquer outro documento do projeto, este arquivo prevalece.

---

## 1. Premissas do Projeto

### Premissas (1) — Campi

| Item | Conteúdo |
| :--- | :--- |
| a | A Universidade possui **2 campi** em São Paulo (**Perdizes** e **Vila Mariana**) e projeta a infraestrutura para um **novo campus na Lapa**. |
| b | No novo campus será criada a **Escola de Engenharia de Computação (EEC)**, com foco em **Tecnologias Digitais e Sustentabilidade**. |
| c | Perdizes → Escola de Administração e Economia. Vila Mariana → Escola de Artes e Design. |
| d | Os **três campi devem ser interconectados** usando **serviços de concessionárias de telecomunicações**, e deve ser desenvolvido o projeto de redes do novo campus (Lapa). |

### Premissas (2) — EEC

| Item | Conteúdo |
| :--- | :--- |
| a | A EEC possui **5 prédios**. Existirá um **Prédio de Pesquisa e Extensão**, cujo **2º andar** terá **5 salas de laboratório de pesquisa**. Devem ser definidos os tipos de pesquisa de cada laboratório e as aplicações executadas neles. |
| b | Os laboratórios devem prever **colaboração internacional** com laboratórios renomados, com troca periódica de **grande volume de dados**, envolvendo **pelo menos 2 laboratórios** da EEC e seus parceiros internacionais. |
| c | O **único prédio com endereçamento IPv6** num primeiro momento é o de **Pesquisa e Extensão**. Os demais prédios operarão com **IPv4**. |
| d | Há **grande preocupação com segurança**. Contudo, **os laboratórios de pesquisa com requisito de banda larga e baixo atraso NÃO poderão estar ligados a firewalls tradicionais** devido à perda de desempenho. |

### Premissas (3) — Restrições técnicas

- As distâncias entre edificações estão nos diagramas. **Em cada andar existe um local técnico** onde ficarão os equipamentos de rede.
- Devem ser utilizados **switches de 16, 24 ou 48 portas**, com **portas configuráveis e auto-sense** para Ethernet, Fast Ethernet e Gigabit Ethernet.
- Quando aplicável, devem ser utilizadas **redes sem fio: WIFI e BT5**.
- **Apenas um desenho topológico** da rede, indicando de que lugares são cada grupo de micros/equipamentos. Não é necessário desenhar prédios e andares. **Indicar claramente as tecnologias de rede e velocidades utilizadas, bem como a quantidade de portas por equipamento ativo.**
- O prédio do **Data Center** é um **ambiente de vão livre, sem divisórias**. A infraestrutura do Data Center deve ser **virtualizada**, para otimizar recursos.

---

## 2. Enunciado do Projeto — as 7 partes exigidas

Desenvolva um projeto para o campus da escola e de sua interconexão com os demais campi, apresentando as seguintes partes:

1. **Detalhamento das Aplicações de Pesquisa.**
2. **Definição dos requisitos de QoS de todas as aplicações.**
3. **Projeto físico-lógico da rede local**, considerando:
   - a) Topologia física das redes.
   - b) Definição das tecnologias de rede.
   - c) Definição das VLANs:
     - I. Tipos de integrantes (usuários, equipamentos, localidades);
     - II. Classificação de priorização para cada uma.
   - d) Topologia lógica da rede.
   - e) Seleção de equipamentos.
4. **Endereçamento IPv4 e IPv6**
   - a) Definição das faixas de endereços para sub-redes e estações
     - Faixa IPv4: **`142.107.0.0/16`**
     - Faixa IPv6: **`20a1:db8::/32`**
   - b) **Solução de Integração IPv4 e IPv6.**
5. **Projeto físico-lógico da conexão com a rede WAN/MAN:**
   - a) Definição da topologia de rede conectando todos os campi.
   - b) Definição da tecnologia de rede.
   - c) **Parametrização dos valores DiffServ.**
   - d) Endereçamento IPv4 — faixa **`142.107.0.0/16`**
   - e) Endereçamento do acesso à rede WAN/MAN.
   - f) Especificação dos equipamentos de rede.
6. **Projeto da Solução de Segurança:**
   - a) Especificação da **Política de Segurança** da universidade.
   - b) Especificação dos **Serviços de Segurança**.
   - c) Especificação dos **Equipamentos de Segurança**.
7. **Descrição do modus-operandi do projeto como um todo.**
8. **Identificação dos pontos de inovação do projeto.**

> **Nota de transcrição:** o PDF numera as partes com erro de lista automática (1, 1, 1, 2, 4, 5, 6, 7). A numeração acima está normalizada para 8 itens lógicos; o que importa é a **cobertura integral** de todos eles.

---

## 3. Dados de dimensionamento fornecidos

### Vazão média por aplicação (camada de aplicação, exemplo EMBRATEL)

| Aplicação | Vazão |
| :--- | ---: |
| Correio-eletrônico | 45 Kbps |
| Sistemas de arquivo | 45 Kbps |
| Intranet (Web) | 45 Kbps |
| Aplicações ERP | 60 Kbps |
| Vídeo-conferência | 256 Kbps |
| Voz sobre IP | 8 Kbps |
| Vídeo 4K comprimido | 25 Mbps |
| Vídeo 4K sem compressão | 1,5 Gbps |
| Vídeo 8K comprimido | 1,0 Gbps |

### Tabela ITU de requisitos de QoS

| Tipo | Aplicação | Vazão Típica | Atraso fim-a-fim | Variação de Atraso | Perda de Pacotes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Áudio | Conversação de Voz | 4 a 64 K | < 150 ms preferido / < 400 ms limite | < 1 ms | < 3% |
| Áudio | Mensagem de Voz | 4 a 32 K | < 1 s reprodução / < 2 s gravação | < 1 ms | < 3% |
| Áudio | Fluxo de áudio de alta qualidade | 16 a 128 K | < 10 s | << 1 ms | < 1% |
| Vídeo | Videofone | 17 a 384 K | < 150 ms preferido / < 400 ms limite | — | < 1% |
| Dados | Web-browsing (HTML) | ~10 K | Preferido < 2 s/página / Aceitável < 4 s/página | N.A. | Zero |
| Dados | Transferência / Recuperação de Arquivos | 10 K a 100 M | Preferido < 15 s / Aceitável < 60 s | — | — |
| Dados | Jogos Interativos | < 1 K | < 200 ms | N.A. | Zero |
| Dados | Telnet | < 1 K | < 200 ms | N.A. | Zero |
| Dados | E-mail (acesso a servidor) | < 10 K | Preferido < 2 s / Aceitável < 4 s | N.A. | Zero |
| Dados | E-mail (transferência servidor a servidor) | < 10 K | Pode ser vários minutos | N.A. | Zero |

### Grau de simultaneidade em horário de pico (ambiente corporativo)

| Aplicação | Simultaneidade |
| :--- | :--- |
| Correio-eletrônico | 10 a 25% |
| Sistemas de arquivo | 10 a 25% |
| Intranet (Web) | 20 a 40% |
| Aplicações ERP | 10 a 30% |

**Observações do enunciado:**
1. É bom considerar também a simultaneidade de aplicações no mesmo computador.
2. Em ambientes pequenos, com poucos funcionários, é possível às vezes considerar simultaneidade alta, até mesmo de 100%.

---

## 4. Regras

- Podem ser consultados outros grupos, professores e até especialistas do mercado.
- **Não serão aceitos trabalhos parcial ou integralmente iguais a outros.**
- Podem ser usadas tecnologias não tratadas em sala de aula **desde que os alunos consigam explicar seu funcionamento básico**.
- O projeto deve ser apresentado em **Power Point**. Tempo total: **20 min**, sendo que **cada membro da equipe deve estar encarregado de 5 min**.
- **Cada membro do grupo deve estar preparado para responder perguntas de qualquer parte do trabalho.**
- **Entregas finais:**
  - Documentação do Projeto (**arquivo Word**)
  - Apresentação do Projeto (**arquivo Power Point**)

---

## 5. Critérios de avaliação

Aplicados **tanto ao grupo quanto individualmente**:

- Postura
- Qualidade visual da apresentação
- Criatividade e Inovação
- Clareza e Didática da apresentação
- Conteúdo e Completeza do projeto
- Corretude da Solução

---

## 6. Cronograma de entregas (conforme o PDF)

| Data | Entrega |
| :--- | :--- |
| 02/06/2026 | Relação dos membros de cada equipe (máx. 5 alunos/grupo). |
| 09/06/2026 | Definição das pesquisas de cada laboratório; aplicações, serviços e infraestrutura de rede e computacional (física e virtual); requisitos de QoS das aplicações. **Cada aluno responsável por um laboratório.** |
| 16/06/2026 | Especificação de requisitos de QoS das aplicações da EEC. |
| 30/06/2026 | Projeto de Cabeamento Estruturado do Prédio Acadêmico 2 e da rede backbone de interconexão de todos os prédios. |
| **14/07/2026** | **Projeto físico-lógico com especificação das redes locais físicas (LAN) e virtuais (VLANs) e endereçamento lógico** — Topologia das Redes; Seleção de equipamentos de rede, VLANs e **NFVs**. |
| **28/07/2026** | **Projeto físico-lógico da rede MAN/WAN + Solução de Segurança.** |
| **04/08/2026** | **Entrega e Apresentação do Projeto Final** — deve conter todas as entregas anteriores, além do **modus-operandi** do projeto como um todo e a **identificação dos pontos de inovação**. |

> As três últimas linhas em negrito são exatamente **as três etapas que faltam**. Ver `03-estado-das-entregas.md`.
