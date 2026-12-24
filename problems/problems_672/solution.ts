function flipLights(n: number, presses: number): number {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const n: number = JSON.parse(inputValues[0]);
	const presses: number = JSON.parse(inputValues[1]);
	return flipLights(n, presses);
}
