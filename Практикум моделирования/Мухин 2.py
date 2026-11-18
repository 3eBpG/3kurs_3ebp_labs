import math
import matplotlib.pyplot as plt
a=input("введите R m r k w через пробел").split(" ")
R=a[0]
m=a[1]
r=a[2]
k=a[3]
w=a[4]
yo,vo=input("введите y0 v0").split(" ")
dt,Tk=input("введите dt Tk=").split(" ")
v=vo
y=yo
t=0
ta=[]
ya=[]
while True:
    dv=((R/m)*cos(w*t)- r/m*v-k/m*y)*dt
    dy=v*dt
    v=v+dv
    y=y+dy
    ta.append(t)
    ya.append(y)
    if t<=Tk:
        t+=dt
    else:
        print("exit cycle somehow")
        break
plt.plot(ta, ya)
 
plt.show()
