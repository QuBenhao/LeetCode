package problem2076

import (
	"encoding/json"
	"log"
	"strings"
)

func friendRequests(n int, restrictions [][]int, requests [][]int) []bool {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var n int
	var restrictions [][]int
	var requests [][]int

	if err := json.Unmarshal([]byte(inputValues[0]), &n); err != nil {
		log.Fatal(err)
	}
	if err := json.Unmarshal([]byte(inputValues[1]), &restrictions); err != nil {
		log.Fatal(err)
	}
	if err := json.Unmarshal([]byte(inputValues[2]), &requests); err != nil {
		log.Fatal(err)
	}

	return friendRequests(n, restrictions, requests)
}
