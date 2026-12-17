package golang

import (
	problem "leetCode/problems/problems_3500"
	"testing"
)

func TestSolution(t *testing.T) {
	TestEach(t, "3500", "problems", problem.Solve)
}
