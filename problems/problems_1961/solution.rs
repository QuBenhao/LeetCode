use serde_json::{json, Value};

pub struct Solution;

impl Solution {
    pub fn is_prefix_string(s: String, words: Vec<String>) -> bool {
        
    }
}

#[cfg(feature = "solution_1961")]
pub fn solve(input_string: String) -> Value {
	let input_values: Vec<String> = input_string.split('\n').map(|x| x.to_string()).collect();
	let s: String = serde_json::from_str(&input_values[0]).expect("Failed to parse input");
	let words: Vec<String> = serde_json::from_str(&input_values[1]).expect("Failed to parse input");
	json!(Solution::is_prefix_string(s, words))
}
