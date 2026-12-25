package problem3842

import (
	"encoding/json"
	"log"
	"strings"
)

func toggleLightBulbs(bulbs []int) []int {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var bulbs []int

	if err := json.Unmarshal([]byte(inputValues[0]), &bulbs); err != nil {
		log.Fatal(err)
	}

	return toggleLightBulbs(bulbs)
}
