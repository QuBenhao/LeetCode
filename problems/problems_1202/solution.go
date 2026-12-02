package problem1202

import (
	"encoding/json"
	"log"
	"strings"
)

func smallestStringWithSwaps(s string, pairs [][]int) string {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var s string
	var pairs [][]int

	if err := json.Unmarshal([]byte(inputValues[0]), &s); err != nil {
		log.Fatal(err)
	}
	if err := json.Unmarshal([]byte(inputValues[1]), &pairs); err != nil {
		log.Fatal(err)
	}

	return smallestStringWithSwaps(s, pairs)
}
