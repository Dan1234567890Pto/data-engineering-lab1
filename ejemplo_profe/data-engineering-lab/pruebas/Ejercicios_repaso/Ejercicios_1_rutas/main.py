"""
Ejercicio 1 - path.cwd() y __file__

Objetivo:
Entender la diferencia entre path.cwd() y __file__



"""

from pathlib import Path

print("Directorio actual:")
print(Path.cwd())

print("\n Archivo actual:")
print(__file__) #---> nos da el archivo en el que estamos

print("\n Directorio del archivo")
print(Path(__file__).resolve().parent)


