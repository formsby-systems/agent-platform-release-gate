import unittest

from tools import suitecheck


class SuiteCheckTests(unittest.TestCase):
    def test_failing_ids_strip_flags_and_kinds(self):
        out = 'ERROR: test_a (m.C.test_a)\nFAIL: test_b (m.C.test_b) (flags=())\nok line\n'
        self.assertEqual(suitecheck.failing_ids(out), {'test_a (m.C.test_a)', 'test_b (m.C.test_b)'})

    def test_compare_reports_new_and_fixed(self):
        self.assertEqual(suitecheck.compare({'a', 'b'}, {'b', 'c'}), {'new': ['a'], 'fixed': ['c']})


    def test_a_run_that_never_reached_its_verdict_is_not_a_pass(self):
        done = 'x\n----------------------------------------------------------------------\nRan 1739 tests in 230s\n\n'
        self.assertTrue(suitecheck.completed(done + 'FAILED (failures=3, errors=2)\n', 1, {'a'}))
        self.assertTrue(suitecheck.completed(done + 'OK (skipped=4)\n', 0, set()))
        self.assertFalse(suitecheck.completed('', -9, set()))                                  # killed before output
        self.assertFalse(suitecheck.completed('Traceback ...\nImportError: boom\n', 1, set()))  # aborted at startup
        self.assertFalse(suitecheck.completed(done.replace('1739', '0') + 'OK\n', 0, set()))   # nothing ran
        self.assertFalse(suitecheck.completed(done + 'FAILED (errors=1)\n', 1, set()))         # failed, none listed
        self.assertFalse(suitecheck.completed(done, 0, set()))                                 # no final verdict

if __name__ == '__main__':
    unittest.main()
