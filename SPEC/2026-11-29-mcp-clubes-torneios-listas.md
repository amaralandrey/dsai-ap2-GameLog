# Ferramentas MCP de clubes, torneios e listas inteligentes (2026-11-29)

## O quê e por quê
O servidor MCP (MCP) deixa um agente consultar o catálogo, o diário e as recomendações, mas não alcança a parte social. Quem joga num clube ou num torneio ainda precisa abrir o navegador para perguntas simples: "quanto falta para a meta do clube?", "contra quem eu jogo agora?", "registra que eu ganhei de 2 a 1". O mesmo vale para as listas inteligentes ("o que eu larguei?"). Esta spec cumpre o item do "Fora do escopo" de `SPEC/2026-11-15-servidor-mcp.md`: ferramentas de clubes, torneios e listas inteligentes entram quando essas specs existirem.

A API v2 não tem endpoint de clube, torneio nem lista inteligente (a leitura de clubes e torneios entra pela spec APX). As ferramentas novas seguem as atuais (`minhas_listas`, `marcar_status`): chamam direto as funções de serviço e de cálculo que as páginas HTML já usam (GLOBAL-14), com o dono do token no lugar de `current_user()`. A escrita fica restrita a se inscrever num torneio e informar o resultado de uma partida. Criar clube ou torneio, moderar e arbitrar continuam só na interface.

Depende de: MCP (`ferramenta`, `esquema`, `resultado`, `falha`, `chamar`, `_executar`), AP2-04/05/06 (`tem_escopo`, `consumir`, `auditar`), CLB (`membro`, `ativo`, `jogo_do_mes`, `progresso`, `TIPOS_META`), TRN (`torneios_servico.inscrever`, `informar`, `estado`, `ErroTorneio`, `nomes_de`, `gamificacao.despachar_adiados`), LSA (`jogos_da_regra`, `descricao`, `progresso_inteligente`, `dados_da_lista`), DIA-12/13 (`pode_ver_perfil`, `ocultos_para`). Altera: MCP-05 (a lista de ferramentas cresce) e MCP-11 (skill nova). Respeita: MAP (sem coluna nova) e PMN (a inscrição passa por `pode(user, "torneio_inscrever", torneio)` dentro de `inscrever`, e os nomes seguem `ocultos_para`).

## Critérios de aceitação
- MCX-01: `tools/list` passa a trazer mais 8 ferramentas, com `description` em português e `inputSchema` com `required` e `additionalProperties: false` (MCP-05):
  - leitura (escopo `ler`): `meus_clubes`, `detalhes_clube`, `torneios`, `detalhes_torneio`, `minhas_listas_inteligentes`, `lista_inteligente`;
  - escrita (escopo `escrever`): `inscrever_torneio`, `informar_resultado`.

  As regras de MCP-05, MCP-06 e MCP-10 valem sem mudança: o token só `ler` não vê as de escrita, argumento inválido volta `isError: true` sem chamar o serviço, e toda chamada conta no limite de 60 por minuto.
- MCX-02: a regra de acesso das páginas sai de `clube_ou_404`, `torneio_ou_404` e `inteligente_ou_404` para funções que recebem o usuário e devolvem `None` em vez de abortar: `clube_visivel(slug, user)`, `torneio_visivel(slug, user)` e `inteligente_visivel(lid, user)`. Essas funções são as mesmas da spec APX; a que for implementada primeiro as cria. As rotas HTML passam a chamá-las e mantêm o comportamento atual (404 para clube removido, clube privado de quem não é membro ativo, torneio de clube privado e lista inteligente privada ou de perfil que o visitante não vê; GLOBAL-18). Nas ferramentas, o mesmo `None` vira `isError: true` com "clube não encontrado", "torneio não encontrado" ou "lista não encontrada", sem revelar se o recurso existe. Não há rota HTML nem formulário novo; os POST existentes seguem com CSRF.
- MCX-03: `meus_clubes()` lista os clubes não removidos em que o dono do token é `MembroClube` ativo, por nome: `slug`, `nome`, `papel`, `publico`, URL absoluta (`serializadores.absoluta`) e o jogo do mês atual (`slug` e título, ou `null`). Pedido pendente não aparece. Sem clube, o texto é "Você não participa de nenhum clube."
- MCX-04: `detalhes_clube(slug)` devolve nome, descrição, gênero-tema, número de membros ativos, o jogo do mês com as horas dos membros no mês (`jogo_do_mes`, CLB-05) e as metas (`MetaClube`) com tipo, alvo, período, jogo, `atingida_em` e o progresso "N de ALVO" de `progresso(meta)` (CLB-07). Os 5 que mais contribuíram aparecem pelo `display_name`, e quem está em `ocultos_para(user)` aparece como "membro do clube" (GLOBAL-13). O mural não entra.
- MCX-05: `torneios(situacao?, jogo?, meus?, limite≤20)` aplica o mesmo filtro de `/torneios`, pela função `torneios_visiveis(user)` que a rota `torneios.lista` passa a chamar (a mesma da spec APX) (sem cancelados, sem torneio de clube removido ou de clube privado de que o token não é membro ativo), na mesma ordem: situação (`aberto`, `andamento`, `encerrado`) e depois do mais novo. `situacao` é enum desses três, `jogo` é o slug e `meus: true` restringe aos torneios em que o dono do token tem inscrição `inscrito` ou `pendente_responsavel`. Cada item traz `slug`, `nome`, jogo, formato, situação, vagas ocupadas (`vagas_ocupadas`), limite e prazo de inscrição em ISO-8601.
- MCX-06: `detalhes_torneio(slug)` devolve regras, formato, situação, prazos, inscritos, as partidas gravadas (`id`, `codigo`, `rodada`, os dois lados, `situacao`, vencedor, placar, `wo`, `prazo`) e a classificação de `estado()` (posição, pontos, vitórias, empates, derrotas). Nomes saem de `nomes_de(ids, user)`, com "perfil privado" para quem o token não pode ver. Os lados da própria partida do dono do token são revelados, como na página da partida. O bloco `minha` traz a situação da inscrição e as partidas `aguardando` do dono do token, indicando se ele já informou o resultado. A ferramenta faz no máximo 8 consultas, sem crescer com o número de partidas (como TRN-13).
- MCX-07: `inscrever_torneio(slug)` chama `torneios_servico.inscrever(t, user, ativo(m))`, faz o commit e depois `gamificacao.despachar_adiados()`, como `executar` das rotas. Ela segue as mesmas regras de prazo, vagas, clube e menores (TRN-04, PMN). O texto diz "Inscrição feita." ou "Inscrição aguardando a autorização do responsável.". Um `ErroTorneio` volta como `isError: true` com a mensagem do serviço, com rollback e nada gravado. Inscrever de novo não duplica.
- MCX-08: `informar_resultado(slug, partida_id, vencedor, placar_a?, placar_b?)` usa `vencedor` como enum `a`, `b` ou `empate`, e placares inteiros de 0 a 999. Ela traduz `a`/`b` para `a_id`/`b_id` da partida e chama `torneios_servico.informar`, com commit e `despachar_adiados()` como em MCX-07. As regras ficam todas com o serviço: empate só em suíço e pontos corridos, placar coerente, consenso confirma e avança a chave, divergência contesta e avisa a organização (TRN-06, TRN-07, TRN-10). O texto devolve a situação final (`aguardando`, `confirmada` ou `contestada`). Partida de outro torneio, ou inexistente, devolve "partida não encontrada". Se o dono do token não é um dos lados, devolve "você não joga esta partida".
- MCX-09: a auditoria das duas ferramentas de escrita segue MCP-10 (método `MCP`, rota `mcp:<ferramenta>`), com o código que a rota HTML daria:
  - 200 no sucesso;
  - 403 sem escopo e em "você não joga esta partida";
  - 404 para torneio ou partida não encontrados;
  - 422 para `ErroTorneio` ou argumento inválido;
  - 429 no limite.

  `_executar` passa a mapear essas mensagens além de "jogo não encontrado". Ferramenta de leitura não grava auditoria.
