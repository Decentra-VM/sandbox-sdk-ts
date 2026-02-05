import nox


@nox.session(reuse_venv=True, name="test")
def test(session: nox.Session) -> None:
    session.install("-r", "requirements-dev.lock")
    session.install("-e", ".")
    session.run("pytest", *session.posargs)
