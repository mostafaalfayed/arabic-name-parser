import unittest

from arabic_names import clean_text, format_name, normalize, parse_name, unique_names


class TestParsing(unittest.TestCase):
    def test_three_parts(self):
        parts = parse_name("أحمد محمد علي")
        self.assertEqual(parts.first, "أحمد")
        self.assertEqual(parts.father, "محمد")
        self.assertEqual(parts.family, "علي")
        self.assertFalse(parts.compound)

    def test_two_parts(self):
        parts = parse_name("سارة فؤاد")
        self.assertEqual(parts.first, "سارة")
        self.assertIsNone(parts.father)
        self.assertEqual(parts.family, "فؤاد")

    def test_one_part(self):
        parts = parse_name("مصطفى")
        self.assertEqual(parts.first, "مصطفى")
        self.assertIsNone(parts.family)

    def test_honorific(self):
        parts = parse_name("د. أحمد محمد علي")
        self.assertEqual(parts.honorific, "د.")
        self.assertEqual(parts.first, "أحمد")

    def test_honorific_without_dot(self):
        parts = parse_name("مه أحمد محمد")
        self.assertEqual(parts.honorific, "م.ه.")
        self.assertEqual(parts.first, "أحمد")

    def test_compound_abd(self):
        parts = parse_name("عبد الرحمن محمود")
        self.assertTrue(parts.compound)
        self.assertEqual(parts.first, "عبد الرحمن")
        self.assertEqual(parts.family, "محمود")

    def test_compound_abu(self):
        parts = parse_name("أبو بكر الصديق")
        self.assertTrue(parts.compound)
        self.assertEqual(parts.first, "أبو بكر")
        self.assertEqual(parts.family, "الصديق")

    def test_compound_nour(self):
        parts = parse_name("نور الدين حسن")
        self.assertTrue(parts.compound)
        self.assertEqual(parts.first, "نور الدين")

    def test_not_compound(self):
        parts = parse_name("محمد نور")
        self.assertFalse(parts.compound)
        self.assertEqual(parts.first, "محمد")

    def test_four_parts(self):
        parts = parse_name("أحمد محمد مصطفى علي")
        self.assertEqual(parts.first, "أحمد")
        self.assertEqual(parts.father, "محمد")
        self.assertEqual(parts.family, "علي")
        self.assertEqual(parts.extra, ["مصطفى"])

    def test_connector_removed(self):
        parts = parse_name("أحمد بن محمد علي")
        self.assertEqual(parts.father, "محمد")
        self.assertEqual(parts.family, "علي")

    def test_trailing_noise_removed(self):
        parts = parse_name("أحمد محمد باشا")
        self.assertEqual(parts.family, "محمد")

    def test_empty(self):
        self.assertIsNone(parse_name("").first)
        self.assertIsNone(parse_name(None).first)


class TestNormalization(unittest.TestCase):
    def test_hamza_and_ya(self):
        self.assertEqual(normalize("أحمد مصطفى"), "احمد مصطفي")

    def test_ta_marbuta(self):
        self.assertEqual(normalize("فاطمة"), "فاطمه")

    def test_tatweel_and_diacritics(self):
        self.assertEqual(clean_text("مُحَمَّــد"), "محمد")

    def test_key_ignores_spacing(self):
        self.assertEqual(parse_name("أحمد  محمد علي").key, parse_name("احمد محمد علي").key)

    def test_key_differs_for_different_names(self):
        self.assertNotEqual(parse_name("أحمد علي").key, parse_name("أحمد محمد").key)


class TestHelpers(unittest.TestCase):
    def test_unique_names(self):
        names = ["أحمد محمد علي", "احمد محمد علي", "سارة فؤاد"]
        self.assertEqual(len(unique_names(names)), 2)

    def test_sort_key_ignores_al(self):
        self.assertLess(parse_name("أحمد الحسن").sort_key, parse_name("أحمد محمد").sort_key)

    def test_format_short(self):
        self.assertEqual(format_name(parse_name("د. أحمد محمد علي"), "short"), "أحمد علي")

    def test_format_family_first(self):
        self.assertEqual(format_name(parse_name("أحمد محمد علي"), "family_first"), "علي، أحمد")


if __name__ == "__main__":
    unittest.main(verbosity=2)
