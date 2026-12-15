"""Escribe la duración real en la cabecera de un MP4 fragmentado.

Uso: python fijar_duracion.py <origen.mp4> <destino.mp4>
"""
import struct
import sys

CONTENEDORES = {b"moov", b"trak", b"mdia", b"minf", b"stbl", b"mvex", b"moof", b"traf"}


def cajas(datos, inicio, fin):
    i = inicio
    while i + 8 <= fin:
        tam, tipo = struct.unpack(">I4s", datos[i:i + 8])
        cab = 8
        if tam == 1:
            tam = struct.unpack(">Q", datos[i + 8:i + 16])[0]
            cab = 16
        elif tam == 0:
            tam = fin - i
        yield tipo, i, i + cab, i + tam
        i += tam


def recorrer(datos, inicio, fin, ruta=()):
    for tipo, ini, cuerpo, fin_caja in cajas(datos, inicio, fin):
        yield ruta + (tipo,), ini, cuerpo, fin_caja
        if tipo in CONTENEDORES:
            yield from recorrer(datos, cuerpo, fin_caja, ruta + (tipo,))


def main():
    origen, destino = sys.argv[1], sys.argv[2]
    datos = bytearray(open(origen, "rb").read())
    todas = list(recorrer(datos, 0, len(datos)))

    escala_media, duracion_defecto, total = 0, 0, 0
    escala_pelicula = 0
    for ruta, _ini, cuerpo, _fin in todas:
        tipo = ruta[-1]
        if tipo == b"mdhd":
            version = datos[cuerpo]
            escala_media = struct.unpack(">I", datos[cuerpo + (20 if version else 12):][:4])[0]
        elif tipo == b"mvhd":
            version = datos[cuerpo]
            escala_pelicula = struct.unpack(">I", datos[cuerpo + (20 if version else 12):][:4])[0]
        elif tipo == b"trex":
            duracion_defecto = struct.unpack(">I", datos[cuerpo + 12:cuerpo + 16])[0]
        elif tipo == b"tfhd":
            banderas = int.from_bytes(datos[cuerpo + 1:cuerpo + 4], "big")
            pos = cuerpo + 8 + (8 if banderas & 0x1 else 0) + (4 if banderas & 0x2 else 0)
            frag_defecto = struct.unpack(">I", datos[pos:pos + 4])[0] if banderas & 0x8 else duracion_defecto
        elif tipo == b"trun":
            banderas = int.from_bytes(datos[cuerpo + 1:cuerpo + 4], "big")
            muestras = struct.unpack(">I", datos[cuerpo + 4:cuerpo + 8])[0]
            pos = cuerpo + 8 + (4 if banderas & 0x1 else 0) + (4 if banderas & 0x4 else 0)
            por_muestra = sum(4 for b in (0x100, 0x200, 0x400, 0x800) if banderas & b)
            for _ in range(muestras):
                total += struct.unpack(">I", datos[pos:pos + 4])[0] if banderas & 0x100 else frag_defecto
                pos += por_muestra

    segundos = total / escala_media
    for ruta, _ini, cuerpo, _fin in todas:
        tipo = ruta[-1]
        version = datos[cuerpo] if tipo in (b"mvhd", b"tkhd", b"mdhd", b"mehd") else 0
        valor = {b"mvhd": round(segundos * escala_pelicula), b"tkhd": round(segundos * escala_pelicula),
                 b"mdhd": total, b"mehd": round(segundos * escala_pelicula)}.get(tipo)
        if valor is None:
            continue
        if tipo == b"mehd":
            pos = cuerpo + 4
        elif tipo == b"tkhd":
            pos = cuerpo + (28 if version else 20)
        else:
            pos = cuerpo + (24 if version else 16)
        datos[pos:pos + (8 if version else 4)] = valor.to_bytes(8 if version else 4, "big")

    open(destino, "wb").write(datos)
    print(f"{destino}: {segundos:.1f} s")


if __name__ == "__main__":
    main()
