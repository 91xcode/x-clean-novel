# 📚 小说文本清理工具 (Novel Text Cleaner)

一个强大的Python工具，用于清理和整理杂乱的小说文本文件，支持TXT和EPUB格式输出。

## ✨ 主要特性

### 🔧 核心功能
- **智能章节识别** - 自动识别各种格式的章节标题
- **断行合并** - 智能合并被错误分割的句子和段落
- **垃圾文本过滤** - 自动删除广告、网站推广等无关内容
- **完全匹配黑名单** - 支持精确删除指定的垃圾文本行
- **重复章节处理** - 自动处理重复的章节标题
- **多格式输出** - 支持TXT和EPUB格式
- **编码自适应** - 自动检测文件编码，支持UTF-8、GBK等

### 🛠️ 技术特性
- **Python Fire CLI** - 现代化的命令行接口，支持位置参数和灵活的选项
- **类型安全** - 完整的类型提示和自动类型转换
- **错误容错** - 优雅的错误处理和调试模式
- **虚拟环境支持** - 完整的依赖管理

## 🚀 快速开始

### 安装依赖

```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 安装必需依赖
pip install fire

# 安装可选依赖（EPUB支持）
pip install ebooklib

# 安装可选依赖（编码检测）
pip install chardet
```

### 基础使用

```bash
# 激活虚拟环境
source venv/bin/activate

# 最简单的用法
python3 clean_novel.py input.txt --output cleaned.txt

# 带黑名单的完整清理
python3 clean_novel.py input.txt --output cleaned.txt --blacklist blacklist.txt
```

## 📖 使用手册

### 命令行语法

```bash
python3 clean_novel.py [输入文件] [选项...]
```

### 参数说明

#### 位置参数
- `input_file` - 输入文件路径，默认为 `-`（标准输入）

#### 选项参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `-o, --output` | str | 自动生成 | 输出文件路径（.txt 或 .epub） |
| `-e, --encoding` | str | 自动检测 | 强制指定输入编码 |
| `--indent` | str | `"  "` | 段落缩进（默认两个空格） |
| `-c, --chapter_spacing` | int | `2` | 章节标题与正文间空行数 |
| `--aggressive_merge` | bool | `False` | 启用更激进的断行合并 |
| `-t, --title` | str | `""` | EPUB书名 |
| `--author` | str | `""` | EPUB作者 |
| `-b, --blacklist` | str | None | 自定义黑名单文件路径 |
| `-d, --debug` | bool | `False` | 启用调试模式 |

### 使用示例

#### 1. 基础文本清理
```bash
# 清理TXT文件
python3 clean_novel.py novel.txt --output clean_novel.txt

# 使用标准输入
cat messy_novel.txt | python3 clean_novel.py - --output clean_novel.txt
```

#### 2. 生成EPUB电子书
```bash
# 基础EPUB生成
python3 clean_novel.py novel.txt --output novel.epub --title "书名" --author "作者"

# 完整参数EPUB生成
python3 clean_novel.py novel.txt \
    --output novel.epub \
    --title "妖魔乱世" \
    --author "某某作者" \
    --indent "    " \
    --chapter_spacing 3
```

#### 3. 使用黑名单功能
```bash
# 使用默认黑名单
python3 clean_novel.py novel.txt --output cleaned.txt

# 使用自定义黑名单
python3 clean_novel.py novel.txt --output cleaned.txt --blacklist my_blacklist.txt
```

#### 4. 高级清理选项
```bash
# 激进模式合并断行
python3 clean_novel.py novel.txt --output cleaned.txt --aggressive_merge

# 调试模式
python3 clean_novel.py novel.txt --output cleaned.txt --debug

# 指定编码
python3 clean_novel.py novel.txt --output cleaned.txt --encoding gbk
```

## 🚫 黑名单功能

### 默认黑名单

工具内置了常见的垃圾文本黑名单：

