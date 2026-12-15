function findFarmland(land: number[][]): number[][] {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const land: number[][] = JSON.parse(inputValues[0]);
	return findFarmland(land);
}
