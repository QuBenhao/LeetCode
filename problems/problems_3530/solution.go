package problem3530

import (
	"encoding/json"
	"log"
	"strings"
)

func maxProfit(n int, edges [][]int, score []int) int {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var n int
	var edges [][]int
	var score []int

	if err := json.Unmarshal([]byte(inputValues[0]), &n); err != nil {
		log.Fatal(err)
	}
	if err := json.Unmarshal([]byte(inputValues[1]), &edges); err != nil {
		log.Fatal(err)
	}
	if err := json.Unmarshal([]byte(inputValues[2]), &score); err != nil {
		log.Fatal(err)
	}

	return maxProfit(n, edges, score)
}
