# 03 — Estado das Entregas

> Painel de controle do projeto. **Atualize este arquivo sempre que uma etapa mudar de estado.**
> Data de referência desta análise: **13/08/2026**.

---

## Painel

| # | Data | Entrega | Estado | Artefato |
| :-: | :--- | :--- | :--- | :--- |
| 1 | 02/06/2026 | Relação dos membros da equipe | ✅ **Concluída** | 4 membros — ver `04-labs-e-qos.md` §0 |
| 2 | 09/06/2026 | Pesquisas dos laboratórios, aplicações, serviços, infraestrutura e QoS por lab | ✅ **Concluída** | `Atividade 4 - Redes de Computadores.md` (Parte 1) + `Redes.pptx` |
| 3 | 16/06/2026 | Requisitos de QoS das aplicações da EEC (classes de serviço) | ✅ **Concluída** | `Atividade 4 - Redes de Computadores.md` (Parte 2) |
| 4 | 30/06/2026 | Cabeamento Estruturado do Acadêmico 2 + backbone de todos os prédios | ✅ **Concluída** | `Projeto de Cabeamento Estruturado.md` + 2 planilhas |
| **5** | **14/07/2026** | **Projeto físico-lógico LAN + VLANs + endereçamento IPv4/IPv6 + NFVs** | ✅ **Concluída** | `05-projeto-lan-vlan.md` + `diagramas/topologia-campus-lapa.svg` |
| **6** | **28/07/2026** | **Projeto físico-lógico MAN/WAN + Solução de Segurança** | ✅ **Concluída** | `06a-projeto-man-wan.md`, `06b-solucao-seguranca.md` + 2 diagramas |
| **7** | **04/08/2026** | **Entrega e Apresentação Final** | ✅ **Concluída** | `Apresentacao-Final-PCS3724.pptx` (11 slides) + `Documentacao-Projeto-PCS3724.docx` (111 págs.) |

**Progresso: 7 de 7 etapas concluídas.** Os dois entregáveis exigidos pelo enunciado — arquivo Word e
arquivo PowerPoint — existem, abrem e foram verificados página a página.

### O que resta, e é trabalho da equipe

1. **Ensaio cronometrado**: 20 min no total, 5 min por membro. A divisão proposta está em
   `07-roteiro-apresentacao-final.md` e nas notas do apresentador de cada slide do `.pptx`.
2. **Rodada de perguntas cruzadas.** O critério de avaliação é individual e exige que **cada membro
   responda por qualquer parte do projeto**. Hoje cada um conhece a fundo só o próprio laboratório, e a
   divisão de slides dá a cada um uma parte que ele não escreveu.
3. **Atualizar o sumário do Word**: abrir o `.docx` e teclar `F9` sobre o sumário para preencher os
   números de página (o campo TOC é gerado, mas o Word só o popula na primeira abertura).
4. Conferir se as planilhas do Google Sheets do cabeamento devem ir anexas (questão **Q-05**).

---

## Cobertura das 8 partes do enunciado

