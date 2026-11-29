# Versão no rodapé (2026-11-29)

## O quê e por quê

A rubrica da AP2 pede a URL pública servindo a `HEAD` da `main`, mas hoje nada na página diz qual commit está no ar:
quem audita (e a própria dupla, depois de um merge) não sabe se o deploy do Render terminou ou se a produção ficou
num commit antigo. O Render informa o commit do deploy na variável `RENDER_GIT_COMMIT` e o repositório em
`RENDER_GIT_REPO_SLUG` (`usuario/repositorio`), disponíveis em tempo de execução. O rodapé passa a mostrar o commit
curto, com link para ele no GitHub, para conferir a produção com um `curl`.

## Critérios de aceitação

- VER-01: com `RENDER_GIT_COMMIT` e `RENDER_GIT_REPO_SLUG` definidas, o rodapé de toda página mostra "versão" e os 7 primeiros caracteres do commit, com link para `https://github.com/<slug>/commit/<commit completo>`
- VER-02: sem `RENDER_GIT_COMMIT` (dev local e testes), o rodapé não mostra versão nem link
- VER-03: só vale commit hexadecimal minúsculo de 7 a 40 caracteres e slug no formato `usuario/repositorio` (letras, dígitos, `-`, `_` e `.`); commit inválido some do rodapé, e slug inválido mostra o commit curto sem link
- VER-04: os testes rodam sem rede, fixando as variáveis no ambiente, e cobrem VER-01..03

## Fora do escopo

Commit lido do `git` local (subprocesso) no dev, endpoint JSON de versão, data do deploy e nome da branch.
