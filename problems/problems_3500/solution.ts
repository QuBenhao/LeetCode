function minimumCost(nums: number[], cost: number[], k: number): number {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const nums: number[] = JSON.parse(inputValues[0]);
	const cost: number[] = JSON.parse(inputValues[1]);
	const k: number = JSON.parse(inputValues[2]);
	return minimumCost(nums, cost, k);
}
