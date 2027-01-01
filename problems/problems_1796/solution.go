package problem1796

import (
	"encoding/json"
	"log"
	"strings"
)

func secondHighest(s string) int {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var s string

	if err := json.Unmarshal([]byte(inputValues[0]), &s); err != nil {
		log.Fatal(err)
	}

	return secondHighest(s)
}
