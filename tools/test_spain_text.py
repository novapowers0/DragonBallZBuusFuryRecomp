import unittest

from spain_text import dialogue_aliases


class DialogueAliasTests(unittest.TestCase):
    def test_requires_matching_descriptor_in_both_languages(self):
        usa = b'aaaabbbbaaaabbbbaaaacccc'
        es = b'111111111111111122221111'
        self.assertEqual(dialogue_aliases(usa,es,{0,4},0,len(usa)),{8:0,12:4})

    def test_rejects_ambiguous_source(self):
        with self.assertRaisesRegex(ValueError,'Ambiguous'):
            dialogue_aliases(b'12341234',b'56785678',{0,4},0,8)
