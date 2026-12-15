package problem1992

import (
	"encoding/json"
	"log"
	"strings"
)

func findFarmland(land [][]int) [][]int {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var land [][]int

	if err := json.Unmarshal([]byte(inputValues[0]), &land); err != nil {
		log.Fatal(err)
	}

	return findFarmland(land)
}
