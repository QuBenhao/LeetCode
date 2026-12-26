from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input=60, Output="Red"))
		self.testcases.append(case(Input=5, Output="Invalid"))

	def get_testcases(self):
		return self.testcases
