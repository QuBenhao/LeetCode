package problem1357

import (
	"encoding/json"
	"log"
	"strings"
)

type Cashier struct {
    
}


func Constructor(n int, discount int, products []int, prices []int) Cashier {
    
}


func (this *Cashier) GetBill(product []int, amount []int) float64 {
    
}


/**
 * Your Cashier object will be instantiated and called as such:
 * obj := Constructor(n, discount, products, prices);
 * param_1 := obj.GetBill(product,amount);
 */

func Solve(inputJsonValues string) any {
	inputValues := strings.Split(inputJsonValues, "\n")
	var operators []string
	var opValues [][]any
	var ans []any
	if err := json.Unmarshal([]byte(inputValues[0]), &operators); err != nil {
		log.Println(err)
		return nil
	}
	if err := json.Unmarshal([]byte(inputValues[1]), &opValues); err != nil {
		log.Println(err)
		return nil
	}
	var productsArr []int
	if v, ok := opValues[0][2].([]int); ok {
		productsArr = v
	} else {
		for _, vi := range opValues[0][2].([]any) {
			productsArr = append(productsArr, int(vi.(float64)))
		}
	}
	var pricesArr []int
	if v, ok := opValues[0][3].([]int); ok {
		pricesArr = v
	} else {
		for _, vi := range opValues[0][3].([]any) {
			pricesArr = append(pricesArr, int(vi.(float64)))
		}
	}
	obj := Constructor(int(opValues[0][0].(float64)), int(opValues[0][1].(float64)), productsArr, pricesArr)
	ans = append(ans, nil)
	for i := 1; i < len(operators); i++ {
		var res any
		switch operators[i] {
		case "getBill", "GetBill":
			var productArr []int
			if v, ok := opValues[i][0].([]int); ok {
				productArr = v
			} else {
				for _, vi := range opValues[i][0].([]any) {
					productArr = append(productArr, int(vi.(float64)))
				}
			}
			var amountArr []int
			if v, ok := opValues[i][1].([]int); ok {
				amountArr = v
			} else {
				for _, vi := range opValues[i][1].([]any) {
					amountArr = append(amountArr, int(vi.(float64)))
				}
			}
			res = obj.GetBill(productArr, amountArr)
		default:
			res = nil
		}
		ans = append(ans, res)
	}


	return ans
}
