# 00 — Índice do Projeto

**PCS3724 — Redes II · Projeto de Rede do Campus da Lapa (Escola de Engenharia de Computação)**
Escola Politécnica da USP · Versão 2026

---

## Equipe

| Membro | NUSP | Laboratório de pesquisa |
| :--- | :--- | :--- |
| Leonardo Dias do Carmo | 14588256 | Lab 01 — Redes Quânticas |
| **João Pedro Londe Franco Belga** | 14747260 | Lab 02 — Modelagem Climática |
| Leonardo Santos de Camargo | 14615266 | Lab 03 — Telemedicina e Cirurgia Robótica |
| Pedro Sarmento Lins | 14603627 | Lab 04 — IoT e Cidades Inteligentes |

---

## Estado: 4 de 7 etapas concluídas · faltam as **3 últimas**

| Etapa | Entrega | Estado |
| :-: | :--- | :--- |
| 1–4 | Equipe, laboratórios, QoS da EEC, cabeamento estruturado | ✅ Concluídas |
| **5** | **LAN, VLANs, endereçamento IPv4/IPv6, NFVs** | ✅ `05-projeto-lan-vlan.md` |
| **6** | **MAN/WAN + Solução de Segurança** | ✅ `06a-…md` e `06b-…md` |
| **7** | **Entrega final** | ⚠️ Conteúdo pronto (`07-…md`); PPT e Word em montagem |

Detalhamento em [`03-estado-das-entregas.md`](03-estado-das-entregas.md).

### Documentos técnicos produzidos (raiz do projeto)

| Arquivo | Cobre | Slide |
| :--- | :--- | :-: |
| `05-projeto-lan-vlan.md` | Partes 3a–3e, 4a–4b, NFVs, Science DMZ | 7 |
| `06a-projeto-man-wan.md` | Partes 5a–5f | 8 |
| `06b-solucao-seguranca.md` | Partes 6a–6c | 9 |
| `07-modus-operandi-e-inovacao.md` | Partes 7 e 8 | 10, 11 |
| `diagramas/*.svg` + `.png` | Os três diagramas, com geradores em `diagramas/geradores/` | 7, 8, 9 |

---

## Arquivos de contexto (leia nesta ordem)

| Arquivo | Para que serve |
| :--- | :--- |
| [`08-parametros-congelados.md`](08-parametros-congelados.md) | ⛔ **CONTRATO ÚNICO.** VLANs, sub-redes IPv4/IPv6, inventário de equipamentos, DiffServ e as decisões de arquitetura. **Nenhum documento pode divergir daqui.** Leia antes de tocar em qualquer número. |
| [`01-enunciado-oficial.md`](01-enunciado-oficial.md) | **Fonte da verdade.** Transcrição do PDF: premissas, as 8 partes exigidas, tabelas ITU e de vazão, regras, critérios de avaliação, cronograma. |
| [`02-dados-do-campus.md`](02-dados-do-campus.md) | **Base numérica única.** Prédios, andares, contagem de micros e usuários, distâncias, locais técnicos. Tudo que dimensiona VLANs, sub-redes e portas. |
| [`03-estado-das-entregas.md`](03-estado-das-entregas.md) | **Painel de controle.** O que está pronto, o que falta, cobertura parte a parte do enunciado, diagnóstico do PPTX atual. |
| [`04-labs-e-qos.md`](04-labs-e-qos.md) | Os 4 laboratórios (pesquisa, aplicações, infraestrutura, QoS) + **as 4 Classes de Serviço da EEC**. Insumo direto de VLANs e DiffServ. |
| [`05-cabeamento-consolidado.md`](05-cabeamento-consolidado.md) | Cabeamento horizontal, vertical, campus e wireless + **as restrições físicas que a Etapa 5 herda**. |
| [`06-decisoes-e-premissas.md`](06-decisoes-e-premissas.md) | **Livro-razão.** Restrições invioláveis (R-nn), decisões tomadas (D-nn) e questões em aberto (Q-nn). |
| [`07-roteiro-apresentacao-final.md`](07-roteiro-apresentacao-final.md) | Estrutura de slides definida pela professora, conteúdo de cada slide, divisão dos 20 min. |

## Tarefas das etapas pendentes

