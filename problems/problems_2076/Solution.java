package problems.problems_2076;

import com.alibaba.fastjson.JSON;
import java.util.*;
import qubhjava.BaseSolution;


public class Solution extends BaseSolution {
    public boolean[] friendRequests(int n, int[][] restrictions, int[][] requests) {
        
    }

    @Override
    public Object solve(String[] inputJsonValues) {
        int n = Integer.parseInt(inputJsonValues[0]);
		int[][] restrictions = jsonArrayToInt2DArray(inputJsonValues[1]);
		int[][] requests = jsonArrayToInt2DArray(inputJsonValues[2]);
        return JSON.toJSON(friendRequests(n, restrictions, requests));
    }
}
