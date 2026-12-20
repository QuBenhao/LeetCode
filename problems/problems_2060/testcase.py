from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input=['internationalization', 'i18n'], Output=True))
		self.testcases.append(case(Input=['l123e', '44'], Output=True))
		self.testcases.append(case(Input=['a5b', 'c5b'], Output=False))

	def get_testcases(self):
		return self.testcases
