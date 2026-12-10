function arrayChange(nums: number[], operations: number[][]): number[] {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const nums: number[] = JSON.parse(inputValues[0]);
	const operations: number[][] = JSON.parse(inputValues[1]);
	return arrayChange(nums, operations);
}
