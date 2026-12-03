package problem3884

import (
	"encoding/json"
	"log"
	"strings"
)

func firstMatchingIndex(s string) int {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var s string

	if err := json.Unmarshal([]byte(inputValues[0]), &s); err != nil {
		log.Fatal(err)
	}

	return firstMatchingIndex(s)
}
