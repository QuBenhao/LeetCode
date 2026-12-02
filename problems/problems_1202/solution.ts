function smallestStringWithSwaps(s: string, pairs: number[][]): string {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const s: string = JSON.parse(inputValues[0]);
	const pairs: number[][] = JSON.parse(inputValues[1]);
	return smallestStringWithSwaps(s, pairs);
}
