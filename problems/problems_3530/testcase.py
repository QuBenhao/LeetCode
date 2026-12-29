from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input=[2, [[0, 1]], [2, 3]], Output=8))
		self.testcases.append(case(Input=[3, [[0, 1], [0, 2]], [1, 6, 3]], Output=25))

	def get_testcases(self):
		return self.testcases
