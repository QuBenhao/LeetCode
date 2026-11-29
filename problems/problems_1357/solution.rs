use serde_json::{json, Value};


struct Cashier {

}


/** 
 * `&self` means the method takes an immutable reference.
 * If you need a mutable reference, change it to `&mut self` instead.
 */
impl Cashier {

    fn new(n: i32, discount: i32, products: Vec<i32>, prices: Vec<i32>) -> Self {
        
    }
    
    fn get_bill(&self, product: Vec<i32>, amount: Vec<i32>) -> f64 {
        
    }
}

/**
 * Your Cashier object will be instantiated and called as such:
 * let obj = Cashier::new(n, discount, products, prices);
 * let ret_1: f64 = obj.get_bill(product, amount);
 */

#[cfg(feature = "solution_1357")]
pub fn solve(input_string: String) -> Value {
	let input_values: Vec<String> = input_string.split('\n').map(|x| x.to_string()).collect();
	let operators: Vec<String> = serde_json::from_str(&input_values[0]).expect("Failed to parse input");
	let op_values: Vec<Vec<Value>> = serde_json::from_str(&input_values[1]).expect("Failed to parse input");
	let n_obj: i32 = serde_json::from_value(op_values[0][0].clone()).expect("Failed to parse input");
	let discount_obj: i32 = serde_json::from_value(op_values[0][1].clone()).expect("Failed to parse input");
	let products_obj: Vec<i32> = serde_json::from_value(op_values[0][2].clone()).expect("Failed to parse input");
	let prices_obj: Vec<i32> = serde_json::from_value(op_values[0][3].clone()).expect("Failed to parse input");
	let mut obj = Cashier::new(n_obj, discount_obj, products_obj, prices_obj);
	let mut ans = vec![None];
	for i in 1..operators.len() {
		match operators[i].as_str() {
			"getBill" => {
				let product: Vec<i32> = serde_json::from_value(op_values[i][0].clone()).expect("Failed to parse input");
				let amount: Vec<i32> = serde_json::from_value(op_values[i][1].clone()).expect("Failed to parse input");
				ans.push(Some(obj.get_bill(product, amount)));
			},
			_ => ans.push(None),
		}
	}
	json!(ans)
}
