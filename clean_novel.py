#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📚 小说文本清理工具 (Novel Text Cleaner)

一个强大的Python工具，用于清理和整理杂乱的小说文本文件，支持TXT和EPUB格式输出。

用法示例：

1. 基础文本清理
   python3 clean_novel.py novel.txt --output clean_novel.txt

2. 生成EPUB电子书
   python3 clean_novel.py novel.txt --output novel.epub --title "书名" --author "作者"

3. 使用标准输入
   cat messy_novel.txt | python3 clean_novel.py - --output clean_novel.txt

4. 使用黑名单功能
   # 使用默认黑名单
   python3 clean_novel.py novel.txt --output cleaned.txt
   # 使用自定义黑名单
   python3 clean_novel.py novel.txt --output cleaned.txt --blacklist my_blacklist.txt

5. 高级清理选项
   # 激进模式合并断行
   python3 clean_novel.py novel.txt --output cleaned.txt --aggressive_merge
   # 调试模式
   python3 clean_novel.py novel.txt --output cleaned.txt --debug
   # 指定编码
   python3 clean_novel.py novel.txt --output cleaned.txt --encoding gbk

参数说明请参见 README.md 或使用 --help 查看详细帮助。
"""
import os
import re
import sys
import uuid
import traceback
from typing import Iterable, List, Tuple, Optional

try:
    import fire
except ImportError:
    print("需要安装 fire 包: pip install fire")
    sys.exit(1)

CHINESE_NUM = "零一二三四五六七八九十百千万两〇壹贰叁肆伍陆柒捌玖拾佰仟万亿"

AD_KEYWORDS = [
    "喜欢请收藏", "求收藏", "推荐票", "月票", "打赏",
    "手机用户请到", "wap", "手机阅读",
    "请记住本站网址", "记住我们的网址", "最新网址", "首发于",
    "QQ群", "VX", "企鹅群", "加群",
    "www.", ".com/", ".net/", ".cc/", ".org/",
    "起点中文", "纵横中文", "顶点小说", "笔趣阁",
    "百度搜索", "手机访问", "下载APP", "APP下载",
]

# 完全匹配删除列表 - 与此列表中字符串完全相等的行将被删除
BLACKLIST_EXACT_MATCH = [
    "大熊猫文学 从斩妖除魔开始长生不死",
    "🔊点这里听书",
    "*已支持Chrome,Edge,Safari,Firefox浏览器",
    "喜欢请收藏本站",
    "请记住本站网址",
    "手机用户请到m.xxxx.com阅读",
    "上一章",
    "下一章",
    # 可以在这里添加更多需要完全匹配删除的字符串
]

CHAPTER_PATTERNS = [
    r"^\s*第[{}0-9]+\s*[章节卷回部集]\s*(.*)$".format(CHINESE_NUM),
    r"^\s*[卷部集][\s\-·•:]*[{}0-9]+\s*(.*)$".format(CHINESE_NUM),
    r"^\s*(序章|楔子|前言|引子|序|终章|尾声|番外|后记|跋)\s*(.*)$",
    r"^\s*(?:chapter|chap)\.?\s*[0-9ivx]+\b.*$",
    r"^\s*第[{}0-9]+\s*[节篇]\s*([：:.-]\s*.+)?$".format(CHINESE_NUM),
]

LINE_CONT_END = re.compile(r"[，、：:；;（\(“‘『「《<\-—~…]$")
LINE_CONT_BEGIN = re.compile(r"^[，、。！？；:：）\)」』》’”\-—~…]")
SENTENCE_END_RE = re.compile(r"[。！？!?…]{1,2}[’”】）\)」』》]*$")

CHAPTER_RES = [re.compile(pat, re.IGNORECASE) for pat in CHAPTER_PATTERNS]

RE_MULTISPACE = re.compile(r"[\t\x0b\x0c\u3000 ]+")
RE_EMPTY_ARTIFACT = re.compile(r"^[\s\-—*=_·•]{3,}$")
RE_PAGE_NUM = re.compile(r"^\s*[\(（\[]?第?\s*\d+\s*[)）\]]?\s*$")


def detect_encoding(path: str) -> str:
    try:
        import chardet
        with open(path, 'rb') as f:
            raw = f.read()
        return chardet.detect(raw).get('encoding') or 'utf-8'
    except Exception:
        return 'utf-8'


def read_lines_from_stream(stream) -> List[str]:
    text = stream.read()
    if isinstance(text, bytes):
        try:
            text = text.decode('utf-8', 'ignore')
        except Exception:
            text = text.decode('gb18030', 'ignore')
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    return text.split('\n')


def read_lines(path: str, encoding: Optional[str]) -> List[str]:
    if path == '-':
        # 从标准输入读取
        return read_lines_from_stream(sys.stdin.buffer if hasattr(sys.stdin, 'buffer') else sys.stdin)
    enc = encoding or detect_encoding(path)
    with open(path, 'r', encoding=enc, errors='ignore') as f:
        text = f.read()
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    return text.split('\n')


def load_blacklist(blacklist_file: Optional[str] = None) -> List[str]:
    """加载黑名单文件，如果未指定则使用默认黑名单"""
    if not blacklist_file:
        return BLACKLIST_EXACT_MATCH.copy()
    
    try:
        with open(blacklist_file, 'r', encoding='utf-8', errors='ignore') as f:
            custom_blacklist = [line.strip() for line in f if line.strip()]
        print(f"✔ 已加载自定义黑名单：{len(custom_blacklist)} 条规则")
        return custom_blacklist
    except Exception as e:
        print(f"⚠ 读取黑名单文件失败，使用默认黑名单：{e}")
        return BLACKLIST_EXACT_MATCH.copy()


def is_ad_line(line: str, blacklist: Optional[List[str]] = None) -> bool:
    s = line.strip().lower()
    original_strip = line.strip()
    
    if not s:
        return False
    
    # 检查完全匹配的黑名单
    current_blacklist = blacklist if blacklist is not None else BLACKLIST_EXACT_MATCH
    if original_strip in current_blacklist:
        return True
    
    if RE_EMPTY_ARTIFACT.match(s):
        return True
    if RE_PAGE_NUM.match(s):
        return True
    for kw in AD_KEYWORDS:
        if kw.lower() in s:
            return True
    if re.search(r"https?://|\b[a-z0-9-]+\.[a-z]{2,}\b", s):
        return True
    return False


def normalize_spaces(line: str) -> str:
    return RE_MULTISPACE.sub(' ', line).strip()


def looks_like_chapter(line: str) -> bool:
    for r in CHAPTER_RES:
        if r.match(line.strip()):
            return True
    return False


def merge_wrapped_lines(lines: List[str], aggressive: bool = False, blacklist: Optional[List[str]] = None) -> List[str]:
    out, buf = [], ''
    def flush():
        nonlocal buf
        if buf:
            out.append(buf)
            buf = ''
    for raw in lines:
        line = raw.rstrip()
        if not line:
            flush(); out.append(''); continue
        if looks_like_chapter(line):
            flush(); out.append(line.strip()); out.append(''); continue
        if is_ad_line(line, blacklist):
            continue
        line = normalize_spaces(line)
        if not buf:
            buf = line; continue
        prev = buf
        cond1 = (LINE_CONT_END.search(prev) is not None) or (not SENTENCE_END_RE.search(prev))
        cond2 = not looks_like_chapter(line) and not LINE_CONT_BEGIN.search(line)
        if aggressive: cond2 = not looks_like_chapter(line)
        if cond1 and cond2:
            buf += (' ' if not prev.endswith(' ') else '') + line
        else:
            out.append(buf); buf = line
    flush(); return out


def split_into_chapters(lines: List[str]) -> List[Tuple[str, List[str]]]:
    chapters, current_buf, current_title = [], [], None
    seen_titles = set()
    
    def push():
        nonlocal current_title, current_buf
        if current_buf or current_title:
            title = current_title or "（无标题）"
            chapters.append((title, [l for l in current_buf if l.strip()]))
            current_title, current_buf = None, []
    
    def make_unique_title(title: str) -> str:
        """如果章节标题重复，添加序号后缀"""
        if title not in seen_titles:
            seen_titles.add(title)
            return title
        
        # 为重复章节添加序号
        counter = 2
        while f"{title} ({counter})" in seen_titles:
            counter += 1
        unique_title = f"{title} ({counter})"
        seen_titles.add(unique_title)
        return unique_title
    
    for line in lines:
        if looks_like_chapter(line):
            new_title = normalize_spaces(line.strip())
            # 如果当前章节标题与新标题相同，且当前缓冲区只有空行或无内容，跳过重复标题
            if (current_title and new_title == current_title.split(" (")[0] and 
                all(not l.strip() for l in current_buf)):
                continue
            push()
            current_title = make_unique_title(new_title)
        else:
            current_buf.append(line)
    push()
    return chapters or [("正文", [l for l in lines if l.strip()])]


def tidy_paragraphs(paragraphs: Iterable[str], indent: str) -> List[str]:
    out = []
    for p in paragraphs:
        s = p.strip()
        if not s: continue
        if (s and s[0] in '“‘"') or s.startswith(('（', '(')):
            out.append(s)
        else:
            out.append(f"{indent}{s}")
    return out


def render_txt(chapters: List[Tuple[str, List[str]]], indent: str, chapter_spacing: int) -> str:
    parts = []
    for (title, paras) in chapters:
        clean_title = re.sub(r"^\s*第([{}0-9]+)\s*[章节卷回部集]\s*".format(CHINESE_NUM), r"第\1章 ", normalize_spaces(title))
        parts.append(clean_title)
        parts.extend([''] * max(1, chapter_spacing))
        parts.extend(tidy_paragraphs(paras, indent))
        parts.append('')
    return "\n".join(parts).rstrip() + "\n"


def chapters_to_epub(chapters: List[Tuple[str, List[str]]], out_path: str, title: str, author: str, indent: str):
    try:
        from ebooklib import epub
    except Exception:
        raise RuntimeError("需要安装 ebooklib: pip install -U ebooklib")
    book = epub.EpubBook()
    book.set_title(title or "未命名小说")
    book.set_language('zh')
    book.add_author(author or "未知作者")
    book.set_identifier(str(uuid.uuid4()))
    style = """
    body{font-family:serif;line-height:1.7;}
    h1{font-size:1.4em;margin:0 0 0.6em 0;}
    p{margin:0.6em 0;text-indent:2em;}
    """
    nav_css = epub.EpubItem(uid="style_nav", file_name="style/nav.css", media_type="text/css", content=style.encode('utf-8'))
    book.add_item(nav_css)
    spine, toc = ['nav'], []
    for i, (title_i, paras) in enumerate(chapters, 1):
        filename = f"chap_{i:04d}.xhtml"
        t = re.sub(r"^\s*第([{}0-9]+)\s*[章节卷回部集]\s*".format(CHINESE_NUM), r"第\1章 ", normalize_spaces(title_i))
        html_paras = [f"<p>{s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').lstrip()}</p>" for s in tidy_paragraphs(paras, indent)]
        chap = epub.EpubHtml(title=t, file_name=filename, lang='zh')
        chap.content = f"<h1>{t}</h1>\n" + "\n".join(html_paras)
        book.add_item(chap); toc.append(chap); spine.append(chap)
    book.toc, book.spine = toc, spine
    book.add_item(epub.EpubNcx()); book.add_item(epub.EpubNav())
    epub.write_epub(out_path, book)


def clean_novel(
    input_file: str = '-',
    output: Optional[str] = None,
    encoding: Optional[str] = None,
    indent: str = '  ',
    chapter_spacing: int = 2,
    aggressive_merge: bool = False,
    title: str = '',
    author: str = '',
    blacklist: Optional[str] = None,
    debug: bool = False
):
    """Clean messy novel TXT and export TXT/EPUB.
    
    Args:
        input_file: 输入文件路径；或用 '-' 表示从标准输入读取
        output: 输出路径：.txt 或 .epub；默认 <input>_cleaned.txt
        encoding: 强制指定输入编码（默认自动检测/假定UTF-8）
        indent: 段落缩进（默认两个空格）
        chapter_spacing: 标题与正文空行数（默认2）
        aggressive_merge: 更激进地合并断行
        title: EPUB 书名（当输出为 .epub 时使用）
        author: EPUB 作者（当输出为 .epub 时使用）
        blacklist: 自定义黑名单文件路径（每行一个需要删除的完全匹配字符串）
        debug: 打印异常堆栈，便于排查
    
    示例:
        python clean_novel.py 原始.txt --output 整理后.txt
        python clean_novel.py 原始.txt --output 整理后.epub --title 书名 --author 作者
        cat 原始.txt | python clean_novel.py - --output 整理后.txt
    """
    # 若没有提供 input 且也没有从 stdin 管道输入，则进入交互式模式
    if input_file == '-' and sys.stdin.isatty():
        print("未检测到命令行输入文件，也没有通过管道提供内容。进入交互式向导……")
        try:
            entered = input("请输入小说 TXT 文件路径（直接回车取消）：").strip().strip('"').strip("'")
        except EOFError:
            entered = ''
        if not entered:
            print("\n示例：\n  python clean_novel.py 原始.txt --output 整理后.epub --title 书名 --author 作者\n  cat 原始.txt | python clean_novel.py - --output 整理后.txt", file=sys.stderr)
            sys.exit(0)
        else:
            input_file = entered
            if not output:
                output = os.path.splitext(input_file)[0] + "_cleaned.txt"

    try:
        # 加载黑名单
        blacklist_rules = load_blacklist(blacklist)
        
        raw = read_lines(input_file, encoding)
        merged = merge_wrapped_lines(raw, aggressive=aggressive_merge, blacklist=blacklist_rules)
        chapters = split_into_chapters(merged)
        cleaned_txt = render_txt(chapters, indent, chapter_spacing)

        if output:
            out_path = output
        else:
            base = 'stdin' if input_file == '-' else os.path.splitext(input_file)[0]
            out_path = base + "_cleaned.txt"

        if out_path.lower().endswith('.epub'):
            chapters_to_epub(
                chapters,
                out_path,
                title=title or (os.path.basename(os.path.splitext(input_file)[0]) if input_file != '-' else '未命名小说'),
                author=author or '',
                indent=indent,
            )
            print("✔ EPUB 已生成:", out_path)
        else:
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(cleaned_txt)
            print("✔ 文本已生成:", out_path)

    except Exception as e:
        if debug:
            traceback.print_exc()
        print("处理失败:", e, file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    fire.Fire(clean_novel)

