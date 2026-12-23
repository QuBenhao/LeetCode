package golang

import (
	problem "leetCode/problems/problems_319"
	"testing"
)

func TestSolution(t *testing.T) {
	TestEach(t, "319", "problems", problem.Solve)
}
