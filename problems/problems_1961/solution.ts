function isPrefixString(s: string, words: string[]): boolean {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const s: string = JSON.parse(inputValues[0]);
	const words: string[] = JSON.parse(inputValues[1]);
	return isPrefixString(s, words);
}
