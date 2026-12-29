function maxProfit(n: number, edges: number[][], score: number[]): number {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const n: number = JSON.parse(inputValues[0]);
	const edges: number[][] = JSON.parse(inputValues[1]);
	const score: number[] = JSON.parse(inputValues[2]);
	return maxProfit(n, edges, score);
}
