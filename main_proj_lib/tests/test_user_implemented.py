"""Run the legacy generator checks on the built-in fixture or a supplied module."""
from pathlib import Path
import sys
import unittest

LIB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LIB))
from qagen import delayed_execution as de, utils
from unit_tester_generators import QA_unit_tester_example


def run_tests(qag_file):
    path = LIB.parent / "math_taxonomy" / qag_file
    generator = utils.get_classes(str(path))[0]
    cases = (Test_seed_all, Test_init_consistent_qa_variables, Test_init_qa_variables, Test_Q, Test_A)
    return unittest.TextTestRunner().run(unittest.TestSuite(cls(generator=generator) for cls in cases))


class GeneratorCase(unittest.TestCase):
    def __init__(self, methodName="runTest", *, generator=QA_unit_tester_example):
        super().__init__(methodName)
        self.generator = generator

    def setUp(self):
        self.qa_constructor = self.generator()
        self.qa_constructor.seed_all(17)


class Test_seed_all(GeneratorCase):

    def runTest(self):
        #test seeding changes how variables are generated
        permute = False
        qag = self.qa_constructor
        for n in range(1, 100):
            seed = n
            qag.seed_all(seed)
            name1 = qag.get_names(1)
            symbol1 = qag.get_symbols(1)
            variables1, const_variables1 = qag._create_all_variables()
            qag.reset_variables_states()
            qag.seed_all(seed)
            name2 = qag.get_names(1)
            symbol2 = qag.get_symbols(1)
            variables2, const_variables2 = qag._create_all_variables()
            qag.seed_all(seed-1)
            if name1 != qag.get_names(1):
                permute = True
            self.assertTrue(name1 == name2, msg='Name generation by seed should be deterministic')
            self.assertTrue(str(symbol1) == str(symbol2), msg='Symbol generation by seed should be deterministic')
            self.assertTrue(variables1 == variables2, msg='Variable generation by seed should be deterministic')
            self.assertTrue(const_variables1 == const_variables2, msg='Consistent variable generation by seed should be deterministic')
        self.assertTrue(permute, msg='Seeding should cause generation of different variable values')

class Test_init_consistent_qa_variables(GeneratorCase):

    def runTest(self):
        qag = self.qa_constructor

        seed = 17
        qag.seed_all(seed)
        vars1 = qag.init_consistent_qa_variables()
        qag.reset_variables_states()
        qag.seed_all(seed)
        vars2 = qag.init_consistent_qa_variables()

        seed2 = 23
        seed3 = 47
        qag.debug = True
        qag.seed_all(seed2)
        vars3 = qag.init_consistent_qa_variables()
        qag.seed_all(seed3)
        vars4 = qag.init_consistent_qa_variables()

        self.assertTrue(vars2 == vars1, msg='Generation by seed should be deterministic')
        self.assertTrue(vars3 == vars4, msg='Debug flag should remove random generation of variables') #test that debug flag removes randomness
        self.assertTrue(len(vars1) == len(set(vars1)), msg='Variables should not contain duplicates')
        self.assertTrue(len(vars1) > 0, msg='Number of variables generated should be at least 1')
        self.assertTrue(((len(qag.sympy_vars)) > 0 or (len(qag.names) > 0)), msg='Either names or symbols should be generated.')

class Test_init_qa_variables(GeneratorCase):

    def runTest(self):
        qag = self.qa_constructor
        seed = 17
        qag.seed_all(seed)
        vars1 = qag.init_qa_variables()
        qag.reset_variables_states()
        qag.seed_all(seed)
        vars2 = qag.init_qa_variables()

        seed2 = 23
        seed3 = 47
        qag.debug = True
        qag.seed_all(seed2)
        vars3 = qag.init_qa_variables()
        qag.seed_all(seed3)
        vars4 = qag.init_qa_variables()

        self.assertTrue(vars2 == vars1, msg='Generation by seed should be deterministic')
        self.assertTrue(vars3 == vars4, msg='Debug flag should remove random generation of variables') #test that debug flag removes randomness
        self.assertTrue(len(vars1) == len(set(vars1)), msg='Generated variables should not contain duplicates')

class Test_Q(GeneratorCase):

    def runTest(self):
        qag = self.qa_constructor
        variables, const_variables = qag._create_all_variables()
        qag.generator_unit_test = True
        question_ob = qag.Q(*variables, *const_variables)
        self.assertTrue(isinstance(question_ob, de.DelayedExecution), msg='Question implementation must use perg, seqg, choiceg.')


class Test_A(GeneratorCase):

    def runTest(self):
        qag = self.qa_constructor
        variables, const_variables = qag._create_all_variables()
        qag.generator_unit_test = True
        answer_ob = qag.A(*variables, *const_variables)
        self.assertTrue(isinstance(answer_ob, de.DelayedExecution), msg='Answer implementation must use perg, seqg, choiceg.')


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(not run_tests(sys.argv[1]).wasSuccessful())
    unittest.main()
