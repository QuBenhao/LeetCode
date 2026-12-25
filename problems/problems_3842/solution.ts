function toggleLightBulbs(bulbs: number[]): number[] {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const bulbs: number[] = JSON.parse(inputValues[0]);
	return toggleLightBulbs(bulbs);
}
