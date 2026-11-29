import solution
from typing import *
from python.object_libs import call_method


class Solution(solution.Solution):
    def solve(self, test_input=None):
        ops, inputs = test_input
        obj = Cashier(*inputs[0])
        return [None] + [call_method(obj, op, *ipt) for op, ipt in zip(ops[1:], inputs[1:])]


class Cashier:
    def __init__(self, n: int, discount: int, products: list[int], prices: list[int]):
        pass

    def getBill(self, product: list[int], amount: list[int]) -> float:
        pass

