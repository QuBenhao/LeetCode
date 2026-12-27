package problem3964

import (
	"encoding/json"
	"log"
	"strings"
)

func minLights(lights []int) int {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var lights []int

	if err := json.Unmarshal([]byte(inputValues[0]), &lights); err != nil {
		log.Fatal(err)
	}

	return minLights(lights)
}
