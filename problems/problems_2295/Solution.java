package problems.problems_2295;

import com.alibaba.fastjson.JSON;
import java.util.*;
import qubhjava.BaseSolution;


public class Solution extends BaseSolution {
    public int[] arrayChange(int[] nums, int[][] operations) {
        
    }

    @Override
    public Object solve(String[] inputJsonValues) {
        int[] nums = jsonArrayToIntArray(inputJsonValues[0]);
		int[][] operations = jsonArrayToInt2DArray(inputJsonValues[1]);
        return JSON.toJSON(arrayChange(nums, operations));
    }
}
