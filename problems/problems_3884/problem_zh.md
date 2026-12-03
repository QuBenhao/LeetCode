# 3884. 双端字符匹配 [难度分: 1161.11]

<p>给你一个长度为 <code>n</code> 的字符串 <code>s</code>，其中只包含小写英文字母。</p>

<p>返回最小的下标 <code>i</code>，使得 <code>s[i] == s[n - i - 1]</code>。</p>

<p>如果不存在这样的下标，返回 <code>-1</code>。</p>

<p>&nbsp;</p>

<p><strong class="example">示例 1：</strong></p>

<div class="example-block">
<p><strong>输入：</strong> <span class="example-io">s = "abcacbd"</span></p>

<p><strong>输出：</strong> <span class="example-io">1</span></p>

<p><strong>解释：</strong></p>

<p>在下标 <code>i = 1</code> 处，<code>s[1]</code> 和 <code>s[5]</code> 的值均为 <code>'b'</code>。</p>

<p>没有更小的下标满足条件，因此答案是 1。</p>
</div>

<p><strong class="example">示例 2：</strong></p>

<div class="example-block">
<p><strong>输入：</strong> <span class="example-io">s = "abc"</span></p>

<p><strong>输出：</strong> <span class="example-io">1</span></p>

<p><strong>解释：</strong></p>

<p>在下标 <code>i = 1</code> 处，左右对应位置重合，因此字符均为 <code>'b'</code>。</p>

<p>没有更小的下标满足条件，因此答案是 1。</p>
</div>

<p><strong class="example">示例 3：</strong></p>

<div class="example-block">
<p><strong>输入：</strong> <span class="example-io">s = "abcdab"</span></p>

<p><strong>输出：</strong> <span class="example-io">-1</span></p>

<p><strong>解释：</strong></p>

<p>对于每个下标 <code>i</code>，位置 <code>i</code> 和 <code>n - i - 1</code> 的字符均不相同。</p>

<p>因此，不存在有效下标，答案是 <code>-1</code>。</p>
</div>

<p>&nbsp;</p>

<p><strong>提示：</strong></p>

<ul>
	<li><code>1 &lt;= n == s.length &lt;= 100</code></li>
	<li><code>s</code> 仅包含小写英文字母。</li>
</ul>
