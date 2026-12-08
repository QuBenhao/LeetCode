package problem2256

import (
	"encoding/json"
	"log"
	"strings"
)

func minimumAverageDifference(nums []int) int {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var nums []int

	if err := json.Unmarshal([]byte(inputValues[0]), &nums); err != nil {
		log.Fatal(err)
	}

	return minimumAverageDifference(nums)
}
