# 07 — Roteiro da Apresentação Final

> **Fonte primária:** `intrucoes_apresentacao_final.txt` — mensagens da Profa. Tereza Cristina Carvalho em **12/08/2026, 22:34–22:39**.
> **Regras (PDF, slide 22):** 20 minutos totais · **5 minutos por membro** · cada membro deve responder perguntas de **qualquer** parte.

---

## 1. Estrutura de slides determinada pela professora (transcrição literal)

| Slide | Conteúdo |
| :-: | :--- |
| 1 | Capa |
| 2 | Visão geral dos laboratórios de pesquisa |
| 3 | Tabela de QoS dos laboratórios de pesquisa e outras atividades |
| 4 | Cabeamento horizontal |
| 5 | Cabeamento vertical |
| 6 | Cabeamento do Campus |
| 7 | Projeto lógico das redes locais — topologia, VLANs |
| 8 | Projeto lógico da rede MAN/WAN |
| 9 | Solução de segurança |

⚠️ **A transcrição termina no slide 9.** O enunciado, porém, exige também **modus-operandi** e **pontos de inovação** (partes 7 e 8). Assumimos dois slides adicionais — ver **Q-03** em `06-decisoes-e-premissas.md`.

| Slide | Conteúdo (inferido) |
| :-: | :--- |
| 10 | Modus-operandi do projeto |
| 11 | Pontos de inovação |

---

## 2. Conteúdo de cada slide e de onde ele vem

| Slide | O que precisa aparecer | Fonte | Estado |
| :-: | :--- | :--- | :--- |
| **1 — Capa** | Título do projeto, EEC/campus Lapa, PCS3724, 4 membros com NUSP, data. | — | ⚠️ Refazer (o atual diz "apresentação preliminar da atividade 4") |
| **2 — Visão geral dos labs** | Os 4 (ou 5) laboratórios, frente de pesquisa de cada um, localização (2º andar do Acadêmico 2), colaboração internacional dos labs 02 e 03. | `04-labs-e-qos.md` §1–4 | ✅ Conteúdo pronto · ⚠️ consolidar num único slide |
| **3 — Tabela de QoS** | A tabela das **4 Classes de Serviço da EEC** (vazão, atraso, perda) + a origem de cada classe nos labs. | `04-labs-e-qos.md` §5 | ✅ Conteúdo pronto |
| **4 — Cabeamento horizontal** | 468 pontos, 20% de escalabilidade, CAT 6 vs. CAT 6A blindado e por quê, rotas (teto/parede vs. piso elevado), tabela de materiais. | `05-cabeamento-consolidado.md` §1 | ✅ Conteúdo pronto · ❌ falta slide |
| **5 — Cabeamento vertical** | 13 lances intra-prédio, OM4 12F com 2 ativas, shaft junto ao elevador, justificativa de QoS (vazão/BER/latência), materiais. | `05-cabeamento-consolidado.md` §2 | ✅ Conteúdo pronto · ❌ falta slide |
| **6 — Cabeamento do campus** | 4 rotas subterrâneas em estrela, OS2 monomodo, distâncias (30/40/110/160 m), dutos PEAD e 9 caixas de passagem, + os 8 APs dos jardins. | `05-cabeamento-consolidado.md` §3–4 | ✅ Conteúdo pronto · ❌ falta slide |
| **7 — Projeto lógico das LANs** | **O desenho topológico** (R-08: locais, tecnologias, velocidades, nº de portas) + tabela de VLANs com priorização + endereçamento IPv4/IPv6 + integração IPv4/IPv6 + NFVs. | **Etapa 5** | ❌ **Não existe** |
| **8 — Projeto lógico MAN/WAN** | Topologia entre Lapa, Perdizes e Vila Mariana; tecnologia da concessionária; **tabela DiffServ**; endereçamento WAN; conectividade internacional. | **Etapa 6 (Bloco A)** | ❌ **Não existe** |
| **9 — Solução de segurança** | Política, serviços e equipamentos; **e o destaque: como os labs de baixo atraso ficam seguros sem firewall tradicional** (Science DMZ). | **Etapa 6 (Bloco B)** | ❌ **Não existe** |
| **10 — Modus-operandi** | Como a rede opera: NOC, monitoramento por classe de QoS, provisionamento via 802.1X/NAC, incidentes, capacidade. Melhor recurso: o **percurso fim-a-fim de um pacote**. | **Etapa 7 (T7.1)** | ❌ **Não existe** |
| **11 — Inovação** | 5 a 7 pontos, amarrados a "Tecnologias Digitais e Sustentabilidade". | **Etapa 7 (T7.2)** | ❌ **Não existe** |

---

## 3. Proposta de divisão dos 20 minutos

> ⚠️ **Proposta — precisa de validação da equipe (Q-06).**
> Divisão **por parte do projeto**, não por laboratório. Racional: os slides 4–9 são partes do projeto de rede, não recortes por lab; e a regra manda cada membro responder por qualquer parte de qualquer forma.

| Membro | Slides | Tempo | Assunto |
| :--- | :--- | :--- | :--- |
| **Leonardo Dias do Carmo** (Lab 01) | 1, 2, 3 | 5 min | Abertura, visão geral dos laboratórios e a tabela de QoS da EEC |
| **João Pedro Belga** (Lab 02) | 4, 5, 6 | 5 min | Cabeamento estruturado: horizontal, vertical e campus |
| **Leonardo Santos de Camargo** (Lab 03) | 7 | 5 min | Projeto lógico das redes locais: topologia, VLANs, endereçamento, NFVs |
| **Pedro Sarmento Lins** (Lab 04) | 8, 9 | 5 min | MAN/WAN e solução de segurança |
| *A definir* | 10, 11 | dentro dos 20 min | Modus-operandi e inovação — sugestão: fechar com quem abriu, ou 30 s de cada membro |

**Alternativa (divisão por laboratório):** cada membro apresenta o próprio lab no slide 2/3 e depois uma parte do projeto. Fica mais fragmentada e mais difícil de cronometrar — por isso a proposta acima.

---

## 4. Notas de execução

- **Slide 7 é o coração do trabalho.** É onde entram os itens 3a–3e e 4a–4b do enunciado (8 sub-itens). Cinco minutos é pouco: o slide precisa ser um **diagrama grande e legível** com as tabelas em anexo no Word, e não um slide de texto.
- **O enunciado pede UM desenho topológico** (R-08) mostrando de que lugar vem cada grupo de micros, as tecnologias, as velocidades e a **quantidade de portas por equipamento ativo**. Esse desenho é obrigatório e será olhado de perto.
- **Nos slides de cabeamento (4–6), a justificativa tem de ser em termos de QoS** — foi assim que o documento da Etapa 4 foi escrito (vazão, BER, latência) e é o que amarra o trabalho todo.
- **O slide 9 precisa enfrentar a Premissa 2d de frente.** A professora escreveu a restrição de propósito; ignorá-la custa nota em "Corretude da Solução".
- **Qualidade visual é critério de nota.** O deck atual mistura 4 estilos — ver T7.4b.
- **Nenhum slide deve ser só texto.** É um projeto de rede: diagrama, tabela ou esquema em todos.
