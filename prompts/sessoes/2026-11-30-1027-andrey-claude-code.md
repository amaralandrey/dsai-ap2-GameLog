# Sessão Claude Code: testes que matam os mutantes sobreviventes (2026-11-30)

**Ferramenta:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`), sem subagentes nesta parte
**Quem conduziu:** Andrey
**Ponto de partida:** `origin/main` em `59d525b`, na mesma conversa da auditoria de defeitos
(`prompts/sessoes/2026-11-30-0829-andrey-claude-code.md`, PR #92)

## Custo

Medido no log da sessão (`~/.claude/projects/.../<id>.jsonl`): linhas `assistant` com `usage` a partir do pedido
deste PR (10h27 em Belém), o maior `usage` por `message.id`, preço da API do Opus usado nos registros anteriores.

| Tipo de token | Tokens | Preço (US$/1M) | Custo (US$) |
|---|---:|---:|---:|
| Entrada | 58 | 4,00 | 0,00 |
| Saída | 14.834 | 20,00 | 0,30 |
| Leitura de cache | 7.480.004 | 0,20 | 1,50 |
| Escrita de cache (TTL 5 min) | 0 | 5,00 | 0,00 |
| Escrita de cache (TTL 1h) | 36.666 | 8,00 | 0,29 |
| **Total** | **7.531.562** | | **≈ 2,09** |

São 28 requisições ao modelo, todas da sessão principal. A conta não inclui as requisições que escreveram este
registro. A auditoria que achou os mutantes está no registro do PR #92.

## Prompts

1. vamos para a #85

## Como foi feito

1. **Lista.** Dos 12 mutantes que a auditoria viu sobreviver, os 2 de TRN ficaram de fora: o das vagas é
   equivalente (a reconferência depois do `flush` barra igual) e o teto de 30 dias do prazo da rodada não está na
   spec. Restaram 11.
2. **Testes.** Um teste por mutante, com a sigla do critério no nome:
   - CHV-05: o bye do suíço vale 3 pontos na classificação;
   - CHV-01: participante repetido é recusado nos quatro formatos;
   - PMN-07: tipos de engajamento listados literalmente, não mais pela constante do código;
   - PMN-04: adolescente com perfil público fica fora do ranking global;
   - CAD-04: quatro falhas ainda entram;
   - HRS-07: a prévia vale aos 59 minutos;
   - PRG-10: sequência de uma semana não avisa;
   - DIR-10: "vence em até 3 dias" com 2,5 dias e sem ele com 3,5 dias;
   - DIA-02: a regra comum da importação recusa amanhã;
   - AP2-03: o token vence no instante exato;
   - RTN-01: a linha no instante do prazo ainda fica.
3. **Mutação de novo.** O mesmo script da auditoria aplicou cada mutante na worktree e restaurou o arquivo: os 11
   morreram, cada um pelo teste novo dele, e o `git status` mostrou só os testes alterados.
4. **Relógio.** `test_gam_13_recalcular_sem_aviso_para_antigas` usava `now()` real nas datas das avaliações e na
   data esperada e podia falhar na virada do dia em UTC. Passou a usar uma data fixa.
5. **Verificação.** Os 10 arquivos de teste alterados: 392 verdes.

## Artefatos

| Item | Conteúdo | Situação |
|---|---|---|
| `test/mutantes-issue-85` | 10 testes novos e 2 ajustados, em 10 arquivos | PR a abrir |

## Decisões

- **Só teste:** nenhum código de `src/` mudou. Cada commit leva no trailer `Spec:` a spec do critério que cobre.
- **Asserções fracas mantidas:** `test_prv05_…` e `test_rsn05_…` conferem o status que importa (200 em vez do
  redirecionamento, 400 na página de link inválido), e `test_gam_11_banco_vazio` tem valor baixo.
- **Relógio real em `test_direitos.py`, `test_denuncias.py` e `test_backup.py`:** usam diferenças de dias ou horas
  sem comparar datas de calendário, então não falham na virada do dia. Ficaram como estão.

## Pontos de atenção

- **Amostra:** a auditoria mutou 45 pontos, e a rubrica pode mutar outros. Os critérios com limite numérico ainda
  sem o caso de dentro e o de fora são o próximo lugar para procurar.
