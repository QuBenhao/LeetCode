package problems.problems_1357;

import com.alibaba.fastjson.JSON;
import java.util.*;
import qubhjava.BaseSolution;


class Cashier {

    public Cashier(int n, int discount, int[] products, int[] prices) {
        
    }
    
    public double getBill(int[] product, int[] amount) {
        
    }
}

/**
 * Your Cashier object will be instantiated and called as such:
 * Cashier obj = new Cashier(n, discount, products, prices);
 * double param_1 = obj.getBill(product,amount);
 */

public class Solution extends BaseSolution {


    @Override
    public Object solve(String[] inputJsonValues) {
        String[] operators = jsonArrayToStringArray(inputJsonValues[0]);
		String[][] opValues = jsonArrayToString2DArray(inputJsonValues[1]);
		int n = Integer.parseInt(opValues[0][0]);
		int discount = Integer.parseInt(opValues[0][1]);
		int[] products = jsonArrayToIntArray(opValues[0][2]);
		int[] prices = jsonArrayToIntArray(opValues[0][3]);
		Cashier obj = new Cashier(n, discount, products, prices);
		List<Object> ans = new ArrayList<>(operators.length);
		ans.add(null);
		for (int i = 1; i < operators.length; i++) {
			if (operators[i].compareTo("getBill") == 0) {
				int[] product = jsonArrayToIntArray(opValues[i][0]);
				int[] amount = jsonArrayToIntArray(opValues[i][1]);
				ans.add(obj.getBill(product, amount));
				continue;
			}
			ans.add(null);
		}
        return JSON.toJSON(ans);
    }
}
