from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input="H..H", Output=2))
		self.testcases.append(case(Input=".H.H.", Output=1))
		self.testcases.append(case(Input=".HHH.", Output=-1))

	def get_testcases(self):
		return self.testcases
