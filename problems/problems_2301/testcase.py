from collections import namedtuple
import testcase

case = namedtuple("Testcase", ["Input", "Output"])


class Testcase(testcase.Testcase):
	def __init__(self):
		self.testcases = []
		self.testcases.append(case(Input=['fool3e7bar', 'leet', [['e', '3'], ['t', '7'], ['t', '8']]], Output=True))
		self.testcases.append(case(Input=['fooleetbar', 'f00l', [['o', '0']]], Output=False))
		self.testcases.append(case(Input=['Fool33tbaR', 'leetd', [['e', '3'], ['t', '7'], ['t', '8'], ['d', 'b'], ['p', 'b']]], Output=True))

	def get_testcases(self):
		return self.testcases
