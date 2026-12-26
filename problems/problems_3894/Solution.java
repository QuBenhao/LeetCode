package problems.problems_3894;

import com.alibaba.fastjson.JSON;
import java.util.*;
import qubhjava.BaseSolution;


public class Solution extends BaseSolution {
    public String trafficSignal(int timer) {
        
    }

    @Override
    public Object solve(String[] inputJsonValues) {
        int timer = Integer.parseInt(inputJsonValues[0]);
        return JSON.toJSON(trafficSignal(timer));
    }
}