| Parte do enunciado | Estado | Onde está / vai estar |
| :--- | :--- | :--- |
| 1. Detalhamento das Aplicações de Pesquisa | ✅ | `04-labs-e-qos.md` §1–4 |
| 2. Requisitos de QoS de todas as aplicações | ✅ | `04-labs-e-qos.md` §1–5 |
| 3a. Topologia física das redes | ⚠️ **Parcial** | Cabeamento define o meio físico (`05-…`); falta o desenho topológico com equipamentos → **Etapa 5** |
| 3b. Definição das tecnologias de rede | ❌ | **Etapa 5** |
| 3c. Definição das VLANs (integrantes + priorização) | ❌ | **Etapa 5** |
| 3d. Topologia lógica da rede | ❌ | **Etapa 5** |
| 3e. Seleção de equipamentos | ❌ | **Etapa 5** |
| 4a. Endereçamento IPv4 (`142.107.0.0/16`) e IPv6 (`20a1:db8::/32`) | ❌ | **Etapa 5** |
| 4b. Solução de integração IPv4/IPv6 | ⚠️ **Embrião** | NAT64/DNS64 citado no Lab 01; falta projetar → **Etapa 5** |
| 5a. Topologia WAN/MAN conectando os 3 campi | ❌ | **Etapa 6** |
| 5b. Tecnologia de rede WAN/MAN | ❌ | **Etapa 6** |
| 5c. Parametrização DiffServ | ⚠️ **Embrião** | Lab 01 usa EF/AF41/DF; falta consolidar as 4 classes → **Etapa 6** |
| 5d. Endereçamento IPv4 da WAN | ❌ | **Etapa 6** |
| 5e. Endereçamento do acesso à WAN/MAN | ❌ | **Etapa 6** |
| 5f. Especificação dos equipamentos WAN | ❌ | **Etapa 6** |
| 6a. Política de Segurança da universidade | ❌ | **Etapa 6** |
| 6b. Serviços de Segurança | ❌ | **Etapa 6** |
| 6c. Equipamentos de Segurança | ❌ | **Etapa 6** |
| 7. Modus-operandi do projeto | ❌ | **Etapa 7** |
| 8. Pontos de inovação | ❌ | **Etapa 7** |

---

## Estado dos artefatos de entrega final

| Artefato exigido | Estado |
| :--- | :--- |
| **Documento Word** com toda a documentação do projeto | ❌ **Não existe.** Hoje há 2 arquivos `.md` soltos (Atividade 4, Cabeamento). Precisa consolidar tudo. |
| **Apresentação PowerPoint** | ⚠️ **Parcial.** `Redes.pptx` tem **15 slides** cobrindo só os Labs 01–04 (Atividade 4). Falta cabeamento, LAN/VLAN, MAN/WAN, segurança, modus-operandi e inovação. |
| Desenho topológico da rede | ❌ Não existe. |
| Tabela de VLANs | ❌ Não existe. |
| Plano de endereçamento | ❌ Não existe. |

### Diagnóstico do `Redes.pptx` atual

- 15 slides, título "Apresentação preliminar da atividade 4".
- **Slides 2–4 (Lab 01) são imagens rasterizadas** — tema escuro com acento verde-água, feito em outra ferramenta. Texto não é editável nem pesquisável.
- **Slides 5–8 (Lab 02)** usam um template diferente, com texto nativo.
- **Slides 9–11 (Lab 04)** e **12–14 (Lab 03)** usam ainda outros estilos.
- Slide 15 ("Separação de Classes de Dados") está incompleto — só título e imagens.
- ⚠️ **Identidade visual inconsistente entre as 4 seções.** Como "Qualidade visual da apresentação" é critério de avaliação explícito, o deck final precisa ser **unificado**. Ver `tarefas/ETAPA-07-entrega-final.md`.

---

## ⏰ MODO CORRIDA — a apresentação é nos próximos dias

Confirmado com a equipe em **13/08/2026**: a apresentação final acontece **nos próximos dias**
(as orientações da Profa. Tereza chegaram em 12/08/2026 22:34).

**Ordem de prioridade adotada:**

1. **Etapas 5 e 6 no mínimo viável DEFENSÁVEL** — tabelas e diagramas prontos para virar slide,
   com justificativa em termos de QoS/norma. Sem prosa longa.
2. **PowerPoint** — slides 4 a 11, que hoje não existem, + unificação visual.
3. **Documento Word** consolidado — por último.

O que **não** pode ser cortado nem no modo corrida (é onde a nota está):
o **desenho topológico com tecnologias, velocidades e nº de portas** (R-08), a **tabela de VLANs
com priorização** (item 3c-II), o **plano de endereçamento** nas duas faixas dadas (R-02),
a **tabela DiffServ** (item 5c) e a resposta explícita à **restrição de firewall** (R-04).
