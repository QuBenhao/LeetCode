from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input=[[5, 1], [4, 5], [11, 9], [9, 4]], Output=[[11, 9], [9, 4], [4, 5], [5, 1]]))
		self.testcases.append(case(Input=[[1, 3], [3, 2], [2, 1]], Output=[[1, 3], [3, 2], [2, 1]]))
		self.testcases.append(case(Input=[[1, 2], [1, 3], [2, 1]], Output=[[1, 2], [2, 1], [1, 3]]))

	def get_testcases(self):
		return self.testcases