- MCX-10: `minhas_listas_inteligentes()` lista as `ListaInteligente` do dono do token, da mais nova para a mais antiga: `id`, `nome`, `publica`, a regra gravada, `descricao(regra)` e o total de `progresso_inteligente`. `lista_inteligente(id, pagina?)` aceita lista do próprio token ou lista pública visível (`inteligente_visivel`, LSA-05). Ela devolve os jogos da regra 20 por página, na ordem de LSA-04, no formato de `dados_da_lista` (`serializadores.lista` com `automatica: true` e `regra`), junto com o progresso de LSA-08 e o número da próxima página, ou `null`. Status e horas são sempre os do dono da lista, como na exportação (LSA-09).
- MCX-11: MAP e PMN. Nenhuma coluna ou tabela nova, então `privacidade/mapa.py` não muda e o teste do MAP continua verde. As ferramentas devolvem o mesmo que a página devolveria ao dono do token:
  - um menor barrado por `pode(user, "torneio_inscrever", torneio)` recebe "Este torneio não está disponível para a sua conta" e não ganha inscrição;
  - um adolescente vinculado fica `pendente_responsavel`;
  - membros e participantes com perfil oculto nunca aparecem pelo nome;
  - nenhum campo de conta (e-mail, data de nascimento, vínculo de responsável) entra em `structuredContent`.
- MCX-12: `skills/gamelog-comunidade/SKILL.md` (frontmatter `name` e `description`) ensina a usar as 8 ferramentas: achar o torneio, ver a partida pendente em `detalhes_torneio` e informar com `a`/`b`. O README ganha a linha da skill e a tabela spec → código → testes ganha MCX. Os testes rodam sem rede, com `io.StringIO` e dados gravados direto no banco, e cobrem:
  - `test_mcx_01_lista_por_escopo` e `test_mcx_01_limite_de_taxa`;
  - `test_mcx_02_privado_nao_encontrado` (clube privado, clube removido, torneio de clube privado e lista privada) e `test_mcx_02_rotas_html_mantem_404`;
  - `test_mcx_03_meus_clubes_sem_pendente`;
  - `test_mcx_04_meta_e_jogo_do_mes` e `test_mcx_04_contribuinte_oculto`;
  - `test_mcx_05_filtros_e_ordem`;
  - `test_mcx_06_chave_classificacao_e_minha_partida` e `test_mcx_06_orcamento_de_consultas`;
  - `test_mcx_07_inscricao_vagas_prazo_e_duplicada`;
  - `test_mcx_08_consenso_confirma`, `test_mcx_08_divergencia_contesta` e `test_mcx_08_nao_participante`;
  - `test_mcx_09_auditoria_dos_codigos`;
  - `test_mcx_10_lista_inteligente_paginada_e_progresso`;
  - `test_mcx_11_menor_barrado_e_vinculado_pendente` e `test_mcx_11_sem_campos_de_conta`;
  - `test_mcx_12_skill_cita_ferramentas` (a verificação de MCP-11 passa a incluir a skill nova).

## Fora do escopo
Criar, editar ou remover clubes e torneios pelo MCP, entrar e sair de clube, desistir do torneio, publicar, denunciar ou moderar no mural, arbitrar partidas (decisão, W.O. e correção), definir jogo do mês e metas, criar, editar, congelar ou exportar listas inteligentes, endpoints novos na API v2 para essas entidades, SVG da chave na resposta, `resources` e `prompts` do protocolo.
