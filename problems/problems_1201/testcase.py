from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input=[3, 2, 3, 5], Output=4))
		self.testcases.append(case(Input=[4, 2, 3, 4], Output=6))
		self.testcases.append(case(Input=[5, 2, 11, 13], Output=10))

	def get_testcases(self):
		return self.testcases
