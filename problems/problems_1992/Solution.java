package problems.problems_1992;

import com.alibaba.fastjson.JSON;
import java.util.*;
import qubhjava.BaseSolution;


public class Solution extends BaseSolution {
    public int[][] findFarmland(int[][] land) {
        
    }

    @Override
    public Object solve(String[] inputJsonValues) {
        int[][] land = jsonArrayToInt2DArray(inputJsonValues[0]);
        return JSON.toJSON(findFarmland(land));
    }
}
