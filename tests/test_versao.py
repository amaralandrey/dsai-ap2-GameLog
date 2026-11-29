import pytest

from app import create_app
from app.models import db

COMMIT = "819bbb5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9c"


@pytest.fixture
def rodape(tmp_path, monkeypatch):
    def abrir(commit=None, slug=None):
        for nome, valor in (("RENDER_GIT_COMMIT", commit), ("RENDER_GIT_REPO_SLUG", slug)):
            if valor is None:
                monkeypatch.delenv(nome, raising=False)
            else:
                monkeypatch.setenv(nome, valor)
        app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path}/t.db"})
        html = app.test_client().get("/").get_data(as_text=True)
        with app.app_context():
            db.engine.dispose()
        return html.split("<footer>")[1].split("</footer>")[0]

    return abrir


def test_ver_01_rodape_mostra_commit_curto_com_link(rodape):
    html = rodape(COMMIT, "amaralandrey/dsai-ap2-GameLog")
    assert f'versão <a href="https://github.com/amaralandrey/dsai-ap2-GameLog/commit/{COMMIT}">819bbb5</a>' in html


def test_ver_02_sem_commit_no_ambiente_rodape_sem_versao(rodape):
    html = rodape(slug="amaralandrey/dsai-ap2-GameLog")
    assert "versão" not in html
    assert "github.com" not in html


@pytest.mark.parametrize("commit", ["819bbb", "819BBB5", "819bbb5x", "a" * 41, '819bbb5"><script>'])
def test_ver_03_commit_invalido_some_do_rodape(rodape, commit):
    html = rodape(commit, "amaralandrey/dsai-ap2-GameLog")
    assert "versão" not in html


@pytest.mark.parametrize("slug", ["", "amaralandrey", "a/b/c", 'a/b"><script>', "evil.com/x y"])
def test_ver_03_slug_invalido_mostra_commit_sem_link(rodape, slug):
    html = rodape(COMMIT, slug)
    assert "versão 819bbb5" in html
    assert "github.com" not in html


def test_ver_03_commit_curto_de_7_caracteres_vale(rodape):
    html = rodape("819bbb5", "amaralandrey/dsai-ap2-GameLog")
    assert 'commit/819bbb5">819bbb5</a>' in html
