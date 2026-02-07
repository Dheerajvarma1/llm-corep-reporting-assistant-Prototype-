import re

def chunk_by_article(pages, document_name):
    chunks = []
    for page_num, text in pages:
        splits = re.split(r"(Article\s+\d+[A-Za-z]*)", text)
        for i in range(1, len(splits), 2):
            article = splits[i]
            content = splits[i + 1].strip()
            chunks.append({
                "text": f"{article} {content}",
                "metadata": {
                    "document": document_name,
                    "article": article,
                    "page": page_num
                }
            })
    return chunks