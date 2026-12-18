package problems.problems_1961;

import com.alibaba.fastjson.JSON;
import java.util.*;
import qubhjava.BaseSolution;


public class Solution extends BaseSolution {
    public boolean isPrefixString(String s, String[] words) {
        
    }

    @Override
    public Object solve(String[] inputJsonValues) {
        String s = jsonStringToString(inputJsonValues[0]);
		String[] words = jsonArrayToStringArray(inputJsonValues[1]);
        return JSON.toJSON(isPrefixString(s, words));
    }
}
