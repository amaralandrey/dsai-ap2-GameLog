# Sessão Claude Code: auditoria de defeitos e seis correções (2026-11-30)

**Ferramenta:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`), quatro subagentes `general-purpose` de auditoria
(integração, acesso, correção contra as specs, mutação)
**Quem conduziu:** Andrey
**Ponto de partida:** `main` em `59d525b` (merge do #71)

## Custo

Medido no log da sessão (`~/.claude/projects/.../<id>.jsonl`) e nos quatro dos subagentes: linhas `assistant` com
`usage`, o maior `usage` por `message.id`, preço da API do Opus usado nos registros anteriores. A conta cobre a
conversa inteira, inclusive a análise de status e a discussão sobre o banco, que não geraram commit.

| Tipo de token | Tokens | Preço (US$/1M) | Custo (US$) |
|---|---:|---:|---:|
| Entrada | 682 | 4,00 | 0,00 |
| Saída | 126.169 | 20,00 | 2,52 |
| Leitura de cache | 42.744.658 | 0,20 | 8,55 |
| Escrita de cache (TTL 5 min) | 695.734 | 5,00 | 3,48 |
| Escrita de cache (TTL 1h) | 198.651 | 8,00 | 1,59 |
| **Total** | **43.765.894** | | **≈ 16,14** |

São 330 requisições ao modelo: 106 da sessão principal e 224 dos subagentes. A conta não inclui as requisições que
escreveram este registro.

## Prompts

1. faça uma analise detalhada do estado do projeto
2. não é sugestão, apenas ideação. vale a pena migrar o banco para algo persistente? ha algumas sessões houve a
   sugestão de usar postgresql. a principal restrição é o prazo, são 8:46, podemos commitar ate as 23:00
3. leitura aceita. antes de prosseguir, gostaria de um overview de falhas ou bugs não detectados - não execute
   ainda, primeiro me explique se isso é uma atividade válida e qual seria o nome dela no ciclo de vida do software,
   se houver.
4. vamos executar
5. prepare as issues primeiro
6. faça a junção de issues conforme proposto
7. (rodou o script de criação das issues)
8. Nada será atribuido ao Fabricio hoje, assumiremos esse risco. comece pela ordem melhor avaliada.

## Como foi feito

1. **Análise de status.** Rubrica critério a critério: autoria 393 × 58 commits (87/13), 7 de 62 PRs com
   aprovação, trailers em 447 de 451 commits, mediana de 40 linhas por commit, +32,4 mil linhas (`cloc --diff`),
   dia 24/11 sem registro (#72).
2. **Banco persistente.** Descartado: trocar SQLite por PostgreSQL fere a regra 1 do plano (stack fixa) e o
   GLOBAL-11. O BKP-11 (`restaurar-inicial`) já cobre a volatilidade do Render, e falta só um destino privado para o
   arquivo.
3. **Auditoria (verificação estática na fase de hardening).** Quatro subagentes, só leitura, em paralelo:
   - integração entre as specs mergeadas em cadeia (#62–#66);
   - controle de acesso, com as 255 rotas enumeradas pelo `url_map`;
   - correção contra as specs, com fuzz do chaveamento de 2 a 39 participantes;
   - mutação: 45 mutantes em cópias descartáveis.

   Resultado: 21 defeitos únicos (18 confirmados com teste ou leitura sem ambiguidade, 3 plausíveis) e 10 mutantes
   sobreviventes.
4. **Issues.** Rascunhos revisados pelo Andrey, 05–07 e 13–14 juntadas: #74 a #85, todas com o label `bug`.
5. **Correções, uma worktree e uma branch por issue a partir de `origin/main`.** Em cada uma, primeiro o teste que
   falha, depois o conserto:
   - #74: `registrar` e `retirar_contestacao` olham o vínculo ativo;
   - #76: comentário preservado segura a avaliação;
   - #79: o MCP filtra pela idade do dono do token, e a exportação de lista aplica `pode_ver`;
   - #80: curtir e comentar exigem `pode_ver_perfil`;
   - #83: na última tentativa, a falha temporária marca `falhou`;
   - #75: emenda de spec (DEN-06, IDA-11, EML-05, OFR-06) e depois o código.
6. **Verificação.** Os testes de cada parte passaram em cada worktree. Os 5 testes novos da #75 rodaram sobre uma
   cópia da `main` sem o conserto e falharam todos. Os seis patches aplicados juntos sobre a `main`, sem conflito,
   passaram na suíte inteira: 1780 verdes em 12 min.

## Artefatos

| Item | Conteúdo | Situação |
|---|---|---|
| Issues #74–#85 | 12 issues da auditoria | abertas |
| `fix/idade-vinculado-issue-74` | Fixes #74 | PR a abrir |
| `fix/comentario-preservado-issue-76` | Fixes #76 | PR a abrir |
| `fix/classificacao-mcp-issue-79` | Refs #79 (itens 1 e 2) | PR a abrir |
| `fix/curtir-perfil-privado-issue-80` | Fixes #80 | PR a abrir |
| `fix/email-pendente-issue-83` | Fixes #83 | PR a abrir |
| `fix/conta-suspensa-issue-75` | spec + Fixes #75 | PR a abrir |

## Decisões

- **Banco:** fica o SQLite. A migração anula a AP2 e não pontua na rubrica.
- **Uma branch por issue:** PRs pequenos e independentes. Os seis aplicam sem conflito sobre a `main` em qualquer
  ordem. A função nova da #75 em `idade.py` foi para a seção de moderação, longe da inserção da #74.
- **Motivo da suspensão sem coluna nova (#75):** abaixo de 12 anos pela data gravada é suspensão por idade; as
  outras são de moderação ou de exclusão. Não precisa de `./dev.sh reset`.
- **#79 com `Refs`:** o item 3 (torneio e jogo do mês do clube) é plausível e pede decisão na spec.
- **Autoria:** o Andrey decidiu não atribuir nada ao Fabrício hoje e assumir o risco no critério.
- **Registro num PR próprio:** os seis PRs de correção apontam para este arquivo, como no #67 e no #73.

## Pontos de atenção

- **Abertas, para depois:** #77, #78, #81, #82, #84, #85 e o item 3 da #79.
- **Mutação (#85):** os 10 mutantes sobreviventes continuam. É o critério de maior peso (9 pontos).
- **Registro de 24/11 (#72):** pendente com o Fabrício.
