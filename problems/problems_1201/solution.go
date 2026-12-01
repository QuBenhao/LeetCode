package problem1201

import (
	"encoding/json"
	"log"
	"strings"
)

func nthUglyNumber(n int, a int, b int, c int) int {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var n int
	var a int
	var b int
	var c int

	if err := json.Unmarshal([]byte(inputValues[0]), &n); err != nil {
		log.Fatal(err)
	}
	if err := json.Unmarshal([]byte(inputValues[1]), &a); err != nil {
		log.Fatal(err)
	}
	if err := json.Unmarshal([]byte(inputValues[2]), &b); err != nil {
		log.Fatal(err)
	}
	if err := json.Unmarshal([]byte(inputValues[3]), &c); err != nil {
		log.Fatal(err)
	}

	return nthUglyNumber(n, a, b, c)
}
