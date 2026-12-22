from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input="abbca", Output=28))
		self.testcases.append(case(Input="code", Output=20))

	def get_testcases(self):
		return self.testcases
