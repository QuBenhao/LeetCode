# LeetCode

本地调试 LeetCode、自动生成每日题目、直接提交解决方案等更多功能！

**Benhao 的 LeetCode 算法题解**

# 目录

- [快速开始](#快速开始)
- [Cookie 自动更新工具](#cookie-自动更新工具)
- [ICPC 竞赛教练](#icpc-竞赛教练)
- [Interview](interview.md)
    * [模板](algorithm_templates/templates.md)
- [支持的语言](#支持的语言)
    * [Python3](#python3)
    * [Golang](#golang)
    * [Java](#java)
    * [Cpp](#cpp)
    * [TypeScript](#typescript)
    * [Rust](#rust)
- [演示](#演示)
    * [本地](#本地)
    * [GitHub](#github)
    * [演示项目](#演示项目)
- [题目目录](problems/)

# 快速开始

克隆仓库后，添加 .env 文件来指定题目和解决方案的位置（本地）。
对于远程 GitHub Action，需要添加 `COOKIE`（LeetCode cookie）、`PUSH_KEY`（PushDeer 通知）、`PROBLEM_FOLDER`（题目存放位置）、`LEETCODE_USER`（LeetCode 个人主页 uri）、`LOG_LEVEL`（日志级别）。

**注意：** 如果需要使用 python3 以外的语言，在 .env 中添加 `LANGUAGES="python3,golang"` 等

.env 文件示例：

```text
PROBLEM_FOLDER="problems"
PUSH_KEY="***[PushDeer 的 key]"
COOKIE="***[LeetCode graphql 的 cookie]"
LANGUAGES="python3,golang,java,cpp,typescript,rust"
LEETCODE_USER="himymben"
LOG_LEVEL="info"
PYTHONPATH=.
```

### 自动链接相似题目

当两道题目解法相同但数据范围不同时（例如 `n <= 100` vs `n <= 10^5`），可以启用自动链接功能避免重复代码：

```text
AUTO_LINK_SIMILAR="true"  # 设置为 "true" 启用（默认关闭）
```

启用后，系统会通过比较以下内容检测相似题目：
- 题目描述（归一化处理）
- 方法签名（方法名、参数、返回类型）
- 标题相似度

如果发现相似题目，只创建 `link.json` 而不创建解答文件：

```json
{
  "link_to": "3740",
  "link_folder": "problems",
  "reason": "Auto-detected: description matches, method_name matches, signature matches, different constraints"
}
```

对于 GitHub Actions，在仓库设置中添加 `AUTO_LINK_SIMILAR` secret 并设为 `true`。

需要 Python 3.14 或更高版本。在 `.venv/` 创建虚拟环境（或用 `make PYTHON=<python>` 覆盖）；Makefile 优先使用 `.venv/bin/python`，然后回退到 PATH 中的 `python3`，最后回退到 `python`：

```shell
python3 -m venv .venv
make install-dev   # .venv/bin/python -m pip install -r python/requirements.txt -r python/requirements-dev.txt
```

LeetCode 工具集：

```shell
python python/scripts/leetcode.py
```

使用示例：
```text
Setting up the environment...
Please select the configuration [0-1, default: 0]:
0. Load default config from .env
1. Custom config
1
Select multiple languages you want to use, separated by comma [0-5, default: 0]:
0. python3
1. java
2. golang
3. cpp
4. typescript
5. rust
0,2
Languages selected: python3, golang
```

# Cookie 自动更新工具

自动从浏览器获取 LeetCode CN Cookie，支持更新 GitHub Secrets 或本地 .env 文件。

## 使用方法

如果交互工具在浏览器已登录时仍提示未找到 Cookie，请在自己的终端中，使用运行工具的同一 Python 环境执行：

```bash
python python/scripts/leetcode.py --cookie-diagnostics
```

诊断会区分存储不存在、存储为空、权限不足、数据库读取失败和解密失败。
它不会加载 `.env`、更新配置、发送认证请求或显示 Cookie 值及账号。
自动检测仅支持 `leetcode.cn`；本地有效期检查通过不代表服务端登录状态已验证。
macOS 保护的浏览器目录此前可能被误报为不存在，因为目录通配搜索会吞掉访问错误。
如果诊断提示系统拒绝访问，请在「系统设置 → 隐私与安全」中检查运行脚本的终端应用权限，
然后完全退出并重新打开终端。「完全磁盘访问」会授予对其他应用数据的广泛访问权限，
仅为你信任的终端开启。参见 [Apple 隐私设置说明](https://support.apple.com/guide/mac-help/mchl211c911f/mac)。

```bash
# 只更新 GitHub Secrets
python python/scripts/leetcode_cookie_updater.py --repo QuBenhao/LeetCode

# 只更新本地 .env
python python/scripts/leetcode_cookie_updater.py --env .env

# 同时更新
python python/scripts/leetcode_cookie_updater.py --repo QuBenhao/LeetCode --env .env

# 开启 debug 日志
python python/scripts/leetcode_cookie_updater.py --repo QuBenhao/LeetCode --log-level DEBUG

# 指定 GitHub Token
python python/scripts/leetcode_cookie_updater.py --repo QuBenhao/LeetCode --github-token ghp_xxx
```

## 参数说明

| 参数 | 说明 |
|------|------|
| `--repo REPO` | GitHub 仓库名 (如 QuBenhao/LeetCode)，不指定则不更新 GitHub |
| `--env PATH` | 本地 .env 文件路径，不指定则不更新本地文件 |
| `--log-level LEVEL` | 日志级别: DEBUG, INFO, WARNING, ERROR (默认: INFO) |
| `--github-token TOKEN` | GitHub Token (也可通过环境变量 GITHUB_TOKEN 设置) |

## GitHub Token 权限

如果要更新 GitHub Secrets，需要创建具有以下权限的 Token：
- `repo` (完整仓库访问)
- `workflow` (更新 GitHub Actions)
- `secret` (更新GitHub仓库的Secret)

创建步骤：
1. 访问 https://github.com/settings/tokens
2. 点击 "Generate new token (classic)"
3. 勾选 `repo` 和 `workflow` 和 `secret` 权限
4. 生成并保存 Token

## 定时任务

可以通过 crontab 设置定时任务自动更新 Cookie：

```bash
# 每天凌晨 2 点更新
0 2 * * * GITHUB_TOKEN="ghp_xxx" python /path/to/leetcode_cookie_updater.py --repo QuBenhao/LeetCode >> /tmp/leetcode_cookie.log 2>&1
```

## 支持的浏览器

- Chrome
- Edge
- Firefox
- Chromium

# ICPC 竞赛教练

`python3 -m coach` 是一个开源的 ICPC 风格竞赛教练，内置本地 ACM 评测机。
它只依赖 Python 3 标准库：无第三方依赖、无需 API Key、不联网。

## 跨工具、零 API Key

教练协议面向 AI 编程助手编写，在 Claude Code、Codex、Forge、Cursor 或任何其他
Agent 中读法一致：

- `AGENTS.md` 与 `CLAUDE.md`：每个 Agent 都会加载的仓库级教练规则。
- `skills/contest-coach/SKILL.md`：与工具无关的协议（模拟赛、专项训练、提示、复盘）。
- `.claude/commands/coach-*.md`：同一协议的 Claude Code 斜杠命令形式
  （`/coach:diagnose`、`/coach:drill`、`/coach:mock`、`/coach:hint`、`/coach:postmortem`）。

Agent 扮演教练，`python3 -m coach` 扮演评测机。每个评测结果、提示和罚时都来自
命令行工具，并追加写入本地账本，因此一场比赛的成绩来自数字而非印象。

## 通用合成题目目录结构

无论是内置题目还是由教练编写的题目，都采用同一套目录结构：

```text
<problem>/
├── statement.md      # 选手阅读的题面
├── samples/
│   ├── 1.in
│   └── 1.ans
├── main.py           # 选手的解答（stdin -> stdout）
└── _coach/           # 仅教练可见，选手不要打开
    ├── gen.py        # 带随机种子的测试数据生成器
    ├── oracle.py     # 暴力参考答案
    ├── sol.py        # 题目预期的快速解法
    ├── hints.json    # 三档最少剧透的提示
    └── meta.json     # 知识点标签，题目通过后才公开
```

## 两阶段本地 ACM 评测

- `python3 -m coach test --problem <folder>`：用样例运行 `main.py`。通过记为
  `SAMPLE_AC`，罚时为 `0`：这只是进展，不算通过。
- `python3 -m coach stress --problem <folder>`：用带种子的生成器生成数据，将 `main.py`
  与隐藏的 oracle 对拍。它的评测结果才是最终结果：`AC` 表示题目通过。失败时给出
  `WA`、`TLE`、`RE` 或 `MLE`，打印最小反例的**输入**（绝不输出期望答案），并记 ICPC
  罚时 `+20 min`。

## 渐进式提示与备战分析

`python3 -m coach hint <problem>` 每次请求给出一档提示并记录：第 1 档是关于不变量的
提问（`0 min`），第 2 档是一个结构关键词（`+5 min`），第 3 档是针对你代码的最小
改动（`+5 min`）。用 `--tier N` 重看已给出的提示不罚时。

```shell
python3 -m coach init-contest diagnostic --pack   # 基于内置题目的 90 分钟模拟赛
python3 -m coach drill                             # 单题限时训练，由账本推荐
python3 -m coach status                            # 计时、每道题的进度与罚时
python3 -m coach report                            # Markdown 备战报告与下一次训练建议
```

`coach status` 与 `coach report` 将账本换算为备战分数：按 14 天半衰期衰减的知识点
掌握度、罚时比例、首次 AC 用时、Python ACM 常见陷阱统计，以及下一次推荐训练。

# 支持的语言

## Python3

查看 [Python3 README](python/README.md)

## Golang

查看 [Golang README](golang/README.md)

## Java

查看 [Java README](qubhjava/README.md)

## Cpp

查看 [Cpp README](cpp/README.md)

## Typescript

查看 [TypeScript README](typescript/README.md)

## Rust

查看 [Rust README](rust/README.md)

# 演示

Fork 你自己的仓库：
![fork.png](docs/fork.png)

克隆你 fork 的仓库

**注意：创建你自己的分支并设为默认分支，保留 master 分支！**

## 本地

打开代码项目并安装所需的语言环境。

运行语言测试来验证环境，例如：
![mvn_test.png](docs/mvn_test.png)
如果遇到错误，请联系作者。

从 LeetCode 获取 cookie（每月更新）：
![cookie.png](docs/cookie.png)

创建你自己的 .env 文件（注意：最好使用与作者不同的题目文件夹，会有很多冲突）：

```
PROBLEM_FOLDER=demo
COOKIE="***[LeetCode graphql 的 cookie]"
LANGUAGES="golang,java"
```

根据你的 .env 创建 'demo' 文件夹

运行脚本获取题目、运行测试并提交你的解决方案。

如果遇到如下问题，
![get_problem.png](docs/get_problem.png)
它会添加题目并修改你使用语言的测试文件：
![new_problem.png](docs/new_problem.png)
![changed_golang.png](docs/changed_golang.png)

在 VsCode 中，
在 `.vscode` 下添加 launch.json

```json5
{
  // 使用 IntelliSense 了解相关属性。
  // 悬停以查看现有属性的描述。
  // 欲了解更多信息，请访问: https://go.microsoft.com/fwlink/?linkid=830387
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Typescript Test",
      "type": "node",
      "request": "launch",
      "preLaunchTask": "typescript-test",
    },
    {
      "name": "Typescript Tests",
      "type": "node",
      "request": "launch",
      "preLaunchTask": "typescript-tests",
    },
    {
      "name": "Python Test",
      "type": "node",
      "request": "launch",
      "preLaunchTask": "python-test",
    },
    {
      "name": "Python Tests",
      "type": "node",
      "request": "launch",
      "preLaunchTask": "python-tests",
    },
    {
      "name": "Golang Test",
      "type": "node",
      "request": "launch",
      "preLaunchTask": "golang-test",
    },
    {
      "name": "Golang Tests",
      "type": "node",
      "request": "launch",
      "preLaunchTask": "golang-tests",
    },
    {
      "name": "C++ Test",
      "type": "node",
      "request": "launch",
      "preLaunchTask": "cpp-test",
    },
    {
      "name": "C++ Tests",
      "type": "node",
      "request": "launch",
      "preLaunchTask": "cpp-tests",
    },
    {
      "name": "Java Test",
      "type": "node",
      "request": "launch",
      "preLaunchTask": "java-test",
    },
    {
      "name": "Java Tests",
      "type": "node",
      "request": "launch",
      "preLaunchTask": "java-tests",
    },
    {
      "name": "Rust Test",
      "type": "node",
      "request": "launch",
      "preLaunchTask": "rust-test",
    },
    {
      "name": "Rust Tests",
      "type": "node",
      "request": "launch",
      "preLaunchTask": "rust-tests",
    }
  ]
}
```

在 `.vscode` 下添加 tasks.json

```json5
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "typescript-test",
      "command": "npm",
      "args": [
        "test",
        "--alwaysStric",
        "--strictBindCallApply",
        "--strictFunctionTypes",
        "--target",
        "ES2022",
        "typescript/test.ts"
      ],
      "type": "shell"
    },
    {
      "label": "typescript-tests",
      "command": "npm",
      "args": [
        "test",
        "--alwaysStric",
        "--strictBindCallApply",
        "--strictFunctionTypes",
        "--target",
        "ES2022",
        "typescript/problems.test.ts"
      ],
      "type": "shell"
    },
    {
      "label": "python-test",
      "command": "python",
      "args": [
        "python/test.py"
      ],
      "type": "shell"
    },
    {
      "label": "python-tests",
      "command": "python",
      "args": [
        "python/tests.py"
      ],
      "type": "shell"
    },
    {
      "label": "golang-test",
      "command": "go",
      "args": [
        "test",
        "-tags=goexperiment.jsonv2",
        "golang/solution_test.go",
        "golang/test_basic.go",
        "-test.timeout",
        "3s",
        "-v"
      ],
      "type": "shell"
    },
    {
      "label": "golang-tests",
      "command": "go",
      "args": [
        "test",
        "-tags=goexperiment.jsonv2",
        "golang/problems_test.go",
        "golang/test_basic.go",
        "-test.timeout",
        "10s",
        "-v"
      ],
      "type": "shell"
    },
    {
      "label": "cpp-test",
      "type": "shell",
      "command": "sh",
      "args": [
        "-c",
        "bazel fetch --force daily && bazel test --cxxopt=-std=c++23 --cxxopt=-O2 --cxxopt=-fsanitize=address --linkopt=-fsanitize=address --test_timeout=3 --test_output=all //:daily_test"
      ]
    },
    {
      "label": "cpp-tests",
      "type": "shell",
      "command": "sh",
      "args": [
        "-c",
        "bazel fetch --force daily && bazel test --cxxopt=-std=c++23 --cxxopt=-O2 --cxxopt=-fsanitize=address --linkopt=-fsanitize=address --test_timeout=10 --test_output=all $(bazel query \"filter(\\\"plan_*\\\", kind(cc_test, //...))\")"
      ]
    },
    {
      "label": "java-test",
      "command": "mvn",
      "args": [
        "test",
        "-Dtest=\"qubhjava.test.TestMain\""
      ],
      "type": "shell"
    },
    {
      "label": "java-tests",
      "command": "mvn",
      "args": [
        "test",
        "-Dtest=\"qubhjava.test.ProblemsTest\""
      ],
      "type": "shell"
    },
    {
      "label": "rust-test",
      "command": "cargo",
      "args": [
        "test",
        "--test",
        "solution_test"
      ],
      "type": "shell"
    },
    {
      "label": "rust-tests",
      "command": "cargo",
      "args": [
        "test",
        "--test",
        "solutions_test"
      ],
      "type": "shell"
    }
  ]
}
```

## GitHub

配置 [GitHub Action Secrets](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens#creating-a-personal-access-token-classic)
用于每日自动脚本。{SECRETS: TOKEN}
![github_settings.png](docs/github_settings.png)

添加与 .env 类似的值，例如：
![cookie_key.png](docs/cookie_key.png)

**注意：**
为 [actions](.github/workflows/) 添加 PROBLEM_FOLDER 才能正常工作。

### 根据需要启用以下 GitHub Actions：
1. [Daily Problems](.github/workflows/daily.yml)
2. [Submits Check](.github/workflows/daily_check.yml)
3. [Sync](.github/workflows/sync.yml)

**注意：**
除非你知道自己在做什么，否则不要启用 [Semantic Release](.github/workflows/release.yml)。

## 演示项目

1. [Benhao Demo](https://github.com/BenhaoQu/LeetCode/tree/demo_master) (Python3)
2. [SilentSliver Demo](https://github.com/SilentSliver/LeetCode/) (Java)
3. [LazyKindMan Demo](https://github.com/lazyKindMan/LeetCode) (Golang)
