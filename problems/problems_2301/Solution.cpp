//go:build ignore
#include "cpp/common/Solution.h"


using namespace std;
using json = nlohmann::json;

class Solution {
public:
    bool matchReplacement(string s, string sub, vector<vector<char>>& mappings) {
        
    }
};

json leetcode::qubh::Solve(string input_json_values) {
	vector<string> inputArray;
	size_t pos = input_json_values.find('\n');
	while (pos != string::npos) {
		inputArray.push_back(input_json_values.substr(0, pos));
		input_json_values = input_json_values.substr(pos + 1);
		pos = input_json_values.find('\n');
	}
	inputArray.push_back(input_json_values);

	Solution solution;
	string s = json::parse(inputArray.at(0));
	string sub = json::parse(inputArray.at(1));
	vector<vector<string>> mappings_str = json::parse(inputArray.at(2));
	auto mappings = vector<vector<char>>(mappings_str.size(), vector<char>(mappings_str[0].size()));
	for (size_t i = 0; i < mappings.size(); ++i) {
		for (size_t j = 0; j < mappings[i].size(); ++j) {
			mappings[i][j] = mappings_str[i][j][0];
		}
	}
	return solution.matchReplacement(s, sub, mappings);
}
