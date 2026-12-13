def chunk_text(source: str, file_path: str, language: str):
    lines = source.splitlines()
    chunks = []

    chunk_size = 50
    overlap = 10
    step = chunk_size - overlap

    for start in range(0, len(lines), step):
        end = min(start + chunk_size, len(lines))
        content = "\n".join(lines[start:end])

        if content.strip():
            chunks.append({
                "file": file_path,
                "name": f"chunk_{start + 1}",
                "type": "text",
                "language": language,
                "start_line": start + 1,
                "end_line": end,
                "code": content
            })

        if end == len(lines):
            break

    return chunks