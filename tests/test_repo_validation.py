"""Regression tests for the documented native-adapter metadata subset."""

from pathlib import Path
import tempfile
import unittest

from scripts.validate_repo import frontmatter


class FrontmatterTests(unittest.TestCase):
    def parse(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "agent.md"
            path.write_text(text, encoding="utf-8")
            return frontmatter(path)[0]

    def test_double_quoted_escapes_and_embedded_delimiter_are_strings(self):
        fields = self.parse(
            '---\nname: land-search\ndescription: "Строка \\"с кавычками\\" и --- внутри"\n---\nBody'
        )
        self.assertEqual(fields["name"], "land-search")
        self.assertEqual(fields["description"], 'Строка "с кавычками" и --- внутри')

    def test_single_quoted_apostrophe_and_boolean_flags(self):
        fields = self.parse(
            "---\nname: 'land-search'\ndescription: 'Agent''s work'\n"
            "subagent: true\nmainAgent: false\n---\n"
        )
        self.assertEqual(fields["description"], "Agent's work")
        self.assertIs(fields["subagent"], True)
        self.assertIs(fields["mainAgent"], False)

    def test_unterminated_quotes_and_trailing_data_are_rejected(self):
        for value in ('"unterminated', "'unterminated", '"valid" garbage', "'valid' garbage", '"bad\\q"'):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "Некорректное поле description"):
                    self.parse(f"---\nname: land-search\ndescription: {value}\n---\n")

    def test_duplicate_and_unknown_fields_are_rejected(self):
        for extra, message in (
            ('name: land-other', "Повторяющееся поле"),
            ('description: "another"', "Повторяющееся поле"),
            ('tools: Read', "Неизвестное поле"),
            ('unexpected: true', "Неизвестное поле"),
        ):
            with self.subTest(extra=extra):
                with self.assertRaisesRegex(ValueError, message):
                    self.parse(f'---\nname: land-search\ndescription: "Valid"\n{extra}\n---\n')

    def test_exact_delimiters_and_supported_scalar_types_are_required(self):
        for text in (
            ' ---\nname: land-search\ndescription: "Valid"\n---\n',
            '---\nname: land-search\ndescription: "Valid"\n--- trailing\n',
            '---\nname: land-search\ndescription: >-\n  multiline\n---\n',
            '---\nname: land-search\ndescription: true\n---\n',
            '---\nname: land-search\ndescription: null\n---\n',
            '---\nname: land-search\ndescription: [one, two]\n---\n',
            '---\nname: land-search\ndescription: "Valid"\nsubagent: "true"\n---\n',
            '---\nname: land-search\ndescription: "Valid"\nmainAgent: yes\n---\n',
            '---\nname: land-search\ndescription: "Valid" # comment\n---\n',
            '---\nname: land-search\ndescription: "Valid"\nignored garbage\n---\n',
        ):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    self.parse(text)


if __name__ == "__main__":
    unittest.main()
