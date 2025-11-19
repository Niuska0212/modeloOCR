#!/usr/bin/env python3
"""
Generador de Palabras REALISTAS para Dataset OCR
=================================================

Genera palabras con patrones lingüísticos reales:
- Diccionario español/inglés
- Nombres propios, apellidos y nombres completos
- Fechas en formatos comunes
- Números con patrones reales (moneda, %)
- Emails y códigos
- Frecuencias de letras realistas
- N-gramas válidos

Autor: Aether
Fecha: Noviembre 2025
Versión: 3.0 (Refactorizado y Mejorado)
"""

import random
import string
import argparse
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from collections import Counter


# ==================== CONFIGURACIÓN DE LOGGING ====================
# Configuración básica de logging
logging.basicConfig(format='%(message)s', level=logging.INFO)


# ==================== CARGA DE DATOS EXTERNOS ====================

def cargar_recurso(nombre_archivo: str, base_path: Path) -> List[str]:
    """Carga una lista de palabras desde un archivo de texto."""
    ruta_archivo = base_path / nombre_archivo
    if not ruta_archivo.exists():
        logging.warning(f"ADVERTENCIA: No se encontró el archivo de recurso: {ruta_archivo}")
        return []
    
    # Lee el archivo, elimina líneas vacías y espacios
    with open(ruta_archivo, 'r', encoding='utf-8') as f:
        # Filtra líneas vacías y comentarios
        lineas = [
            linea.strip() for linea in f.read().splitlines() 
            if linea.strip() and not linea.strip().startswith('#')
        ]
    
    if not lineas:
        logging.warning(f"ADVERTENCIA: El archivo de recurso '{ruta_archivo}' está vacío.")
        
    return lineas

# Define la ruta base de los recursos (la carpeta 'datos_recursos' al lado del script)
RUTA_BASE_DATOS = Path(__file__).parent / "datos_recursos"
logging.info(f"INFO: Cargando recursos desde {RUTA_BASE_DATOS.resolve()}...")

# Cargar todas las listas
PALABRAS_ESPANOL = cargar_recurso("espanol.txt", RUTA_BASE_DATOS)
PALABRAS_INGLES = cargar_recurso("ingles.txt", RUTA_BASE_DATOS)
NOMBRES_LISTA = cargar_recurso("nombres.txt", RUTA_BASE_DATOS)
APELLIDOS_LISTA = cargar_recurso("apellidos.txt", RUTA_BASE_DATOS)
LUGARES = cargar_recurso("lugares.txt", RUTA_BASE_DATOS)
PREFIJOS = cargar_recurso("prefijos.txt", RUTA_BASE_DATOS)
SUFIJOS = cargar_recurso("sufijos.txt", RUTA_BASE_DATOS)

# Datos lingüísticos (se quedan en el script por ser pequeños)
FRECUENCIAS_ESPANOL = {
    'e': 13.68, 'a': 12.53, 'o': 8.68, 's': 7.98, 'n': 6.71, 'r': 6.87,
    'i': 6.25, 'l': 4.97, 'd': 5.86, 't': 4.63, 'c': 4.68, 'u': 3.93,
    'm': 3.15, 'p': 2.51, 'b': 1.42, 'g': 1.01, 'v': 0.90, 'y': 0.90,
    'q': 0.88, 'h': 0.70, 'f': 0.69, 'z': 0.52, 'j': 0.44, 'ñ': 0.31,
    'x': 0.22, 'w': 0.02, 'k': 0.01
}
BIGRAMAS_COMUNES = [
    "de", "es", "en", "el", "la", "os", "as", "ar", "er", "or",
    "al", "an", "ra", "re", "te", "ti", "to", "qu", "ue", "nt",
    "co", "ca", "se", "st", "do", "ci", "ta", "pa", "pr", "tr"
]
TRIGRAMAS_COMUNES = [
    "que", "ent", "ion", "del", "est", "con", "nte", "los", "las", "ada",
    "ión", "res", "tra", "pro", "sta", "par", "ado", "cia", "des", "por"
]


