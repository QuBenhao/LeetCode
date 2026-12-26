use serde_json::{json, Value};

pub struct Solution;

impl Solution {
    pub fn traffic_signal(timer: i32) -> String {
        
    }
}

#[cfg(feature = "solution_3894")]
pub fn solve(input_string: String) -> Value {
	let input_values: Vec<String> = input_string.split('\n').map(|x| x.to_string()).collect();
	let timer: i32 = serde_json::from_str(&input_values[0]).expect("Failed to parse input");
	json!(Solution::traffic_signal(timer))
}
