# Maintaining the Links methods note

Follow the section order in the [source index](README.md). Keep renderer
settings in [config.yaml](config.yaml), citations in [references.bib](references.bib),
and LaTeX setup in [preamble.md](preamble.md).

Base empirical claims on the [synthetic metadata fixture](../../tests/fixtures/organizer_neutral.json)
and [native regression test](../../tests/unit/test_organizer_manuscript_fixture.py).
Use the [reproduction instructions](04_reproduction.md) to run the focused test.
When updating that fixture, check the recorded digest, duplicate retention,
tie handling, first-two limit, and byte-identical JSON replay against the
results section. These checks cover local metadata organization.

Use the pinned Template checkout linked from the [source index](README.md)
to render PDF and HTML and run validation. Register a disposable Links
checkout because the renderer writes to project-level `output/`.
