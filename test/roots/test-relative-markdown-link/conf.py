from docutils import nodes
from sphinx import addnodes

extensions = ['sphinxarg.ext']


def setup(app):
    def any_link_role(name, rawtext, text, lineno, inliner, options=None, content=None):
        # Mirrors the pending_xref generated for relative links by
        # recommonmark (reftype='any' and no explicit refdomain).
        node = addnodes.pending_xref(
            rawtext,
            refdomain=None,
            reftype='any',
            reftarget=text,
            refexplicit=True,
            refwarn=True,
        )
        node += nodes.literal(rawtext, text)
        return [node], []

    app.add_role('any-link', any_link_role)
