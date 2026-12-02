package problems.problems_1202;

import com.alibaba.fastjson.JSON;
import java.util.*;
import qubhjava.BaseSolution;


public class Solution extends BaseSolution {
    public String smallestStringWithSwaps(String s, List<List<Integer>> pairs) {
        
    }

    @Override
    public Object solve(String[] inputJsonValues) {
        String s = jsonStringToString(inputJsonValues[0]);
		List<List<Integer>> pairs = jsonArrayTo2DIntList(inputJsonValues[1]);
        return JSON.toJSON(smallestStringWithSwaps(s, pairs));
    }
}
