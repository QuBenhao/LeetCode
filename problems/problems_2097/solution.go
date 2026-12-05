package problem2097

import (
	"encoding/json"
	"log"
	"strings"
)

func validArrangement(pairs [][]int) [][]int {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var pairs [][]int

	if err := json.Unmarshal([]byte(inputValues[0]), &pairs); err != nil {
		log.Fatal(err)
	}

	return validArrangement(pairs)
}
