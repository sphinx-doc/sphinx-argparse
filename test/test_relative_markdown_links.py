import pytest


@pytest.mark.sphinx('html', testroot='relative-markdown-link')
def test_any_xref_does_not_warn(app):
    app.build()
    assert 'no command xref target' not in app._warning.getvalue()
