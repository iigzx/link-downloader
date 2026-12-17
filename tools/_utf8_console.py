"""让脚本在 Windows 控制台里打印中文不崩。

Windows 的控制台默认是 GBK（cp936），Python 3 的 stdout 会跟着变成 cp936，
于是 print('中文') 抛 UnicodeEncodeError: 'charmap' codec can't encode characters。
打包.bat / 测试解析.bat 里有 chcp 65001 能避开，但直接 python tools\\xxx.py 调用时没有，
CI 里也一样（见 .github/workflows/build-windows.yml 的 PYTHONIOENCODING）。

用法：脚本开头 import 一下即可（放在标准库 import 之后）：
    from _utf8_console import ensure_utf8
    ensure_utf8()

或者直接 import 触发（更短）：
    import _utf8_console  # noqa: F401

只在控制台编码不是 UTF-8 时才动，UTF-8 环境（Linux / macOS / 沙箱）完全无副作用。
"""
import sys


def ensure_utf8():
    """把 stdout / stderr 切成 UTF-8（errors='replace'，编码不了的字符显示成 ? 而不是崩掉）。"""
    for stream in (sys.stdout, sys.stderr):
        if stream is None:
            continue
        enc = (getattr(stream, 'encoding', '') or '').lower().replace('-', '')
        if enc in ('utf8', ''):
            continue
        try:
            stream.reconfigure(encoding='utf-8', errors='replace')
        except (AttributeError, OSError):
            # 老版本 Python 或流被重定向成不支持 reconfigure 的对象：忽略，保持原样
            pass


ensure_utf8()
