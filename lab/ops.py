from math import floor,ceil
def queue(rate,mode=0,vol=10000,staff=100,hours=8,util=80,time=10,days=30,opening=0,sla=1):
    fifo=[[0,opening]] if opening else []
    log=[]
    for t in range(1,days+1):
        shock=5<=t<=14
        surge=shock and mode in (1,5)
        low=shock and mode in (2,5)
        slow=shock and mode in (3,5)
        miss=shock and mode in (4,5)
        holiday=mode==6 and t==7
        incoming=floor(vol*(1.3 if surge else 1)*(.05+.95*rate if miss else rate)+.5)
        capacity=0 if holiday else floor(floor(staff*(.8 if low else 1))*hours*60*util/100/(time*(1.5 if slow else 1)))
        fifo.append([t,incoming])
        left=capacity
        while fifo and left>=fifo[0][1]:
            left-=fifo.pop(0)[1]
        if fifo:
            fifo[0][1]-=left
            left=0
        log.append([t,incoming,capacity,capacity-left,sum(y for x,y in fifo),sum(y for x,y in fifo if t-x+1>=sla)])
    return log

def econ(v,decline=.3,yieldpct=14,funding=5,other=1,lgd=100,wage=12,time=10):
    a,m=v['A'],v['M']
    ead=a[2]+(1-decline)*m[2]
    loss=(a[3]+(1-decline)*m[3])*lgd/100
    cost=m[0]*time/60*wage
    return [a[0]+m[0]*(1-decline),ead,loss,cost,ead*(yieldpct-funding-other)/100-loss-cost]

