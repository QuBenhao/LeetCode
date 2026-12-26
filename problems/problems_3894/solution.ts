function trafficSignal(timer: number): string {
    
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const timer: number = JSON.parse(inputValues[0]);
	return trafficSignal(timer);
}
