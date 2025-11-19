#!/usr/bin/env python3
"""
extract_first_column.py

Lee un archivo de texto con formato CSV (por ejemplo: name,frequency,mean_age) y crea
un archivo de salida con sólo la primera columna, sin la cabecera.

Ejemplo:
  ANTONIO,715215,54.6  ->  ANTONIO

Uso:
  python extract_first_column.py -i input.txt -o output.txt
  python extract_first_column.py -i input.txt --inplace

Soporta detección automática de cabecera (línea que contiene 'name' y 'frequency' o 'mean_age').
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile


def extract_first_column(in_path: str, out_path: str, skip_header: bool = True, encoding: str = "utf-8") -> None:
    """Lee in_path y escribe en out_path sólo la primera columna de cada línea.

    - Ignora líneas vacías.
    - Si skip_header es True, detecta y omite automáticamente una cabecera típica
      que contenga 'name' y 'frequency' o 'mean_age'.
    """
    with open(in_path, "r", encoding=encoding) as inf, open(out_path, "w", encoding=encoding) as outf:
        first_line = True
        for raw in inf:
            line = raw.strip()
            if not line:
                continue

            if first_line and skip_header:
                low = line.lower()
                # Detectar cabecera típica: contiene 'name' y al menos uno de los otros campos
                if "name" in low and ("frequency" in low or "mean_age" in low or "," in line):
                    first_line = False
                    continue

            first_line = False
            # Tomar la primera columna separada por coma
            parts = line.split(",")
            if not parts:
                continue
            first = parts[0].strip()
            # Quitar comillas si existen
            if (first.startswith('"') and first.endswith('"')) or (first.startswith("'") and first.endswith("'")):
                first = first[1:-1]
            if first:
                outf.write(first + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Extrae la primera columna de un archivo CSV-like y omite la cabecera.")
    parser.add_argument("-i", "--input", required=True, help="Archivo de entrada (txt/csv)")
    parser.add_argument("-o", "--output", help="Archivo de salida. Si no se especifica y --inplace no está, se escribe en stdout.")
    parser.add_argument("--inplace", action="store_true", help="Escribe los resultados en el mismo archivo de entrada (seguro: usa archivo temporal y reemplaza)")
    parser.add_argument("--no-skip-header", dest="skip_header", action="store_false", help="No detectar/omitir cabecera; procesar todas las líneas")
    parser.add_argument("--encoding", default="utf-8", help="Encoding de lectura/escritura (por defecto: utf-8)")

    args = parser.parse_args(argv)

    inp = args.input

    if args.inplace:
        # Escribir a un archivo temporal y luego reemplazar
        dirn = os.path.dirname(os.path.abspath(inp)) or "."
        fd, tmp = tempfile.mkstemp(prefix="extract_first_col_", dir=dirn)
        os.close(fd)
        try:
            extract_first_column(inp, tmp, skip_header=args.skip_header, encoding=args.encoding)
            # Reemplazar archivo original
            os.replace(tmp, inp)
        except Exception:
            # limpiar temporal en caso de error
            try:
                os.remove(tmp)
            except Exception:
                pass
            raise
    else:
        if args.output:
            extract_first_column(inp, args.output, skip_header=args.skip_header, encoding=args.encoding)
        else:
            # Escribir a stdout
            import io

            from pathlib import Path

            # crear un buffer temporal y luego imprimir
            buf = []
            with tempfile.TemporaryDirectory() as td:
                tmp_out = os.path.join(td, "out.txt")
                extract_first_column(inp, tmp_out, skip_header=args.skip_header, encoding=args.encoding)
                with open(tmp_out, "r", encoding=args.encoding) as f:
                    sys.stdout.write(f.read())


if __name__ == "__main__":
    main()
