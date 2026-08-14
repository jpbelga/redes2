# ETAPA 7 — Entrega e Apresentação do Projeto Final

> **Prazo original:** 04/08/2026 · **Apresentação real: ⚠️ confirmar (Q-01)** — as orientações da professora chegaram em 12/08/2026.
> **Cobre as partes 7 e 8 do enunciado** + a consolidação de tudo.
> **Entregáveis obrigatórios:** documento **Word** + apresentação **PowerPoint**.
>
> **Contexto obrigatório:** `intrucoes_apresentacao_final.txt`, `01-enunciado-oficial.md` §4–5, `03-estado-das-entregas.md`, `07-roteiro-apresentacao-final.md`.

---

## T7.1 — ⭐ Modus-operandi do projeto como um todo (parte 7)

Item cobrado nominalmente e frequentemente esquecido. **Não é "como fizemos o trabalho" — é como a rede projetada opera.**

- [ ] **Operação diária:** NOC, quem opera, horários, escalonamento.
- [ ] **Monitoramento:** ferramentas (a stack Grafana/Prometheus do Lab 01 já existe — reaproveitar como monitoramento institucional), métricas por classe de serviço, verificação dos SLAs de QoS.
- [ ] **Provisionamento:** como um novo usuário/dispositivo entra na rede (802.1X → NAC → VLAN dinâmica → DHCP/SLAAC).
- [ ] **Gestão de mudanças** e janelas de manutenção.
- [ ] **Gestão de incidentes:** detecção → triagem → resposta → post-mortem.
- [ ] **Gestão de capacidade:** quando acionar a reserva de 20% e as fibras escuras.
- [ ] **Ciclo de vida:** garantia, atualização de firmware, refresh de hardware.
- [ ] **Fluxo fim-a-fim ilustrativo:** seguir um pacote do Lab 02 (estação IPv6 no Acadêmico 2 → NAT64 → core → cluster HPC) e um do Lab 03 (vídeo cirúrgico → borda → Science DMZ → RNP/ANSP → Internet2 → EUA), mostrando VLAN, marcação DSCP, fila e caminho em cada salto. **Este é o melhor material de slide da apresentação inteira.**

## T7.2 — ⭐ Pontos de inovação (parte 8)

Critério de avaliação explícito ("Criatividade e Inovação"). Candidatos já presentes no projeto — selecionar de 5 a 7 e desenvolver:

- [ ] **QKD como serviço de segurança do campus** — o KMS do Lab 01 alimenta chaves para MACsec/IPsec dos enlaces. A pesquisa vira infraestrutura.
- [ ] **Network slicing SDN sobre WDM** — tráfego clássico e quântico coexistindo na mesma fibra (Lab 01).
- [ ] **Science DMZ** — resolver a tensão segurança × desempenho (R-04) sem abrir mão de controle.
- [ ] **NFV e Data Center virtualizado** — consolidação de funções de rede, alinhada ao foco de **Sustentabilidade** da EEC.
- [ ] **Fog computing nos gateways IoT** (Lab 04) — filtrar e comprimir na borda antes do backbone.
- [ ] **NTN / satélites LEO** (Lab 04) — cobertura fora da infraestrutura terrestre.
- [ ] **Gêmeo digital cirúrgico** (Lab 03) — compensação preditiva de latência.
- [ ] **Fibras escuras como redundância manobrável no DIO** (D-06) — disponibilidade a custo zero de lançamento.
- [ ] **IPv6 nativo no prédio de pesquisa com NAT64/DNS64** — piloto de migração controlada para toda a universidade.
- [ ] **SD-WAN multi-homed com cabos submarinos distintos** (Lab 03) — failover de sessão de missão crítica.
- [ ] Amarrar cada ponto ao **foco declarado da EEC: Tecnologias Digitais e Sustentabilidade**.

## T7.3 — Documento Word consolidado

- [ ] Estrutura sugerida: Capa → Sumário → 1. Introdução e visão geral do campus → 2. Aplicações de pesquisa → 3. Requisitos de QoS → 4. Cabeamento estruturado → 5. Projeto físico-lógico da LAN, VLANs e endereçamento → 6. Rede MAN/WAN → 7. Solução de segurança → 8. Modus-operandi → 9. Pontos de inovação → 10. Conclusão → Anexos (planilhas, tabelas completas de VLANs e endereçamento, BOM).
- [ ] Importar todo o conteúdo dos `.md` existentes + o produzido nas Etapas 5 e 6.
- [ ] Incluir **todos os diagramas** em resolução adequada.
- [ ] Padronizar numeração de figuras e tabelas, e referências cruzadas.
- [ ] Revisar unidades, casas decimais e coerência numérica entre capítulos (**os 468 pontos precisam ser os mesmos em todos os lugares**).
- [ ] Incluir a lista de membros com NUSP.

