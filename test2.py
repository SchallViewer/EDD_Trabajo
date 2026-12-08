from random import randint

l1 = [randint(1,100) for _ in range(10)]
l2 = [randint(1,100) for _ in range(10)]
print(l1)
print(l2)
x = zip(l1,l2)
l3 = []
for a,b in x:
    print(a,b,sep= " : ")
    if a == b:
        l3.append(a)
        print("EQUALS, added",a)
        continue
    if a not in l3:
        l3.append(a)
        print("Added a",a)
    if b not in l3:
        l3.append(b)
        print("Added b",b)
        
    # print("Skipped, found already on list")
print(l3)