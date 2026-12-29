package problems.problems_2053;

import com.alibaba.fastjson.JSON;
import java.util.*;
import qubhjava.BaseSolution;


public class Solution extends BaseSolution {
    public String kthDistinct(String[] arr, int k) {
        
    }

    @Override
    public Object solve(String[] inputJsonValues) {
        String[] arr = jsonArrayToStringArray(inputJsonValues[0]);
		int k = Integer.parseInt(inputJsonValues[1]);
        return JSON.toJSON(kthDistinct(arr, k));
    }
}
