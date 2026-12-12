from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input=[-5, 7, 0], Output=3500000))
		self.testcases.append(case(Input=[-4, -2, -1, -3], Output=1200000))
		self.testcases.append(case(Input=[0, 10, 0], Output=0))

	def get_testcases(self):
		return self.testcases
