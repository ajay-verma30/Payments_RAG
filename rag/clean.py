import json
import re

from config import RAW_DOCS_DIR, CLEANED_DIR

HTML_TAGS = ["div", "span", "p", "section", "article", "header", "footer",
             "main", "aside", "br", "hr", "h1", "h2", "h3", "h4", "h5", "h6"]


def clean_content(content: str) -> str:
    # protect fenced code blocks
    code_blocks = []

    def protect_code(m):
        code_blocks.append(m.group(0))
        return f"CODEBLOCKPLACEHOLDER{len(code_blocks) - 1}END"

    content = re.sub(r"```[\s\S]*?```", protect_code, content)

    # protect inline code
    inline_codes = []

    def protect_inline(m):
        inline_codes.append(m.group(0))
        return f"INLINECODEPLACEHOLDER{len(inline_codes) - 1}END"

    content = re.sub(r"`[^`\n]*`", protect_inline, content)

    # whitespace
    content = re.sub(r"[ \t]+$", "", content, flags=re.MULTILINE)
    content = re.sub(r"\n{2,}", "\n", content)
    content = re.sub(r" {2,}", " ", content)

    # html tags
    for tag in HTML_TAGS:
        content = re.sub(rf"</?{tag}\b[^>]*>", "", content, flags=re.IGNORECASE)

    # restore
    for i, block in enumerate(inline_codes):
        content = content.replace(f"INLINECODEPLACEHOLDER{i}END", block)
    for i, block in enumerate(code_blocks):
        content = content.replace(f"CODEBLOCKPLACEHOLDER{i}END", block)
    return content


def run():
    CLEANED_DIR.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in RAW_DOCS_DIR.glob("*.json"):
        doc = json.loads(f.read_text(encoding="utf-8"))
        doc["content"] = clean_content(doc["content"])
        (CLEANED_DIR / f.name).write_text(
            json.dumps(doc, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        n += 1
    print(f"Cleaned {n} docs")


if __name__ == "__main__":
    run()
