package problem3894

import (
	"encoding/json"
	"log"
	"strings"
)

func trafficSignal(timer int) string {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var timer int

	if err := json.Unmarshal([]byte(inputValues[0]), &timer); err != nil {
		log.Fatal(err)
	}

	return trafficSignal(timer)
}
