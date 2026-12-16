# cdview-decrypt

A dependency-free Python tool for extracting passwords from `CODE.SYS` and decrypting images protected by **CDView 98 / CDView 2001** (E.S.I.).

## Usage

### Extract passwords from `CODE.SYS`
```bash
python3 cdview_98_2001_decryptor.py codes CODE.SYS
```

### Decrypt images in a folder
```bash
python3 cdview_98_2001_decryptor.py images ./folder_path -o ./output
```

## Technical notes
- Both `CODE.SYS` (Delphi `TReader` stream) and the images are obfuscated with `XOR 0xA5`.
- The script automatically handles the original player's bug where the last byte of files with size `len % 4 == 3` remains unencrypted, and restores the `.gif` extension for GIFs stored as `.jpg`.

## Tested with
- **Samuko**
