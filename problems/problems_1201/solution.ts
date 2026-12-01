function nthUglyNumber(n: number, a: number, b: number, c: number): number {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const n: number = JSON.parse(inputValues[0]);
	const a: number = JSON.parse(inputValues[1]);
	const b: number = JSON.parse(inputValues[2]);
	const c: number = JSON.parse(inputValues[3]);
	return nthUglyNumber(n, a, b, c);
}