```
大熊猫文学 从斩妖除魔开始长生不死
🔊点这里听书
*已支持Chrome,Edge,Safari,Firefox浏览器
喜欢请收藏本站
请记住本站网址
手机用户请到m.xxxx.com阅读
```

### 自定义黑名单

创建黑名单文件 `blacklist.txt`：

```
需要删除的完整句子1
需要删除的完整句子2
另一个要删除的垃圾行
版权声明：本站所有小说...
```

**重要说明**：
- 黑名单采用**完全匹配**模式
- 必须与原文完全一致（包括标点符号）
- 每行一个要删除的字符串
- 支持中文和特殊字符

## 🔍 功能详解

### 智能章节识别

支持多种章节标题格式：

```
第一章 标题名称
第1章 标题名称
卷一 标题名称
序章 开始
楔子 前言
Chapter 1: Title
```

### 断行合并算法

智能识别以下情况并合并断行：

1. **句子中断**：句子在标点符号前被分割
2. **段落分割**：自然段被错误分成多行
3. **对话连续**：对话内容被分割

**普通模式**：保守合并，保持原文结构
**激进模式**：更大胆的合并，适合格式很乱的文本

### 垃圾文本过滤

自动识别和删除：

- 网站推广信息
- 阅读提示文本
- 版权声明
- 页码和分隔符
- URL链接
- 社交媒体信息

### 重复章节处理

- 自动检测重复的章节标题
- 智能跳过空行间隔的重复标题
- 保持章节内容的完整性

## ⚙️ 技术实现

### 核心算法

1. **编码检测**：使用`chardet`库自动检测文件编码
2. **正则匹配**：多重正则表达式识别章节模式
3. **状态机**：基于状态机的断行合并算法
4. **黑名单系统**：高效的完全匹配删除系统

### 依赖库

- **fire**: 现代CLI框架
- **ebooklib**: EPUB生成支持
- **chardet**: 编码检测（可选）

### 文件结构

```
clean_novel.py          # 主程序
示例黑名单.txt           # 示例黑名单文件
README.md              # 使用文档
venv/                  # 虚拟环境
```

## 🎯 Python Fire版本优势

### vs 传统argparse

| 特性 | argparse版本 | Fire版本 |
|------|-------------|----------|
| 代码行数 | ~60行参数定义 | ~3行 |
| 位置参数 | ❌ | ✅ |
| 自动帮助 | 手动编写 | 自动生成 |
| 类型安全 | 手动转换 | 自动转换 |
| 参数别名 | 手动定义 | 自动支持 |

### Fire特有功能

```bash
# 自动参数别名
--output file.txt
--o file.txt
-o file.txt

# 布尔参数简化
--aggressive_merge        # True
--aggressive_merge=False  # False

# 自动类型转换
--chapter_spacing 5       # 自动转为int
```

## 🐛 故障排除

### 常见问题

1. **编码错误**
   ```bash
   # 手动指定编码
   python3 clean_novel.py input.txt --output output.txt --encoding gbk
   ```

2. **章节识别失败**
   ```bash
   # 启用调试模式查看详情
   python3 clean_novel.py input.txt --output output.txt --debug
   ```

3. **断行合并过度**
   ```bash
   # 关闭激进模式
   python3 clean_novel.py input.txt --output output.txt
   # 默认aggressive_merge=False
   ```

### 调试技巧

```bash
# 启用详细错误信息
python3 clean_novel.py input.txt --output output.txt --debug

# 测试黑名单效果
grep "垃圾文本" output.txt  # 检查是否已删除

# 比较处理前后行数
wc -l input.txt output.txt
```

## 🔮 未来功能计划

- [ ] GUI图形界面
- [ ] 批量处理多个文件
- [ ] 更多电子书格式支持（MOBI, AZW3）
- [ ] 智能段落重组
- [ ] 自定义章节识别规则
- [ ] 云端处理服务

## 📄 许可证

本项目采用 MIT 许可证。

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个工具！

---

**享受干净整洁的小说阅读体验！** 📖✨
