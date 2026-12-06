function minimumBuckets(hamsters: string): number {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const hamsters: string = JSON.parse(inputValues[0]);
	return minimumBuckets(hamsters);
}
