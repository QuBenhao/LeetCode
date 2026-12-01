package golang

import (
	problem "leetCode/problems/problems_1201"
	"testing"
)

func TestSolution(t *testing.T) {
	TestEach(t, "1201", "problems", problem.Solve)
}
