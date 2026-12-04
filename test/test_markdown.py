"""Tests for the CommonMark-to-docutils renderer in sphinxarg.markdown."""

import pytest
from docutils import nodes

from sphinxarg.markdown import parse_markdown_block


def test_paragraph_is_not_letter_spaced():
    # https://github.com/sphinx-doc/sphinx-argparse: paragraph() used to pass
    # `' '.join(text)` as the paragraph's text child, which iterated the
    # string character by character and rendered the content twice, first
    # letter-spaced ("S o m e   t e x t") and then again as parsed children.
    [para, *_] = parse_markdown_block('Some text and more words\n')
    assert isinstance(para, nodes.paragraph)
    assert para.astext() == 'Some text and more words'
    for child in para.children:
        assert isinstance(child, nodes.Text)


def test_paragraph_with_inline_marks():
    markdown_text = 'Plain words with *emphasis* and **strong** and `code`.\n'
    [para, *_] = parse_markdown_block(markdown_text)
    assert isinstance(para.children[0], nodes.Text)
    assert isinstance(para.children[1], nodes.emphasis)
    assert isinstance(para.children[2], nodes.Text)
    assert isinstance(para.children[3], nodes.strong)
    assert isinstance(para.children[4], nodes.Text)
    assert isinstance(para.children[5], nodes.literal)
    assert para.astext() == 'Plain words with emphasis and strong and code.'
    # the emphasis text must not be letter-spaced either
    assert para.children[1].astext() == 'emphasis'


def test_paragraph_line_source_position_is_kept():
    [_, second] = parse_markdown_block('first line\n\nsecond paragraph\n')
    assert isinstance(second, nodes.paragraph)
    assert second.line == 3


def test_markdown_description_rendering():
    # The same shape as a parser description rendered with :markdownhelp:
    [intro, body, heading, ref] = parse_markdown_block(
        'Short description\n'
        '\n'
        'Longer description body.\n'
        '\n'
        '## Reference\n'
        '\n'
        'Project URL: [link text](https://example.org/)\n'
    )
    assert intro.astext() == 'Short description'
    assert body.astext() == 'Longer description body.'
    assert isinstance(heading, nodes.title)
    assert heading.astext() == 'Reference'
    assert isinstance(ref.children[0], nodes.Text)
    assert isinstance(ref.children[1], nodes.reference)
    assert ref.children[1]['refuri'] == 'https://example.org/'
    assert ref.children[1].astext() == 'link text'


def test_heading_and_headings_are_not_duplicated():
    [section] = parse_markdown_block('# Only once\n')
    assert isinstance(section, nodes.section)
    [title] = section.children
    assert isinstance(title, nodes.title)
    assert title.astext() == 'Only once'
    assert len(title.children) == 1


@pytest.mark.parametrize(
    ('markdown_text', 'expected'),
    [
        ('One line only\n', 'One line only'),
        ('words with spaces\n', 'words with spaces'),
    ],
)
def test_paragraph_text_roundtrip(markdown_text, expected):
    [para, *_] = parse_markdown_block(markdown_text)
    assert isinstance(para, nodes.paragraph)
    assert para.astext() == expected
