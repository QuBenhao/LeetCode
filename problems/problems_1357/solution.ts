class Cashier {
    constructor(n: number, discount: number, products: number[], prices: number[]) {
        
    }

    getBill(product: number[], amount: number[]): number {
        
    }
}

/**
 * Your Cashier object will be instantiated and called as such:
 * var obj = new Cashier(n, discount, products, prices)
 * var param_1 = obj.getBill(product,amount)
 */

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const operators: string[] = JSON.parse(inputValues[0]);
	const opValues: any[][] = JSON.parse(inputValues[1]);
	const ans: any[] = [null];
	const obj: Cashier = new Cashier(opValues[0][0], opValues[0][1], opValues[0][2], opValues[0][3]);
	for (let i: number = 1; i < operators.length; i++) {
		if (operators[i] == "getBill") {
			ans.push(obj.getBill(opValues[i][0], opValues[i][1]));
			continue;
		}
		ans.push(null);
	}
	return ans;
}
