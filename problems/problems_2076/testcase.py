from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input=[3, [[0, 1]], [[0, 2], [2, 1]]], Output=[True, False]))
		self.testcases.append(case(Input=[3, [[0, 1]], [[1, 2], [0, 2]]], Output=[True, False]))
		self.testcases.append(case(Input=[5, [[0, 1], [1, 2], [2, 3]], [[0, 4], [1, 2], [3, 1], [3, 4]]], Output=[True, False, True, False]))

	def get_testcases(self):
		return self.testcases
