from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input=[10, 30, 20, 10], Output=[20, 30]))
		self.testcases.append(case(Input=[100, 100], Output=[]))

	def get_testcases(self):
		return self.testcases
