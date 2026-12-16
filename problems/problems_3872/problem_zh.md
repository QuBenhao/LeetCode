# 3872. 替换最多一个元素后的最长等差子数组 [难度分: 2042.05]

<p>给你一个整数数组 <code>nums</code>。</p>


<p>如果子数组中相邻元素的差值是一个常数，那么这个子数组被称为&nbsp;<strong>等差子数组</strong>。</p>

<p>你可以将 <code>nums</code> 中的<strong>&nbsp;最多 一个</strong>元素替换为任意一个<strong>&nbsp;整数</strong>。然后，从 <code>nums</code> 中选择一个等差子数组。</p>

<p>返回一个整数，该整数表示你可以选择的&nbsp;<strong>最长&nbsp;</strong>等差子数组的长度。</p>

<p><strong>子数组</strong>&nbsp;是数组中一段连续的元素序列。</p>

<p>&nbsp;</p>

<p><strong class="example">示例 1：</strong></p>

<div class="example-block">
<p><strong>输入：</strong> <span class="example-io">nums = [9,7,5,10,1]</span></p>

<p><strong>输出：</strong> <span class="example-io">5</span></p>

<p><strong>解释：</strong></p>

<ul>
	<li>将 <code>nums[3] = 10</code> 替换为 3，数组变为 <code>[9, 7, 5, 3, 1]</code>。</li>
	<li>选择子数组 <code>[<u><strong>9, 7, 5, 3, 1</strong></u>]</code>，它是等差数组，相邻元素的公差为 -2。</li>
</ul>
</div>

<p><strong class="example">示例 2：</strong></p>

<div class="example-block">
<p><strong>输入：</strong> <span class="example-io">nums = [1,2,6,7]</span></p>

<p><strong>输出：</strong> <span class="example-io">3</span></p>

<p><strong>解释：</strong></p>

<ul>
	<li>将 <code>nums[0] = 1</code> 替换为 -2，数组变为 <code>[-2, 2, 6, 7]</code>。</li>
	<li>选择子数组 <code>[<u><strong>-2, 2, 6</strong></u>, 7]</code>，它是等差数组，相邻元素的公差为 4。</li>
</ul>
</div>

<p>&nbsp;</p>

<p><strong>提示：</strong></p>

<ul>
	<li><code>4 &lt;= nums.length &lt;= 10<sup>5</sup></code></li>
	<li><code>1 &lt;= nums[i] &lt;= 10<sup>5</sup></code></li>
</ul>
