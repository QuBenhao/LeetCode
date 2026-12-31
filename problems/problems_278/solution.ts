/**
 * The knows API is defined in the parent class Relation.
 * isBadVersion(version: number): boolean {
 *     ...
 * };
 */

var solution = function(isBadVersion: any) {

    return function(n: number): number {
        
    };
};

export function Solve(inputJsonElement: string): any {
	const inputValues: string[] = inputJsonElement.split("\n");
	const operators: string[] = JSON.parse(inputValues[0]);
	const opValues: any[][] = JSON.parse(inputValues[1]);
	const ans: any[] = [null];
	for (let i: number = 1; i < operators.length; i++) {
		if (operators[i] == "return function") {
			ans.push(obj.return function(opValues[i][0]));
			continue;
		}
		ans.push(null);
	}
	return ans;
}
