function matchReplacement(s: string, sub: string, mappings: string[][]): boolean {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const s: string = JSON.parse(inputValues[0]);
	const sub: string = JSON.parse(inputValues[1]);
	const mappings: string[][] = JSON.parse(inputValues[2]);
	return matchReplacement(s, sub, mappings);
}
