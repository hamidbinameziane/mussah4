import os
import re
from math import ceil

SRC_DIR = "output"
DST_DIR = "output_15lines_fixed"
LINES_TARGET = 15

os.makedirs(DST_DIR, exist_ok=True)

# Regex for diacritics and special Quranic marks to ignore during width calculation
DIACRITICS = re.compile(r'[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]')

def normalize_arabic(text: str) -> str:
    """Normalize Arabic text for comparison by removing diacritics and standardizing characters."""
    # Remove diacritics
    text = re.sub(DIACRITICS, '', text)
    # Remove whitespace and common special marks for comparison
    text = re.sub(r'[\s•ۖۗۚۛۜ۞]', '', text)
    # Normalize Alef variations
    text = text.replace('ٱ', 'ا').replace('إ', 'ا').replace('أ', 'ا')
    return text

BASMALA_NORM = normalize_arabic("بسم الله الرحمن الرحيم")
FIRST_BASMALA_FOUND = False

def visible_len(text: str) -> int:
    """Count visible characters (letters, spaces, markers) ignoring diacritics."""
    clean = re.sub(DIACRITICS, '', text)
    return len(clean)

def split_text_to_15_lines(text: str, target_lines: int = LINES_TARGET):
    """
    Distribute text over exactly target_lines, ensuring non-first Basmalas 
    occupy their own single line.
    """
    global FIRST_BASMALA_FOUND
    
    # Normalize spaces around bullets
    text = re.sub(r'\s*•\s*', ' • ', text)
    
    tokens = []
    for line in text.splitlines():
        line_tokens = line.split()
        if not line_tokens:
            continue
            
        merged_tokens = []
        for t in line_tokens:
            # Attach the bullet to the preceding word
            if t == '•' and merged_tokens:
                merged_tokens[-1] += ' •'
            else:
                merged_tokens.append(t)
        
        # Identify and isolate Basmalas
        i = 0
        while i < len(merged_tokens):
            found_basmala = False
            # Check windows for Basmala match (usually 4 words)
            for length in range(1, 6):
                if i + length <= len(merged_tokens):
                    window = merged_tokens[i:i+length]
                    if normalize_arabic("".join(window)) == BASMALA_NORM:
                        if not FIRST_BASMALA_FOUND:
                            # First Basmala: treat as normal text
                            FIRST_BASMALA_FOUND = True
                            tokens.extend(window)
                        else:
                            # Subsequent Basmala: Force isolate on its own line
                            if tokens and tokens[-1] != '\n':
                                tokens.append('\n')
                            tokens.extend(window)
                            tokens.append('\n')
                        i += length
                        found_basmala = True
                        break
            if not found_basmala:
                tokens.append(merged_tokens[i])
                i += 1
        tokens.append('\n') # Marker for source line breaks

    # Cleanup consecutive forced newlines
    cleaned_tokens = []
    for t in tokens:
        if t == '\n' and cleaned_tokens and cleaned_tokens[-1] == '\n':
            continue
        cleaned_tokens.append(t)
    tokens = cleaned_tokens

    # Trim leading/trailing newlines
    while tokens and tokens[0] == '\n': tokens.pop(0)
    while tokens and tokens[-1] == '\n': tokens.pop()

    # Calculate total visible width to estimate an initial target per line
    total_visible = sum(visible_len(t) for t in tokens if t != '\n')
    word_count = len([t for t in tokens if t != '\n'])
    
    target_per_line = ceil((total_visible + word_count) / target_lines)
    if target_per_line == 0: target_per_line = 1

    while True:
        lines = []
        current_line_tokens = []
        current_line_len = 0
        
        for t in tokens:
            if t == '\n':
                lines.append(" ".join(current_line_tokens))
                current_line_tokens = []
                current_line_len = 0
                continue
            
            t_len = visible_len(t)
            space_len = 1 if current_line_tokens else 0
            
            if current_line_len + space_len + t_len > target_per_line and current_line_tokens:
                lines.append(" ".join(current_line_tokens))
                current_line_tokens = [t]
                current_line_len = t_len
            else:
                current_line_tokens.append(t)
                current_line_len += space_len + t_len
        
        if current_line_tokens:
            lines.append(" ".join(current_line_tokens))
            
        if len(lines) <= target_lines:
            while len(lines) < target_lines:
                lines.append("")
            return lines
        else:
            target_per_line += 1
            if target_per_line > 3000: # Safety break for excessive forced lines
                return lines[:target_lines]

# Traitement des fichiers
# Reset global state before processing the whole batch
FIRST_BASMALA_FOUND = False

for filename in sorted(os.listdir(SRC_DIR)):
    if not filename.endswith(".txt"):
        continue

    src_path = os.path.join(SRC_DIR, filename)
    dst_path = os.path.join(DST_DIR, filename)

    with open(src_path, "r", encoding="utf-8") as f:
        content = f.read().strip()

    new_lines = split_text_to_15_lines(content)

    with open(dst_path, "w", encoding="utf-8") as f:
        f.write("\n".join(new_lines))

    print(f"✅ {filename} → 15 lignes équilibrées")

print("🎉 Toutes les pages ont été reformattées correctement.")
