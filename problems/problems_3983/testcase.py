from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input=['cat', 'chat'], Output=True))
		self.testcases.append(case(Input=['plane', 'apple'], Output=False))

	def get_testcases(self):
		return self.testcases
