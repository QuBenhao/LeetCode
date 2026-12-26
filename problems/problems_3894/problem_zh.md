# 3894. 交通信号灯的颜色 [难度分: 1222.95]

<p>给你一个整数 <code>timer</code>，表示交通信号灯上的剩余时间（以秒为单位）。</p>

<p>信号灯遵循以下规则：</p>

<ul>
	<li>如果 <code>timer == 0</code>，信号灯为 <code>"Green"</code></li>
	<li>如果 <code>timer == 30</code>，信号灯为 <code>"Orange"</code></li>
	<li>如果 <code>30 &lt; timer &lt;= 90</code>，信号灯为 <code>"Red"</code></li>
</ul>

<p>返回信号灯的当前状态。如果均不满足上述条件，返回 <code>"Invalid"</code>。</p>

<p>&nbsp;</p>

<p><strong class="example">示例 1：</strong></p>

<div class="example-block">
<p><strong>输入：</strong> <span class="example-io">timer = 60</span></p>

<p><strong>输出：</strong> <span class="example-io">"Red"</span></p>

<p><strong>解释：</strong></p>

<p>因为 <code>timer = 60</code>，且 <code>30 &lt; timer &lt;= 90</code>，所以答案是 <code>"Red"</code>。</p>
</div>

<p><strong class="example">示例 2：</strong></p>

<div class="example-block">
<p><strong>输入：</strong> <span class="example-io">timer = 5</span></p>

<p><strong>输出：</strong> <span class="example-io">"Invalid"</span></p>

<p><strong>解释：</strong></p>

<p>因为 <code>timer = 5</code>，不满足任何给定的条件，所以答案是 <code>"Invalid"</code>。</p>
</div>

<p>&nbsp;</p>

<p><strong>提示：</strong></p>

<ul>
	<li><code>0 &lt;= timer &lt;= 1000</code></li>
</ul>
