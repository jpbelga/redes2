# PCS3724 — Redes II · Projeto de Rede do Campus da Lapa

Trabalho final da disciplina PCS3724 (Redes de Computadores II), Escola Politécnica da USP.
Projeto de rede completo para o novo campus da **Escola de Engenharia de Computação (EEC)** na Lapa,
e sua interconexão com os campi de Perdizes e Vila Mariana.

**Não é um repositório de código.** Os entregáveis são documentos técnicos, diagramas de rede,
um documento **Word** e uma apresentação **PowerPoint**.

---

## Comece por aqui

Leia [`contexto/00-INDICE.md`](contexto/00-INDICE.md) antes de qualquer coisa. Ele indexa todo o
material, o estado das entregas e os arquivos de contexto.

Ordem recomendada de leitura para entrar no projeto:

1. `contexto/00-INDICE.md` — mapa geral
2. `contexto/03-estado-das-entregas.md` — o que falta
3. `contexto/01-enunciado-oficial.md` — a fonte da verdade
4. `contexto/06-decisoes-e-premissas.md` — restrições, decisões e questões em aberto

Antes de trabalhar numa etapa pendente, leia o arquivo de tarefas correspondente em
`contexto/tarefas/`.

---

## Estado

Faltam as **3 últimas etapas** do projeto:

| Etapa | Entrega | Arquivo de tarefas |
| :-: | :--- | :--- |
| **5** | Projeto físico-lógico da LAN, VLANs, endereçamento IPv4/IPv6, NFVs | `contexto/tarefas/ETAPA-05-lan-vlan-enderecamento.md` |
| **6** | Projeto físico-lógico da MAN/WAN + Solução de Segurança | `contexto/tarefas/ETAPA-06-man-wan-e-seguranca.md` |
| **7** | Entrega final: Word + PPT + modus-operandi + pontos de inovação | `contexto/tarefas/ETAPA-07-entrega-final.md` |

---

## Regras de trabalho neste projeto

1. **O enunciado manda.** Em conflito entre qualquer documento e
   `contexto/01-enunciado-oficial.md`, o enunciado vence.

2. **Nunca viole as restrições R-01 a R-10** de `contexto/06-decisoes-e-premissas.md`.
   As mais fáceis de esquecer: switches só de **16/24/48 portas**; endereços só dentro de
   `142.107.0.0/16` e `20a1:db8::/32`; e os **labs de baixo atraso não podem passar por
   firewall tradicional**.

3. **Toda decisão nova vira `D-nn`** em `contexto/06-decisoes-e-premissas.md`, com justificativa.
   O padrão do projeto é justificar **em termos de QoS ou de norma** (vazão, atraso, jitter, perda,
   BER, distância) — não em preferência. É assim que o cabeamento foi escrito e é o que o critério
   "Corretude da Solução" cobra.

4. **Consistência numérica é nota.** Os 468 pontos, os 1.579 usuários, as 4 classes de serviço e as
   distâncias de campus precisam ser os mesmos em todos os documentos. `contexto/02-dados-do-campus.md`
   é a base numérica única.

5. **Não invente número que o enunciado já dá.** Contagens de usuários, distâncias e dimensões estão
   em `contexto/02-dados-do-campus.md`, extraídas do PDF. O que for inferido é marcado com ⚠️.

6. **Ao terminar uma etapa**, atualize `contexto/03-estado-das-entregas.md` e marque o checklist de
   aceitação no arquivo de tarefas.

7. **Idioma dos documentos: português brasileiro.** É um trabalho acadêmico entregue em português.
   Termos técnicos de rede permanecem na forma original (VLAN, backbone, jitter, Science DMZ).

8. **Não edite os arquivos-fonte originais** (`*.pdf`, `Atividade 4 - …md`,
   `Projeto de Cabeamento Estruturado.md`, `Redes.pptx`, `intrucoes_apresentacao_final.txt`).
   São o material recebido. Produza artefatos novos.

---

## Contexto de avaliação

Nota de **grupo e individual**, nos mesmos critérios: postura · qualidade visual da apresentação ·
criatividade e inovação · clareza e didática · **conteúdo e completeza** · **corretude da solução**.

Apresentação de **20 minutos**, **5 minutos por membro**, e **cada membro deve estar preparado para
responder perguntas de qualquer parte do trabalho** — o que significa que a documentação precisa ser
defensável, não só completa.
