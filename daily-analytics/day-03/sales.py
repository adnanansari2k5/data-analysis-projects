"""Day 03 | Amazon-style marketplace simulation, no company records."""
import random
import csv
import matplotlib.pyplot as plt

def orders():
    rng = random.Random(317)
    for i in range(1200):
        category, price, risk = rng.choice([
            ('Electronics', 3000, .18), ('Home', 2700, .05), ('Books', 600, .03)])
        yield i+1, category, rng.randint(price//2, price*3//2), rng.random() < risk

def totals(rows):
    data = {}
    for _, category, amount, returned in rows:
        values = data.setdefault(category, [0, 0])
        values[0] += amount
        if not returned:
            values[1] += amount
    return data

if __name__ == '__main__':
    rows = list(orders())
    assert len(set(r[0] for r in rows)) == len(rows) == 1200
    assert totals([(1,'A',100,True),(2,'A',30,False)]) == {'A':[130,30]}
    data = totals(rows)
    assert sum(g-n for g,n in data.values()) == sum(r[2] for r in rows if r[3])
    with open('orders.csv','w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['id','category','amount_inr','returned'])
        writer.writerows(rows)
    fig, ax = plt.subplots(figsize=(10,5))
    fig.subplots_adjust(left=.16,right=.84,top=.71,bottom=.18)
    for i,(name,(gross,net)) in enumerate(sorted(data.items(),key=lambda x:x[1][0])):
        print(name,gross,net,round(100*(1-net/gross),2))
        ax.barh(i,net,color='#007669',height=.52)
        ax.barh(i,gross-net,left=net,color='#ee9952',height=.52)
        ax.text(net/2,i,f'{net:,}',ha='center',va='center',color='white',weight='bold')
        ax.text(gross+15000,i,f'{gross:,}',va='center')
        ax.text(-15000,i,name,ha='right',va='center')
    ax.set_axis_off()
    fig.text(.06,.86,'How much sales value survived returns?',size=22,weight='bold')
    fig.text(.06,.77,'Retained sales',color='#007669',weight='bold')
    fig.text(.25,.77,'+  Refunds',color='#ab5100',weight='bold')
    fig.text(.40,.77,'=  Gross sales (INR)',weight='bold')
    fig.text(.06,.07,'DAY 03    /    Amazon-style marketplace    /    1,200 synthetic orders    /    Full refunds only')
    fig.savefig('dashboard.png',dpi=170)
