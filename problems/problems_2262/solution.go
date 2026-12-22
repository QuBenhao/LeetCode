package problem2262

import (
	"encoding/json"
	"log"
	"strings"
)

func appealSum(s string) int64 {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var s string

	if err := json.Unmarshal([]byte(inputValues[0]), &s); err != nil {
		log.Fatal(err)
	}

	return appealSum(s)
}
