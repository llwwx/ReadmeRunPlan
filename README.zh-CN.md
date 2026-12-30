[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/ReadmeRunPlan/actions/workflows/ci.yml)

<img src="assets/banner.zh-CN.svg" alt="ReadmeRunPlan · 哪些命令会进入执行计划？" width="100%">

**把 README 标记的命令整理成参数清单，找出未获准的命令前缀，全程不执行命令。**

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

## 一分钟试跑

[样例页面](examples/commands.md) 含教学用的标记示例和两条真实命令。计划只允许 `python -m example`，名称相近的另一模块仍需复核。

在仓库根目录用 Python 3.11 或更高版本运行

```bash
python readmerunplan.py examples/prefixes.json --json
```

[输入](examples/prefixes.json) → [完整报告](examples/prefixes.report.json)，`REVIEW`，退出码 `1`。

<img src="assets/concept.zh-CN.svg" alt="第 10 行的 “two words” 是一个参数。第 11 行的 example_extra 是另一个模块，超出获准范围。" width="100%">

> 复制命令前先核对解析后的参数。第 11 行的模块名前几个字母相同，按字符串开头匹配会误放行。

<details>
<summary>查看 JSON 示例</summary>

输入

```json
{"readme":"commands.md","allowed_programs":["python"],"allowed_prefixes":[["python","-m","example"]]}
```

报告中的 `summary`

```json
{"blocks":1,"planned_commands":1,"violations":1}
```

</details>

## 如何匹配命令与参数

将 `<!-- demo-check -->` 紧贴在顶层 `sh` 或 `bash` 围栏上方。闭合符需使用同一字符，长度不短于起始符。其他围栏内部展示的标记会被忽略。`allowed_programs` 检查程序名，可选的 `allowed_prefixes` 提供非空参数前缀列表。每个前缀从获准程序名开始，按 POSIX 拆词后的完整参数逐项比较。

计划中 `two words` 保持为一个参数，第 11 行触发 `argv_prefix_not_allowed`。前缀规则不约束后续参数，使用前仍应逐项复核。工具不会执行命令，仅识别所述 Markdown 子集。

## 为什么用 ReadmeRunPlan

- 命令使用了未列出的程序。
- 管道改变语义。
- 演示代码块缺少标记。

## 工作原理

读取 Markdown 中由独立一行 `<!-- demo-check -->` 标记的 `sh` 或 `bash` 代码块。按 POSIX 规则把每行拆成参数数组，精确核对程序名和可选的参数前缀。只输出计划，不执行命令。

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python readmerunplan.py examples/clean.json
python -m pip install .
readmerunplan examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
readmerunplan examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="ReadmeRunPlan 终端实录，clean.json 退出码 0，flagged.json 退出码 1" width="100%">

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

```python
import json
from pathlib import Path
from readmerunplan import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["readme"] = "bad.md"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

预期摘要

```json
{
  "blocks": 1,
  "planned_commands": 0,
  "violations": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
readmerunplan examples/clean.json --json > report.json
```

## 输入与输出

`readme` 使用相对路径，`allowed_programs` 列出完整程序名。已标记的顶层代码块使用至少三个反引号或波浪号，每行一条简单命令。不支持续行、命令替换、管道、重定向和变量展开。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `readme` | `good.md` | `bad.md` |
| `allowed_programs` | 数组 (1) | 数组 (1) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `blocks` | `1` | `1` |
| `planned_commands` | `1` | `0` |
| `violations` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
readmerunplan [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

参数清单仅供预览，不执行命令。即使程序已获准，特定参数仍可能产生副作用。工具无法隔离这类风险，也不解析复杂的 Shell 或 Markdown 嵌套结构。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，仅用标准库，版本 0.1.0，0BSD" width="490">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
