package problem2301

import (
	"encoding/json"
	"log"
	"strings"
)

func matchReplacement(s string, sub string, mappings [][]byte) bool {
    
}

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var s string
	var sub string
	var mappings [][]byte

	if err := json.Unmarshal([]byte(inputValues[0]), &s); err != nil {
		log.Fatal(err)
	}
	if err := json.Unmarshal([]byte(inputValues[1]), &sub); err != nil {
		log.Fatal(err)
	}
	var mappingsStr [][]string
	if err := json.Unmarshal([]byte(inputValues[2]), &mappingsStr); err != nil {
		log.Fatal(err)
	}
	mappings = make([][]byte, len(mappingsStr))
	for i := 0; i < len(mappings); i++ {
		mappings[i] = make([]byte, len(mappingsStr[i]))
		for j := 0; j < len(mappings[i]); j++ {
			mappings[i][j] = mappingsStr[i][j][0]
		}
	}

	return matchReplacement(s, sub, mappings)
}

func byteArrToStrArr(arr [][]byte) []string {
	ans := make([]string, len(arr))
	for i, b := range arr {
		ans[i] = string(b)
	}
	return ans
}