| Arquivo | Etapa |
| :--- | :--- |
| [`tarefas/ETAPA-05-lan-vlan-enderecamento.md`](tarefas/ETAPA-05-lan-vlan-enderecamento.md) | 11 tarefas (T5.1–T5.11) + checklist de aceitação |
| [`tarefas/ETAPA-06-man-wan-e-seguranca.md`](tarefas/ETAPA-06-man-wan-e-seguranca.md) | 9 tarefas (T6.1–T6.9) em 2 blocos + checklist |
| [`tarefas/ETAPA-07-entrega-final.md`](tarefas/ETAPA-07-entrega-final.md) | 6 tarefas (T7.1–T7.6) + checklist |

---

## Arquivos-fonte originais (não editar — são o material recebido)

| Arquivo | O que é |
| :--- | :--- |
| `PCS3724-+Redes+II+2026+ProjetoRede (1).pdf` | **Enunciado oficial**, 27 slides. Premissas, partes exigidas, plantas dos prédios, tabelas de dimensionamento, regras, critérios, cronograma. → transcrito em `01` e `02`. |
| `Atividade 4 - Redes de Computadores.md` | **Entregas de 09/06 e 16/06.** Parte 1: os 4 laboratórios. Parte 2: as 4 Classes de Serviço da EEC. → consolidado em `04`. |
| `Projeto de Cabeamento Estruturado.md` | **Entrega de 30/06.** Cabeamento horizontal, vertical, campus e wireless dos jardins. → consolidado em `05`. |
| `Redes.pptx` | Apresentação **preliminar** da Atividade 4. 15 slides, só os labs. Identidade visual inconsistente. → diagnóstico em `03`. |
| `intrucoes_apresentacao_final.txt` | **Orientações da Profa. Tereza (12/08/2026)** com a estrutura de slides da apresentação final. → transcrito em `07`. |

### Planilhas externas (Google Sheets)

- [Cabeamento Estruturado (horizontal)](https://docs.google.com/spreadsheets/d/1_G-08RiVxRjrPAncnTYQ7kSfTgp8ONaFMwmzCcCFg1k/edit?usp=sharing)
- [Premissas do Cabeamento Vertical (Backbone)](https://docs.google.com/spreadsheets/d/1MB8Qf6R7PUv9lWQZrxqka808vfULqOJutrOdVJXMrFU/edit?usp=sharing)

---

## Os números que não podem mudar

| Parâmetro | Valor | Origem |
| :--- | :--- | :--- |
| Faixa IPv4 | `142.107.0.0/16` | Enunciado |
| Faixa IPv6 | `20a1:db8::/32` | Enunciado |
| Portas de switch permitidas | **16, 24 ou 48** | Enunciado |
| Total de usuários do campus | **1.579** | Enunciado |
| Pontos de rede projetados | **468** (base + 20%) | Etapa 4 |
| Locais técnicos | **18** | Derivado |
| Lances de backbone vertical | **13** | Etapa 4 |
| Rotas de campus | **4** (30, 40, 110, 160 m) | Etapa 4 |
| Classes de serviço da EEC | **4** | Etapa 3 |
| Prédio com IPv6 nativo | **Acadêmico 2** (Pesquisa e Extensão) | Enunciado |
| Tempo de apresentação | **20 min · 5 min por membro** | Enunciado |

---

## ⏰ Modo corrida

Apresentação **nos próximos dias** (confirmado em 13/08/2026). Prioridade: Etapas 5 e 6 no mínimo
viável **defensável** → PowerPoint → documento Word. Ver [`03-estado-das-entregas.md`](03-estado-das-entregas.md).

## ⚠️ Questões que precisam de resposta humana

Todas em [`06-decisoes-e-premissas.md`](06-decisoes-e-premissas.md):

- ~~**Q-01** — Data real da apresentação~~ → ✅ nos próximos dias, modo corrida
- ~~**Q-02** — Destino da 5ª sala de laboratório~~ → ✅ não existe: são **4 labs** (grupo de 4, enunciado dimensionado para 5)
- **Q-03** — A lista de slides da professora termina mesmo no slide 9?
- **Q-04** — Há fabricante/orçamento de referência para a seleção de equipamentos?
- **Q-05** — As planilhas do cabeamento entram como anexo do Word?
- **Q-06** — A divisão dos 5 min por membro é por parte do projeto ou por laboratório?
