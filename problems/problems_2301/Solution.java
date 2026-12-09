package problems.problems_2301;

import com.alibaba.fastjson.JSON;
import java.util.*;
import qubhjava.BaseSolution;


public class Solution extends BaseSolution {
    public boolean matchReplacement(String s, String sub, char[][] mappings) {
        
    }

    @Override
    public Object solve(String[] inputJsonValues) {
        String s = jsonStringToString(inputJsonValues[0]);
		String sub = jsonStringToString(inputJsonValues[1]);
		char[][] mappings = jsonArrayToChar2DArray(inputJsonValues[2]);
        return JSON.toJSON(matchReplacement(s, sub, mappings));
    }
}
