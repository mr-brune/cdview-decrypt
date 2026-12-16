#!/usr/bin/env python3
"""
Decifra i file CODE.SYS e le immagini (.jpg/.gif) protette da CDView 98 / CDView 2001.
"""

import argparse
import pathlib
import sys

XOR_KEY = 0xA5


def read_delphi_stream(data: bytes):
    """Legge i valori serializzati da un TReader Delphi."""
    pos = 0
    length = len(data)

    def read_next():
        nonlocal pos
        if pos >= length:
            return None
        tag = data[pos]
        pos += 1

        if tag in (0, 13):  # vaNull / vaNil
            return None
        if tag == 1:  # vaList
            items = []
            while pos < length and data[pos] != 0:
                items.append(read_next())
            pos += 1
            return items
        if tag == 2:  # vaInt8
            val = int.from_bytes(data[pos:pos + 1], "little", signed=True)
            pos += 1
            return val
        if tag == 3:  # vaInt16
            val = int.from_bytes(data[pos:pos + 2], "little", signed=True)
            pos += 2
            return val
        if tag == 4:  # vaInt32
            val = int.from_bytes(data[pos:pos + 4], "little", signed=True)
            pos += 4
            return val
        if tag in (6, 7):  # vaString / vaIdent
            size = data[pos]
            text = data[pos + 1:pos + 1 + size].decode("latin1")
            pos += 1 + size
            return text
        if tag in (8, 9):  # vaFalse / vaTrue
            return tag == 9
        if tag == 12:  # vaLString
            size = int.from_bytes(data[pos:pos + 4], "little")
            text = data[pos + 4:pos + 4 + size].decode("latin1")
            pos += 4 + size
            return text

        raise ValueError(f"Tag Delphi non gestito: {tag:#x} all'offset {pos - 1:#x}")

    values = []
    while pos < length:
        values.append(read_next())
    return values


def parse_code_sys(path: pathlib.Path):
    raw = path.read_bytes()
    # Se non inizia con il tag stringa "CRYPTER2001" in chiaro, applica XOR 0xA5
    if not raw.startswith(b"\x06\x0bCRYPTER2001"):
        raw = bytes(b ^ XOR_KEY for b in raw)

    values = read_delphi_stream(raw)
    if not values or values[0] != "CRYPTER2001":
        raise ValueError("Formato CODE.SYS non valido.")

    entries = []
    idx = 2
    while idx < len(values):
        count = values[idx]
        if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
            idx += 1
            continue

        folders = values[idx + 1:idx + 1 + count]
        password = values[idx + 1 + count]
        idx += 2 + count

        labels = []
        if idx < len(values) and values[idx] == count:
            labels = values[idx + 1:idx + 1 + count]
            idx += 1 + count

        entries.append((folders, password, labels))

    return entries


def decrypt_images(target_dir: pathlib.Path, out_dir: pathlib.Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0

    for img_path in sorted(target_dir.iterdir()):
        if not img_path.is_file():
            continue

        data = bytearray(img_path.read_bytes())
        if len(data) < 6:
            continue

        is_jpeg = data[:3] == b"\x5A\x7D\x5A"
        is_gif = data[:3] == b"\xE2\xEC\xE3"
        if not (is_jpeg or is_gif):
            continue

        # Bug noto di CDView: se len % 4 == 3, l'ultimo byte non è cifrato
        limit = len(data) - 1 if (len(data) % 4 == 3) else len(data)
        for i in range(limit):
            data[i] ^= XOR_KEY

        ext = ".gif" if is_gif else ".jpg"
        (out_dir / f"{img_path.stem}{ext}").write_bytes(data)
        count += 1

    print(f"Decifrate {count} immagini in '{out_dir}/'.")


def main():
    parser = argparse.ArgumentParser(
        description="Estrae le password da CODE.SYS e decifra le immagini di CDView 98 / 2001."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_codes = sub.add_parser("codes", help="Legge le password dal file CODE.SYS")
    p_codes.add_argument("file", type=pathlib.Path, help="Percorso del file CODE.SYS")

    p_imgs = sub.add_parser("images", help="Decifra le immagini di una cartella")
    p_imgs.add_argument("src", type=pathlib.Path, help="Cartella con i file cifrati")
    p_imgs.add_argument(
        "-o", "--out", type=pathlib.Path, default=pathlib.Path("decrypted"),
        help="Cartella di destinazione (default: ./decrypted)"
    )

    args = parser.parse_args()

    try:
        if args.cmd == "codes":
            for folders, pwd, labels in parse_code_sys(args.file):
                if len(folders) == 1:
                    label = f" ({labels[0]})" if labels else ""
                    print(f"{folders[0]:<15}{label:<20} -> {pwd}")
                else:
                    print(f"[MASTER - {len(folders)} gruppi] -> {pwd}")
        elif args.cmd == "images":
            decrypt_images(args.src, args.out)
    except Exception as exc:
        print(f"Errore: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()