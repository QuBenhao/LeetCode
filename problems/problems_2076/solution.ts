function friendRequests(n: number, restrictions: number[][], requests: number[][]): boolean[] {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const n: number = JSON.parse(inputValues[0]);
	const restrictions: number[][] = JSON.parse(inputValues[1]);
	const requests: number[][] = JSON.parse(inputValues[2]);
	return friendRequests(n, restrictions, requests);
}
