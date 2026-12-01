package problems.problems_1201;

import com.alibaba.fastjson.JSON;
import java.util.*;
import qubhjava.BaseSolution;


public class Solution extends BaseSolution {
    public int nthUglyNumber(int n, int a, int b, int c) {
        
    }

    @Override
    public Object solve(String[] inputJsonValues) {
        int n = Integer.parseInt(inputJsonValues[0]);
		int a = Integer.parseInt(inputJsonValues[1]);
		int b = Integer.parseInt(inputJsonValues[2]);
		int c = Integer.parseInt(inputJsonValues[3]);
        return JSON.toJSON(nthUglyNumber(n, a, b, c));
    }
}
