# 智能依赖健康管家

给你的项目依赖做个体检。

## 这是什么

一个帮你管理项目依赖的工具。主要功能：

- 给每个依赖打分（0-100分）
- 检测安全漏洞
- 告诉你哪些包可以安全升级
- 找出没用的依赖
- 对比多个项目的依赖版本

## 为什么做这个

上周升级了一个包，结果测试环境炸了。排查半天才发现是版本冲突。

npm audit只告诉你有漏洞，但不告诉你怎么办。Dependabot会自动升级，但经常升级完就出问题。

所以就写了这个工具。

## 安装

复制到TRAE技能目录：

```bash
# Windows
%USERPROFILE%\.trae\skills\dependency-health-manager

# macOS / Linux
~/.trae/skills/dependency-health-manager
```

## 使用

```python
from main import DependencyHealthManager

manager = DependencyHealthManager(".")
report = manager.generate_health_report()
print(report)
```

就这么简单。

## 生成的报告

```markdown
# 依赖健康报告

总体评分: 68/100 (一般)

统计：
- 总依赖数: 52
- 过时依赖: 15 (28.8%)
- 存在漏洞: 3
- 未使用依赖: 5

需要关注的依赖：

express (4.16.4 -> 4.18.2)
- 健康分数: 45/100
- 问题: 版本过时, 存在2个安全漏洞

安全升级建议：
npm install express@4.18.2
npm install lodash@4.17.21

依赖瘦身建议：
npm uninstall moment jquery
```

## 使用场景

### 1. 项目健康检查

每周运行一次：

```python
manager = DependencyHealthManager("./my-project")
report = manager.generate_health_report()
```

### 2. 升级前检查

看看能不能安全升级：

```python
# 会告诉你哪些可以放心升级
# 哪些升级有风险
```

### 3. 依赖瘦身

找出没用的包：

```python
# 检测未使用的依赖
# 建议删除
```

### 4. 跨项目对比

多个项目版本统一：

```python
manager1 = DependencyHealthManager("./project-a")
report = manager1.compare_projects("./project-b")
```

## 支持的语言

| 语言 | 文件 | 状态 |
|------|------|------|
| JavaScript | package.json | 支持 |
| Python | requirements.txt | 支持 |
| Go | go.mod | 支持 |
| Java | pom.xml | 还没做 |

## 工作原理

### 健康评分算法

```python
score = 100

if 过时:
    score -= 20

if 有严重漏洞:
    score -= 30
elif 有高危漏洞:
    score -= 20

if 没被使用:
    score -= 15

if 升级不安全:
    score -= 10
```

### 升级安全性判断

```python
# 主版本号相同 = 安全
# 4.17.0 -> 4.18.0 = 安全
# 4.18.0 -> 5.0.0 = 不安全（可能有breaking changes）

current_major = current.split('.')[0]
latest_major = latest.split('.')[0]
return current_major == latest_major
```

## 项目结构

```
dependency-health-manager/
├── skill.json          # 配置
├── main.py            # 核心代码（650行）
├── README.md          # 本文档
├── examples/demo.py   # 示例
└── tests/test_manager.py  # 测试（26个用例）
```

## 测试

```bash
$ python tests/test_manager.py

Ran 26 tests in 0.087s
OK
```

测试覆盖：
- 依赖文件解析
- 健康分数计算
- 报告生成
- 跨项目对比
- 异常处理

## 目前的限制

说实话，还有些不完善的地方：

1. **漏洞数据是模拟的** - 没有真正接入CVE数据库（需要申请API key）
2. **未使用检测不够准** - 只是简单判断，没有真正扫描代码
3. **只支持3种语言** - Java的pom.xml还没做
4. **没有可视化** - 都是文本报告

但核心功能都能用，日常检查够了。

## 和其他工具的区别

| 工具 | 功能 | 问题 |
|------|------|------|
| npm audit | 检查漏洞 | 只告诉你有问题，不告诉你怎么办 |
| Dependabot | 自动升级 | 经常升级完就出问题 |
| npm outdated | 列出过时的包 | 不告诉你能不能升级 |
| 这个工具 | 综合评估 + 具体建议 | 漏洞数据是模拟的 |

## 实际使用

我自己在用，每周一跑一次，检查项目健康度。

升级依赖前先看看安全不安全，避免踩坑。

## 后续计划

如果有时间：
- 接入真实的CVE数据库
- 做个Web界面
- 支持更多语言
- 加上依赖关系可视化

不过现在这个版本已经够用了。

## 开源协议

MIT License


---

有问题欢迎提Issue。

## 开源协议

本项目采用 [MIT 许可证](LICENSE) 开源。

## 作者

@Baijidot

https://space.bilibili.com/292001394
