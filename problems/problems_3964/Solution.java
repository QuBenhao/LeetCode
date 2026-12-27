package problems.problems_3964;

import com.alibaba.fastjson.JSON;
import java.util.*;
import qubhjava.BaseSolution;


public class Solution extends BaseSolution {
    public int minLights(int[] lights) {
        
    }

    @Override
    public Object solve(String[] inputJsonValues) {
        int[] lights = jsonArrayToIntArray(inputJsonValues[0]);
        return JSON.toJSON(minLights(lights));
    }
}