# ==================== GENERADORES ESPECIALIZADOS ====================

def generar_fecha_realista() -> str:
    """Genera una fecha en formato realista."""
    formato = random.choice([
        "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d", "%Y-%m-%d", "%d.%m.%Y", "%d/%m/%y",
    ])
    inicio = datetime(1950, 1, 1)
    fin = datetime(2030, 12, 31)
    dias = (fin - inicio).days
    fecha_random = inicio + timedelta(days=random.randint(0, dias))
    return fecha_random.strftime(formato)


def generar_numero_realista() -> str:
    """Genera números con patrones realistas."""
    tipo = random.choice([
        'entero_corto', 'entero_medio', 'decimal', 'telefono', 'codigo_postal',
        'porcentaje', 'moneda', 'año',
    ])
    
    if tipo == 'entero_corto':
        return str(random.randint(1, 999))
    elif tipo == 'entero_medio':
        return str(random.randint(1000, 9999))
    elif tipo == 'decimal':
        return f"{random.uniform(0, 999):.2f}"
    elif tipo == 'telefono':
        return f"+{random.randint(1,99)}-{random.randint(100,999)}-{random.randint(100,999)}"
    elif tipo == 'codigo_postal':
        return f"{random.randint(10000, 99999)}"
    elif tipo == 'porcentaje':
        return f"{random.uniform(0, 100):.1f}%"
    elif tipo == 'moneda':
        valor = f"{random.uniform(0, 9999):.2f}"
        simbolo_pre = random.choice(["$", "€", "£", ""])
        simbolo_post = random.choice([" USD", " MXN", " EUR", ""])
        
        if simbolo_pre:
            return f"{simbolo_pre}{valor}"
        elif simbolo_post and random.random() > 0.5:
            return f"{valor}{simbolo_post}"
        else:
            return f"{valor}{simbolo_post.strip()}"
    elif tipo == 'año':
        return str(random.randint(1950, 2025))
    return str(random.randint(1, 100)) # Fallback


def generar_palabra_con_ngramas(longitud: int) -> str:
    """Genera una palabra pseudo-realista usando n-gramas y frecuencias."""
    if longitud < 2:
        return random.choice(list(FRECUENCIAS_ESPANOL.keys()))
    
    palabra = random.choice(BIGRAMAS_COMUNES)
    letras = list(FRECUENCIAS_ESPANOL.keys())
    pesos = list(FRECUENCIAS_ESPANOL.values())
    
    while len(palabra) < longitud:
        letra = random.choices(letras, weights=pesos, k=1)[0]
        palabra += letra
    
    return palabra[:longitud]


def generar_palabra_con_afijos() -> str:
    """Genera palabra con prefijos/sufijos comunes."""
    if not PALABRAS_ESPANOL:
        base = random.choice(["palabra", "texto", "linea"])
    else:
        base = random.choice(PALABRAS_ESPANOL[:100]) # Base de palabras cortas
    
    if PREFIJOS and random.random() > 0.5:
        base = random.choice(PREFIJOS) + base
    
    if SUFIJOS and random.random() > 0.5:
        base = base + random.choice(SUFIJOS)
    
    return base


