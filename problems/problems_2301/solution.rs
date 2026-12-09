use serde_json::{json, Value};

pub struct Solution;

impl Solution {
    pub fn match_replacement(s: String, sub: String, mappings: Vec<Vec<char>>) -> bool {
        
    }
}

#[cfg(feature = "solution_2301")]
pub fn solve(input_string: String) -> Value {
	let input_values: Vec<String> = input_string.split('\n').map(|x| x.to_string()).collect();
	let s: String = serde_json::from_str(&input_values[0]).expect("Failed to parse input");
	let sub: String = serde_json::from_str(&input_values[1]).expect("Failed to parse input");
	let mappings: Vec<Vec<char>> = serde_json::from_str(&input_values[2]).expect("Failed to parse input");
	json!(Solution::match_replacement(s, sub, mappings))
}
