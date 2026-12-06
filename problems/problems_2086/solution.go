package problem2086

import (
	"encoding/json"
	"log"
	"strings"
)

func minimumBuckets(hamsters string) int {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var hamsters string

	if err := json.Unmarshal([]byte(inputValues[0]), &hamsters); err != nil {
		log.Fatal(err)
	}

	return minimumBuckets(hamsters)
}