def generar_email() -> str:
    """Genera un email realista."""
    usuario = "usuario"
    if NOMBRES_LISTA:
        usuario = random.choice(NOMBRES_LISTA).lower().replace(" ", ".")
    
    numero = random.randint(1, 999) if random.random() > 0.5 else ""
    dominio = random.choice(['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'empresa.com'])
    
    return f"{usuario}{numero}@{dominio}"


def generar_codigo() -> str:
    """Genera código/identificador realista."""
    tipo = random.choice(['alfanumerico', 'guiones', 'hash'])
    
    if tipo == 'alfanumerico':
        letras = ''.join(random.choices(string.ascii_uppercase, k=3))
        numeros = ''.join(random.choices(string.digits, k=3))
        return letras + numeros
    elif tipo == 'guiones':
        p1 = ''.join(random.choices(string.ascii_uppercase, k=3))
        p2 = ''.join(random.choices(string.digits, k=3))
        p3 = ''.join(random.choices(string.ascii_uppercase, k=3))
        return f"{p1}-{p2}-{p3}"
    elif tipo == 'hash':
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return "CODE123" # Fallback


def generar_nombre_completo() -> str:
    """Genera un nombre y un apellido."""
    nombre = random.choice(NOMBRES_LISTA) if NOMBRES_LISTA else "Nombre"
    apellido = random.choice(APELLIDOS_LISTA) if APELLIDOS_LISTA else "Apellido"
    
    if random.random() > 0.4 and APELLIDOS_LISTA:
        # Añadir segundo apellido
        apellido2 = random.choice(APELLIDOS_LISTA)
        return f"{nombre} {apellido} {apellido2}"
    
    return f"{nombre} {apellido}"


# ==================== GENERADOR PRINCIPAL ====================

def generar_dataset_realista(
    cantidad: int = 50000,
    distribucion: Dict[str, float] = None,
    seed: int = None
) -> List[str]:
    """
    Genera un dataset realista con diferentes tipos de texto.
    
    Args:
        cantidad: Número total de items a generar
        distribucion: Distribución de tipos (None = default)
        seed: Semilla para reproducibilidad
    
    Returns:
        Lista de strings generados
    """
    if seed is not None:
        random.seed(seed)
    
    # Distribución por defecto (optimizada para OCR español)
    if distribucion is None:
        distribucion = {
            'palabras_espanol': 0.35,
            'palabras_ingles': 0.10,
            'nombres_solos': 0.08,
            'apellidos_solos': 0.08,
            'nombres_completos': 0.04,  # Novedad: "Juan Pérez"
            'fechas': 0.10,
            'numeros': 0.10,
            'lugares': 0.05,
            'emails': 0.03,             # Novedad: "usuario@gmail.com"
            'palabras_ngramas': 0.02,
            'palabras_afijos': 0.03,
            'codigos': 0.02,
        }

    # Validar distribución
    total = sum(distribucion.values())
    if abs(total - 1.0) > 0.01:
        logging.error(f"FATAL: La distribución debe sumar 1.0 (actual: {total})")
        raise ValueError(f"La distribución debe sumar 1.0 (actual: {total})")
    
    # Validar que los recursos se hayan cargado
    if not PALABRAS_ESPANOL or not NOMBRES_LISTA or not APELLIDOS_LISTA:
        logging.warning("="*70)
        logging.warning("ADVERTENCIA: Uno o más archivos de recursos están vacíos.")
        logging.warning("El dataset generado podría no ser realista.")
        logging.warning("Asegúrate que la carpeta 'datos_recursos' existe y contiene los .txt")
        logging.warning("="*70)


    logging.info(f"\n{'='*70}")
    logging.info(f"🎯 GENERANDO DATASET REALISTA")
    logging.info(f"{'='*70}")
    logging.info(f"\n📊 Distribución:")
    items_dist = {}
    items_totales = 0
    
    # Calcular cantidades exactas para evitar errores de redondeo
    for tipo, porcentaje in distribucion.items():
        items_dist[tipo] = int(cantidad * porcentaje)
        items_totales += items_dist[tipo]
    
    # Ajustar el tipo más grande para que sume exactamente la cantidad
    if items_totales < cantidad:
        tipo_mas_grande = max(distribucion, key=distribucion.get)
        items_dist[tipo_mas_grande] += (cantidad - items_totales)
    
    for tipo, cant in sorted(items_dist.items(), key=lambda x: -x[1]):
        porcentaje = (cant / cantidad) * 100
        logging.info(f"   • {tipo:25s}: {porcentaje:5.1f}% ({cant:6,} items)")
    logging.info(f"   --- TOTAL ---: {100.0:5.1f}% ({cantidad:6,} items)")
    logging.info("")
    
    dataset = []
    
    # Generar cada tipo según distribución
    for tipo, cant_tipo in items_dist.items():
        logging.info(f"⏳ Generando {cant_tipo:6,} {tipo:20}...")
        
        for _ in range(cant_tipo):
            item = ""
            try:
                if tipo == 'palabras_espanol':
                    item = random.choice(PALABRAS_ESPANOL)
                elif tipo == 'palabras_ingles':
                    item = random.choice(PALABRAS_INGLES)
                elif tipo == 'nombres_solos':
                    item = random.choice(NOMBRES_LISTA)
                elif tipo == 'apellidos_solos':
                    item = random.choice(APELLIDOS_LISTA)
                elif tipo == 'nombres_completos':
                    item = generar_nombre_completo()
                elif tipo == 'fechas':
                    item = generar_fecha_realista()
                elif tipo == 'numeros':
                    item = generar_numero_realista()
                elif tipo == 'lugares':
                    item = random.choice(LUGARES)
                elif tipo == 'emails':
                    item = generar_email()
                elif tipo == 'palabras_ngramas':
                    longitud = random.randint(4, 10)
                    item = generar_palabra_con_ngramas(longitud)
                elif tipo == 'palabras_afijos':
                    item = generar_palabra_con_afijos()
                elif tipo == 'codigos':
                    item = generar_codigo()
                else:
                    item = random.choice(PALABRAS_ESPANOL or ["fallback"])
            
            except IndexError:
                # Esto pasa si una lista de recursos (ej. espanol.txt) está vacía
                logging.warning(f"Lista de recursos para '{tipo}' está vacía. Usando fallback.")
                item = "FALLBACK"
            except Exception as e:
                logging.error(f"Error generando tipo '{tipo}': {e}")
                item = "ERROR"

            # Añadir puntuación final aleatoria a palabras
            if tipo in ('palabras_espanol', 'palabras_ingles', 'nombres_solos', 'apellidos_solos', 'lugares') \
               and random.random() < 0.05: # 5% de probabilidad
                item += random.choice([".", ","])

            dataset.append(item)
    
    # Shuffle final
    random.shuffle(dataset)
    
    logging.info(f"\n✨ Dataset generado: {len(dataset):,} items")
    logging.info(f"{'='*70}\n")
    
    return dataset


def mostrar_estadisticas_realistas(dataset: List[str]) -> None:
    """Muestra estadísticas del dataset realista."""
    logging.info(f"\n{'='*70}")
    logging.info(f"📊 ESTADÍSTICAS DEL DATASET REALISTA")
    logging.info(f"{'='*70}\n")
    
    # Análisis básico
    total = len(dataset)
    unicos = len(set(dataset))
    longitudes = [len(item) for item in dataset]
    
    logging.info(f"📝 Items:")
    logging.info(f"   • Total: {total:,}")
    logging.info(f"   • Únicos: {unicos:,} ({unicos/total*100:.1f}%)")
    logging.info(f"   • Longitud min: {min(longitudes)}")
    logging.info(f"   • Longitud max: {max(longitudes)}")
    logging.info(f"   • Longitud promedio: {sum(longitudes)/len(longitudes):.2f}")
    
    # Análisis de tipos
    logging.info(f"\n🔍 Tipos detectados:")
    contiene_numeros = sum(1 for item in dataset if any(c.isdigit() for c in item))
    contiene_letras = sum(1 for item in dataset if any(c.isalpha() for c in item))
    contiene_simbolos = sum(1 for item in dataset if any(c in '/-.:@%$€£' for c in item))
    contiene_mayusculas = sum(1 for item in dataset if any(c.isupper() for c in item))
    contiene_espacios = sum(1 for item in dataset if ' ' in item)
    
    logging.info(f"   • Con números: {contiene_numeros:,} ({contiene_numeros/total*100:.1f}%)")
    logging.info(f"   • Con letras: {contiene_letras:,} ({contiene_letras/total*100:.1f}%)")
    logging.info(f"   • Con símbolos: {contiene_simbolos:,} ({contiene_simbolos/total*100:.1f}%)")
    logging.info(f"   • Con mayúsculas: {contiene_mayusculas:,} ({contiene_mayusculas/total*100:.1f}%)")
    logging.info(f"   • Con espacios: {contiene_espacios:,} ({contiene_espacios/total*100:.1f}%)")
    
    # Muestra
    logging.info(f"\n📋 Muestra aleatoria (20 items):")
    muestra = random.sample(dataset, min(20, len(dataset)))
    for i, item in enumerate(muestra, 1):
        logging.info(f"   {i:2d}. {item}")
    
    logging.info(f"\n{'='*70}\n")


def guardar_dataset_realista(
    dataset: List[str],
    archivo: str = None,
    mostrar_stats: bool = True
) -> str:
    """Guarda el dataset realista en un archivo."""
    if archivo is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivo = f"dataset_realista_{timestamp}.txt"
    
    archivo_path = Path(archivo)
    
    try:
        archivo_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(archivo_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(dataset))
        
        logging.info(f"💾 Archivo guardado: {archivo_path.resolve()}")
        logging.info(f"   Tamaño: {archivo_path.stat().st_size / 1024:.2f} KB")
        
        if mostrar_stats:
            mostrar_estadisticas_realistas(dataset)
            
        return str(archivo_path.resolve())

    except Exception as e:
        logging.error(f"FATAL: No se pudo escribir el archivo en '{archivo_path.resolve()}'.")
        logging.error(f"Error: {e}")
        logging.error("Asegúrate de tener permisos de escritura o revisa la ruta.")
        return ""


# ==================== MAIN ====================

def main():
    """Función principal con interfaz CLI."""
    parser = argparse.ArgumentParser(
        description='🎯 Generador de Palabras Realistas para Dataset OCR V3.0',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Estructura de archivos esperada:
  mi_proyecto/
  ├── generar_dataset_v3.py     (Este script)
  └── datos_recursos/
      ├── espanol.txt
      ├── ingles.txt
      ├── nombres.txt
      ├── apellidos.txt
      └── ... (etc.)

Ejemplos de uso:
  # Generar 20k items con la semilla 42
  python %(prog)s -c 20000 -s 42 -o dataset_labels.txt
  
  # Generar 50k items sin mensajes de progreso
  python %(prog)s -c 50000 --no-verbose -o labels_grandes.txt
  
  # Generar 10k items y no mostrar estadísticas
  python %(prog)s -c 10000 --no-stats
        """
    )
    
    # Argumentos principales
    parser.add_argument(
        '-c', '--cantidad',
        type=int,
        default=20000,
        help='Cantidad de palabras a generar (default: 20000)'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default='labels_realistas.txt', # Default más seguro
        help='Archivo de salida (default: labels_realistas.txt)'
    )
    
    parser.add_argument(
        '-s', '--seed',
        type=int,
        default=None,
        help='Semilla para reproducibilidad (default: None, usa una diferente cada vez)'
    )
    
    parser.add_argument(
        '--no-verbose',
        action='store_true',
        help='Desactivar mensajes de progreso (solo muestra advertencias/errores)'
    )
    
    parser.add_argument(
        '--no-stats',
        action='store_true',
        help='No mostrar estadísticas al finalizar'
    )
    
    # Parsear argumentos
    args = parser.parse_args()
    
    # Ajustar nivel de logging
    if args.no_verbose:
        logging.getLogger().setLevel(logging.WARNING)
    else:
        logging.getLogger().setLevel(logging.INFO)

    
    logging.info("\n" + "="*70)
    logging.info("🎯 GENERADOR DE PALABRAS REALISTAS V3.0")
    logging.info("="*70)
    
    # Generar dataset
    dataset = generar_dataset_realista(
        cantidad=args.cantidad,
        seed=args.seed
    )
    
    # Guardar
    if not dataset:
        logging.error("No se generó ningún dato. Saliendo.")
        return

    archivo = guardar_dataset_realista(
        dataset,
        archivo=args.output,
        mostrar_stats=not args.no-stats
    )
    
    if archivo:
        logging.info(f"\n✨ ¡Dataset realista generado exitosamente!")
        logging.info(f"📂 Ubicación: {archivo}\n")
    else:
        logging.info("\n❌ Hubo un error al guardar el archivo.\n")


if __name__ == "__main__":
    main()