from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input=[['d', 'b', 'c', 'b', 'c', 'a'], 2], Output="a"))
		self.testcases.append(case(Input=[['aaa', 'aa', 'a'], 1], Output="aaa"))
		self.testcases.append(case(Input=[['a', 'b', 'a'], 3], Output=""))

	def get_testcases(self):
		return self.testcases
