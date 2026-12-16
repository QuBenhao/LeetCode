# 3738. 替换至多一个元素后最长非递减子数组 [难度分: 1811.02]

<p>给你一个整数数组 <code>nums</code>。</p>


<p>你被允许&nbsp;<strong>最多&nbsp;</strong>将数组中的一个元素替换为任何其他整数值。</p>

<p>返回在执行至多一次替换后，可以获得的&nbsp;<strong>最长非递减子数组&nbsp;</strong>的长度。</p>

<p><strong>子数组&nbsp;</strong>是数组中的一段连续的元素序列。</p>

<p>如果数组中的每个元素都大于或等于其前一个元素（如果存在），则称该数组为&nbsp;<strong>非递减&nbsp;</strong>的。</p>

<p>&nbsp;</p>

<p><strong class="example">示例 1:</strong></p>

<div class="example-block">
<p><strong>输入:</strong> <span class="example-io">nums = [1,2,3,1,2]</span></p>

<p><strong>输出:</strong> <span class="example-io">4</span></p>

<p><strong>解释:</strong></p>

<p>将 <code>nums[3] = 1</code> 替换为 3 得到数组 [1, 2, 3, 3, 2]。</p>

<p>最长非递减子数组是 [1, 2, 3, 3]，其长度为 4。</p>
</div>

<p><strong class="example">示例 2:</strong></p>

<div class="example-block">
<p><strong>输入:</strong> <span class="example-io">nums = [2,2,2,2,2]</span></p>

<p><strong>输出:</strong> <span class="example-io">5</span></p>

<p><strong>解释:</strong></p>

<p><code>nums</code> 中的所有元素都相等，因此它本身已是非递减的，整个 <code>nums</code> 构成一个长度为 5 的子数组。</p>
</div>

<p>&nbsp;</p>

<p><strong>提示:</strong></p>

<ul>
	<li><code>1 &lt;= nums.length &lt;= 10<sup>5</sup></code></li>
	<li><code>-10<sup>9</sup> &lt;= nums[i] &lt;= 10<sup>9</sup></code></li>
</ul>
