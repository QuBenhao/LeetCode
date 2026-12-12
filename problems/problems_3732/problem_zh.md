# 3732. 一次替换后的三元素最大乘积 [难度分: 1529.06]

<p>给你一个整数数组 <code>nums</code>。</p>


<p>你&nbsp;<strong>必须 </strong>将数组中的&nbsp;<strong>恰好一个&nbsp;</strong>元素替换为范围 <code>[-10<sup>5</sup>, 10<sup>5</sup>]</code>（包含边界）内的&nbsp;<strong>任意&nbsp;</strong>整数。</p>

<p>在进行这一替换操作后，请确定从修改后的数组中选择&nbsp;<strong>任意三个互不相同的下标 </strong>对应的元素所能得到的&nbsp;<strong>最大乘积&nbsp;</strong>。</p>

<p>返回一个整数，表示可以达到的&nbsp;<strong>最大乘积&nbsp;</strong>。</p>

<p>&nbsp;</p>

<p><strong class="example">示例 1：</strong></p>

<div class="example-block">
<p><strong>输入：</strong> <span class="example-io">nums = [-5,7,0]</span></p>

<p><strong>输出：</strong> <span class="example-io">3500000</span></p>

<p><strong>解释：</strong></p>

<p>用 -10<sup>5</sup> 替换 0，可得数组 <code>[-5, 7, -10<sup>5</sup>]</code>，其乘积为 <code>(-5) * 7 * (-10<sup>5</sup>) = 3500000</code>。最大乘积为 3500000。</p>
</div>

<p><strong class="example">示例 2：</strong></p>

<div class="example-block">
<p><strong>输入：</strong> <span class="example-io">nums = [-4,-2,-1,-3]</span></p>

<p><strong>输出：</strong> <span class="example-io">1200000</span></p>

<p><strong>解释：</strong></p>

<p>有两种方法可以达到最大乘积：</p>

<ul>
	<li><code>[-4, -2, -3]</code> → 将 -2 替换为 10<sup>5</sup> → 乘积为 <code>(-4) * 10<sup>5</sup> * (-3) = 1200000</code>。</li>
	<li><code>[-4, -1, -3]</code> → 将 -1 替换为 10<sup>5</sup> → 乘积为 <code>(-4) * 10<sup>5</sup> * (-3) = 1200000</code>。</li>
</ul>
最大乘积为 1200000。</div>

<p><strong>示例 3：</strong></p>

<div class="example-block">
<p><strong>输入：</strong> <span class="example-io">nums = [0,10,0]</span></p>

<p><strong>输出：</strong> <span class="example-io">0</span></p>

<p><strong>解释：</strong></p>

<p>无论将哪个元素替换为另一个整数，数组始终会包含 0。因此，三个元素的乘积始终为 0，最大乘积为 0。</p>
</div>

<p>&nbsp;</p>

<p><strong>提示：</strong></p>

<ul>
	<li><code>3 &lt;= nums.length &lt;= 10<sup>5</sup></code></li>
	<li><code>-10<sup>5</sup> &lt;= nums[i] &lt;= 10<sup>5</sup></code></li>
</ul>
