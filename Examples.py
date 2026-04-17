from Resistor_Calc import *


#0

cir0 = ResistorGrid(2)
cir0.connect(0,1,1,-3)
cir0.connect(0,1,2,-1)
cir0.connect(0,1,1)
cir0.terminates_at(0,1)

print(cir0.calculate())

print(cir0.obtain_equivalent())



#1

def v(m,n):
    if 0<n<7:
        return  (n-1)+(m-1)*6
    if n == 7:
        return (1-1)+(m-1)*6
    if n == 0:
        return (6-1)+(m-1)*6

cir1 = ResistorGrid(6*5)


for m in range(1,6):
    for n in range(1,7):

        cir1.connect(v(m,n), v(m,n+1),1,ignore_repeated=True)
        cir1.connect(v(m,n), v(m,n-1),1,ignore_repeated=True)

        if n in (1,3,5) and m >= 2 :
            cir1.connect(v(m,n),v(m-1,n+1),0,ignore_repeated=True)

cir1.terminates_at(v(1,2),v(1,4))


print("D_1 2,4:\n",(cir1.calculate()),cir1.obtain_equivalent())


#2

cir2 = ResistorGrid(4)
cir2.connect(0,1,2)
cir2.connect(1,3,0)
cir2.connect(0,2,1)
cir2.connect(2,3,0)
cir2.connect(1,2,0)
cir2.terminates_at(0,3)

print("cir2:\n",cir2.calculate(),cir2.obtain_equivalent())



#3 Grid


cir3 = ResistorGrid(16)
node_no = lambda x, y: x+y*4

for n in range(4):
    for m in range(4):
        if m+1 < 4:
            cir3.connect(node_no(n,m),node_no(n,m+1),1.0,ignore_repeated=True)
        if m-1 > -1:
            cir3.connect(node_no(n,m),node_no(n,m-1),1.0,ignore_repeated=True)
        if n+1 < 4:
            cir3.connect(node_no(n,m),node_no(n+1,m),1.0,ignore_repeated=True)
        if n-1 > -1:
            cir3.connect(node_no(n,m),node_no(n-1,m),1.0,ignore_repeated=True)


cir3.terminates_at(12,3)


print("cir3:\n",cir3.calculate(),cir3.obtain_equivalent())




#4

cir4 =  ResistorGrid(5)


cir4.connect(0,1,0,1)
cir4.connect(0,2,0,2)
cir4.connect(0,3,0,3)
cir4.connect(1,3,1)
cir4.connect(3,2,2)
cir4.connect(2,4,2)
cir4.connect(4,1,1)
cir4.is_closed()

print(cir4.calculate())

#5

cir3 = ResistorGrid(5)
cir3.connect(0,1,1)
cir3.connect(0,1,0)
cir3.connect(0,1,0)
cir3.connect(1,2,2)
cir3.connect(1,2,0)
cir3.connect(2,3,0)
cir3.connect(3,4,7)
cir3.connect(3,4,5)
cir3.connect(4,0,3,1)
cir3.connect(4,0,1,2)
cir3.is_closed()




#6

cir6 = ResistorGrid(2)
cir6.connect(0,1,constant_current=-2e-3,)
cir6.connect(0,1,1000)
cir6.connect(0,1,1000,-10)
cir6.terminates_at(0,1)
cir6.calculate()
print(cir6.obtain_equivalent())

#7

cir7 = ResistorGrid(4)
cir7.connect(0,1,1000,2)
cir7.connect(1,2,1500)
cir7.connect(1,2,constant_current=-4e-3)
cir7.connect(2,3,500)
cir7.connect(3,0,2000)
cir7.connect(3,0,constant_current=-1e-3)
cir7.is_closed()
cir7.calculate()
print(cir7.obtain_currents())



#9


cir9 =  ResistorGrid(3)
cir9.connect(0,1,capacitance=1,C_initial_Q=3)
cir9.connect(1,2,capacitance=4,C_initial_Q=-5)
cir9.connect(2,0,3,3)
cir9.is_closed()

cir9.calculate()
print(cir9.potentials,cir9.obtain_charges())


#10

cir10 = ResistorGrid(2)

cir10.connect(0,1,constant_current=1)
cir10.connect(0,1)
cir10.is_closed()

print(cir10.calculate())

print(cir10.obtain_currents())


#11

cir11 =ResistorGrid(8)
a = cir11.connect

a(0,1,1)
a(1,2,1)
a(2,3,1)
a(3,0,2)
a(3,0,2)
a(1,6,1)
a(6,7)
a(7,2)
a(6,7,infinite_repetend=(1,6,7,2))
a(3,4)
a(4,5)
a(5,0)
a(4,5,infinite_repetend=(3,4,5,0))

cir11.terminates_at(0,2)
print(cir11.calculate())


#12

cir12 = ResistorGrid(8)

a= cir12.connect


a(1,0,0,16)
a(1,2,1)
a(2,3,0,12)
a(3,0,capacitance=1)
a(0,5,1)
a(1,6,capacitance=1)
a(2,7,1)
a(3,4,capacitance=1)
a(4,5,1)
a(5,6,0,-8)
a(6,7,capacitance=1)
a(7,4,0,4)

cir12.is_closed()

print(cir12.calculate())
print(cir12.conductances)
print(cir12.obtain_charges(),cir12.obtain_currents())