from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input=['dcab', [[0, 3], [1, 2]]], Output="bacd"))
		self.testcases.append(case(Input=['dcab', [[0, 3], [1, 2], [0, 2]]], Output="abcd"))
		self.testcases.append(case(Input=['cba', [[0, 1], [1, 2]]], Output="abc"))

	def get_testcases(self):
		return self.testcases
