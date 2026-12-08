# 1 
# Sea un arregle de números enteros y que contiene N elementos
# siendo N>=1, escriba un programa oara devolver la suma de números de aquellos
# elementos que múltiplos de 3 y no son múltuplos de 2.
# Programa repetitivo

#Arreglo
l1 = [i for i in range(1,11)]
def res1(lista : list[int]):
    mul = 0
    for i in lista:
        if i%3 == 0 and i%2 !=0:
            # print(i)
            mul += i
    # print(l1)
    return mul


# Recursivo
def res2(lista:list[int]):
    if len(lista) <=0:
        return 0
    
    a = lista.pop()

    if a%3 == 0 and a%2 !=0:
        return a + res2(lista)
    
    a = 0
    return a + res2(lista)



# 2
# Desarrollar un programa que trabajej con un arreglo de N valores
# números positivos. Desarrollar que permitan:
# - Función que devuelva la suma de los valores del arreglo que son menores al último
# elemento del mismo arreglo. Por ejemplo, si el arreglo es [9,4,6,3,5], el valor devuelto será 7

# - Función que devuelva el menor valor del arreglo. Por ejemplo, si el arreglo es [7,
# 8, 6, 2, 9, 20], el valor devuelto será 2.

def resp3(lista: list [int]):
    ul_val = lista.pop()
    suma = 0
    for i in lista:
        if i < ul_val:
            suma += i

    return suma

def res3(lista : list[int]):
    if len(lista) <= 0:
        return 0
    ultimo_valor = lista[-1]
    lista2 = lista[:-1]
    pass

def res4(lista: list[int]):
    if len(lista) <= 1:
        return lista.pop()
    a = lista.pop()


if __name__ == '__main__':
    # print(sum(l1))
    # print("Repetitiva: ",res1(l1))
    # print("Recursiva",res2(l1))
    l2 = [9,4,6,3,5]
    l3 = [7, 8, 6, 2, 9, 20]
    print(res4(l3))