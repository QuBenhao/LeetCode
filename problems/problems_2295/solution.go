package problem2295

import (
	"encoding/json"
	"log"
	"strings"
)

func arrayChange(nums []int, operations [][]int) []int {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var nums []int
	var operations [][]int

	if err := json.Unmarshal([]byte(inputValues[0]), &nums); err != nil {
		log.Fatal(err)
	}
	if err := json.Unmarshal([]byte(inputValues[1]), &operations); err != nil {
		log.Fatal(err)
	}

	return arrayChange(nums, operations)
}
