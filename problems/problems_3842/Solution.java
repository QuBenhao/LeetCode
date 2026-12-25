package problems.problems_3842;

import com.alibaba.fastjson.JSON;
import java.util.*;
import qubhjava.BaseSolution;


public class Solution extends BaseSolution {
    public List<Integer> toggleLightBulbs(List<Integer> bulbs) {
        
    }

    @Override
    public Object solve(String[] inputJsonValues) {
        List<Integer> bulbs = jsonArrayToIntList(inputJsonValues[0]);
        return JSON.toJSON(toggleLightBulbs(bulbs));
    }
}