## T7.4 — Apresentação PowerPoint

Estrutura definida pela Profa. Tereza em `intrucoes_apresentacao_final.txt` — detalhada em `07-roteiro-apresentacao-final.md`.

- [ ] Slide 1 — Capa
- [ ] Slide 2 — Visão geral dos laboratórios de pesquisa
- [ ] Slide 3 — Tabela de QoS dos laboratórios e outras atividades
- [ ] Slide 4 — Cabeamento horizontal
- [ ] Slide 5 — Cabeamento vertical
- [ ] Slide 6 — Cabeamento do Campus
- [ ] Slide 7 — Projeto lógico das redes locais (topologia, VLANs)
- [ ] Slide 8 — Projeto lógico da rede MAN/WAN
- [ ] Slide 9 — Solução de segurança
- [ ] Slide 10 — Modus-operandi *(inferido — exigido pelo enunciado; confirmar Q-03)*
- [ ] Slide 11 — Pontos de inovação *(inferido — exigido pelo enunciado; confirmar Q-03)*

### ⚠️ T7.4b — Unificar a identidade visual

O `Redes.pptx` atual tem **4 estilos diferentes** (slides 2–4 do Lab 01 são **imagens rasterizadas** de outra ferramenta; Labs 02, 03 e 04 usam templates distintos). **"Qualidade visual da apresentação" é critério de avaliação.**

- [ ] Escolher uma paleta e um template únicos e reconstruir todos os slides nele.
- [ ] Converter o conteúdo rasterizado dos slides 2–4 em texto nativo.
- [ ] Padronizar tipografia, títulos e espaçamento.
- [ ] Garantir que **todo slide tenha um elemento visual** (diagrama, tabela, ícone) — o enunciado é um projeto de rede, diagrama é o produto.
- [ ] Verificar contraste e legibilidade à distância (é uma apresentação em sala).

## T7.5 — Preparação da apresentação oral

- [ ] **20 minutos totais, 5 min por membro** (R-10) — divisão em `07-roteiro-apresentacao-final.md`, resolver **Q-06**.
- [ ] Cronometrar um ensaio completo.
- [ ] ⚠️ **Cada membro deve responder perguntas de QUALQUER parte** — não só do próprio laboratório. Fazer uma rodada de perguntas cruzadas entre os 4.
- [ ] Preparar respostas para as perguntas mais prováveis:
  - *"Por que fibra e não par trançado no backbone?"* → distância > 100 m, EMI, BER 10⁻¹².
  - *"Por que 20% de escalabilidade?"* → norma admite 10–30%.
  - *"Como vocês garantem o < 1 ms do Lab 02?"* → CAT 6A 10 GbE + caminho curto + LLQ + sem firewall stateful.
  - *"Como fica a segurança se o lab não passa por firewall?"* → Science DMZ + ACL em hardware + IDS out-of-band + host security.
  - *"Como IPv6 e IPv4 conversam?"* → dual-stack + NAT64/DNS64.
  - *"Por que essa topologia WAN?"* → 3 sites, malha custa 3 enlaces e elimina SPOF; failover exigido pelo Lab 03.
  - *"Quantas portas em cada equipamento?"* → tabela da Etapa 5 (R-08 cobra isso explicitamente).
- [ ] Revisar **postura, clareza e didática** — são critérios de nota individuais.

## T7.6 — Revisão final de completeza

- [ ] Conferir as **8 partes do enunciado** uma a uma contra o documento final (`03-estado-das-entregas.md` tem a matriz).
- [ ] Conferir as **restrições R-01 a R-10** de `06-decisoes-e-premissas.md`.
- [ ] Conferir que os dois arquivos exigidos existem: **.docx e .pptx**.
- [ ] Verificar originalidade (regra explícita: trabalhos iguais a outros não são aceitos).

---

## Checklist de aceitação da Etapa 7

- [ ] Modus-operandi escrito e presente no Word **e** no PPT.
- [ ] Pontos de inovação identificados e presentes no Word **e** no PPT.
- [ ] O Word contém **todas as entregas anteriores** consolidadas.
- [ ] O PPT segue a estrutura de slides da professora.
- [ ] Identidade visual unificada.
- [ ] Ensaio cronometrado dentro de 20 min, 5 min por membro.
- [ ] Os 4 membros conseguem responder por qualquer parte do projeto.
