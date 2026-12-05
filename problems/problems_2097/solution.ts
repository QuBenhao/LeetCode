function validArrangement(pairs: number[][]): number[][] {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const pairs: number[][] = JSON.parse(inputValues[0]);
	return validArrangement(pairs);
}
