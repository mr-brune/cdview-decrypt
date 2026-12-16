# cdview-decrypt

Tool Python senza dipendenze esterne per estrarre le password da `CODE.SYS` e decifrare le immagini protette da **CDView 98 / CDView 2001** (E.S.I.).

## Utilizzo

### Estrarre le password da `CODE.SYS`
```bash
python3 cdview_decrypt.py codes CODE.SYS
```

### Decifrare le immagini di una cartella
```bash
python3 cdview_decrypt.py images ./percorso_cartella -o ./output
```

## Note tecniche
- Sia `CODE.SYS` (stream Delphi `TReader`) sia le immagini sono offuscati con `XOR 0xA5`.
- Lo script gestisce automaticamente il bug del player originale per cui l'ultimo byte dei file con dimensione `len % 4 == 3` resta in chiaro, oltre a ripristinare l'estensione `.gif` per le GIF salvate come `.jpg`.
