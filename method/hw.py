"""Every computer the page knows: memory, memory speed (GB/s, makers' specs), and which measured names are pooled under one plain name."""
from names2 import WMEM
PC = {  # card: (memory GB, memory speed)
'RTX 5090':(32,1792),'RTX 5080':(16,960),'RTX 5070 Ti':(16,896),'RTX 5070':(12,672),'RTX 5060 Ti':(16,448),'RTX 5060':(8,448),'RTX 5050':(8,320),
'RTX 4090':(24,1008),'RTX 4090 D':(24,1008),'RTX 4080 Super':(16,736),'RTX 4080':(16,717),'RTX 4070 Ti Super':(16,672),'RTX 4070 Ti':(12,504),'RTX 4070 Super':(12,504),'RTX 4070':(12,504),'RTX 4060 Ti':(16,288),'RTX 4060':(8,272),
'RTX 3090 Ti':(24,1008),'RTX 3090':(24,936),'RTX 3080 Ti':(12,912),'RTX 3080':(10,760),'RTX 3070 Ti':(8,608),'RTX 3070':(8,448),'RTX 3060 Ti':(8,448),'RTX 3060':(12,360),'RTX 3050':(8,224),
'RTX 2080 Ti':(11,616),'RTX 2080 Super':(8,496),'RTX 2080':(8,448),'RTX 2070 Super':(8,448),'RTX 2070':(8,448),'RTX 2060 Super':(8,448),'RTX 2060':(6,336),
'GTX 1660 Ti':(6,288),'GTX 1660 Super':(6,336),'GTX 1660':(6,192),'GTX 1650 Super':(4,192),'GTX 1650':(4,128),'GTX 1080 Ti':(11,484),'GTX 1080':(8,320),'GTX 1070 Ti':(8,256),'GTX 1070':(8,256),'GTX 1060':(6,192),'GTX 1050 Ti':(4,112),
'RX 9070 XT':(16,640),'RX 9070':(16,640),'RX 9060 XT':(16,320),'RX 7900 XTX':(24,960),'RX 7900 XT':(20,800),'RX 7900 GRE':(16,576),'RX 7800 XT':(16,624),'RX 7700 XT':(12,432),'RX 7600 XT':(16,288),'RX 7600':(8,288),
'RX 6950 XT':(16,576),'RX 6900 XT':(16,512),'RX 6800 XT':(16,512),'RX 6800':(16,512),'RX 6750 XT':(12,432),'RX 6700 XT':(12,384),'RX 6650 XT':(8,280),'RX 6600 XT':(8,256),'RX 6600':(8,224),'RX 6500 XT':(4,144),
'RX 5700 XT':(8,448),'RX 5700':(8,448),'RX 5600 XT':(6,288),'RX Vega 64':(8,484),'RX 590':(8,256),'RX 580':(8,256),'RX 570':(4,224),'RX 480':(8,256),'RX 470':(4,211),'RX 550':(4,112),
'Arc B580':(12,456),'Arc B570':(10,380),'Arc A770':(16,560),'Arc A750':(8,512),'Arc A580':(8,512),'Arc A380':(6,186)}
LAP = {'RTX 5090 Laptop':(24,896),'RTX 5080 Laptop':(16,896),'RTX 5070 Ti Laptop':(12,672),'RTX 5070 Laptop':(8,448),'RTX 5060 Laptop':(8,448),'RTX 5050 Laptop':(8,448),'RTX 4090 Laptop':(16,576),'RTX 4080 Laptop':(12,432),'RTX 4070 Laptop':(8,256),'RTX 4060 Laptop':(8,256),'RTX 4050 Laptop':(6,192),'RTX 3080 Ti Laptop':(16,512),'RTX 3080 Laptop':(8,448),'RTX 3070 Ti Laptop':(8,448),'RTX 3070 Laptop':(8,448),'RTX 3060 Laptop':(6,336),'RTX 3050 Ti Laptop':(4,192),'RTX 3050 Laptop':(4,192),'RTX 2070 Laptop':(8,448),'RTX 2060 Laptop':(6,336),'GTX 1660 Ti Laptop':(6,288),'GTX 1650 Laptop':(4,128),'RX 7600M':(8,256),'RX 6800M':(12,384),'RX 6600M':(8,224)}
MACS = {'M1':68,'M1 Pro':200,'M1 Max':400,'M1 Ultra':800,'M2':100,'M2 Pro':200,'M2 Max':400,'M2 Ultra':800,'M3':100,'M3 Pro':150,'M3 Max':400,'M3 Ultra':819,'M4':120,'M4 Pro':273,'M4 Max':546,'M5':154,'M5 Pro':307,'M5 Max':614,'M5 Ultra':1228,'M6':170}
MINI = {'NVIDIA DGX Spark':273,'AMD Ryzen AI Max+ (Radeon 8060S)':256,'AMD Ryzen AI Max+ 495 (Radeon 8065S)':273,'NVIDIA RTX Spark N1X':300}
BUILT = {'Intel Arc B390 (built in)':153,'Intel Arc 140V (built in)':136,'Intel Arc 140T (built in)':120,'Radeon 890M (built in)':120,'Radeon 880M (built in)':120,'Radeon 860M (built in)':120,'Radeon 840M (built in)':102,'Radeon 780M (built in)':102,'Radeon 760M (built in)':90,'Radeon 680M (built in)':90,'Radeon 660M (built in)':77}
CPU = {'Intel Core Ultra laptop':100,'AMD Ryzen laptop':90,'Intel laptop, Iris Xe':51,'Ryzen 9 9950X, no card':90,'Old PC, Core i5-6500T':34,'Mini PC, Intel N150':38}
POOL = {'Intel Core Ultra 5 125U (processor only)':'Intel Core Ultra laptop','Core Ultra 9 285H (processor only)':'Intel Core Ultra laptop','Intel Core Ultra 7 365 (processor only)':'Intel Core Ultra laptop','Intel Core Ultra 7 366H (processor only)':'Intel Core Ultra laptop','Intel Core Ultra X7 368H (processor only)':'Intel Core Ultra laptop',
'AMD Ryzen 7 5700U (processor only)':'AMD Ryzen laptop','AMD Ryzen AI 7 PRO 450 (processor only)':'AMD Ryzen laptop','AMD Ryzen AI 9 HX 370 (processor only)':'AMD Ryzen laptop','Ryzen 7 8845H (processor only)':'AMD Ryzen laptop','Ryzen 7 7735Hs (processor only)':'AMD Ryzen laptop',
'Intel laptop (processor only)':'Intel laptop, Iris Xe','Ryzen 9 9950X (processor only)':'Ryzen 9 9950X, no card','Core I5 6500T (processor only)':'Old PC, Core i5-6500T','N150 (processor only)':'Mini PC, Intel N150','iphone 17 pro':'iPhone 17 Pro','galaxy sm s942q':'Galaxy S26','Snapdragon X2 (Adreno X2-90)':'Snapdragon X2 laptop'}
PHONE = {'iPhone 17 Pro':77,'Galaxy S26':85}
WSC = ['RTX PRO 6000','RTX PRO 5000','RTX PRO 4500','RTX PRO 4000','RTX 6000 Ada','RTX A6000','RTX A5000','RTX A4500','RTX A4000','Quadro RTX 8000','TITAN RTX','Tesla V100 32 GB','Tesla P100','Tesla P40','Tesla T4','NVIDIA L4','Arc Pro B70','Arc Pro B60','Arc Pro B50','Radeon AI PRO R9700','Instinct MI50']
# several equal cards in one PC, and computers linked by cable: (how many, base)
RIG = [(2,'RTX 3090'),(4,'RTX 3090'),(6,'RTX 3090'),(8,'RTX 3090'),(2,'RTX 4090'),(4,'RTX 4090'),(2,'RTX 5090'),(4,'RTX 5090'),(2,'RTX 5080'),(2,'RTX 5070 Ti'),(2,'RTX 5060 Ti'),(2,'RTX 4060 Ti'),(2,'RTX 3060'),(2,'RX 7900 XTX'),(2,'RX 9070 XT'),
(2,'RTX PRO 6000'),(4,'RTX PRO 6000'),(2,'Arc Pro B70'),(4,'Arc Pro B70'),(2,'Radeon AI PRO R9700'),(4,'Tesla P40'),(2,'Tesla V100 32 GB')]
LINK = [(2,'NVIDIA DGX Spark'),(4,'NVIDIA DGX Spark'),(2,'Apple M5 Ultra'),(4,'Apple M5 Ultra'),(2,'Apple M3 Ultra'),(4,'Apple M3 Ultra'),(4,'Apple M4 Pro'),(2,'AMD Ryzen AI Max+ (Radeon 8060S)')]
KIND = {}; MEM = {}; BWS = {}
for n,(v,b) in PC.items(): KIND[n]='PC card'; MEM[n]=v; BWS[n]=b
for n,(v,b) in LAP.items(): KIND[n]='laptop'; MEM[n]=v; BWS[n]=b
for n,b in MACS.items(): KIND['Apple '+n]='Mac'; BWS['Apple '+n]=b
for n,b in MINI.items(): KIND[n]='mini PC'; BWS[n]=b
for n,b in BUILT.items(): KIND[n]='built-in graphics'; BWS[n]=b
for n,b in CPU.items(): KIND[n]='no graphics card'; BWS[n]=b
KIND['Snapdragon X2 laptop']='no graphics card'; BWS['Snapdragon X2 laptop']=228
for n,b in PHONE.items(): KIND[n]='phone'; BWS[n]=b
for n in WSC: KIND[n]='workstation card'; MEM[n],BWS[n]=WMEM[n]
for c,b in RIG: n=f'{c}x {b}'; KIND[n]='several cards'; MEM[n]=c*MEM[b]; BWS[n]=BWS[b]
for c,b in LINK: n=f'{c}x {b}'; KIND[n]='linked computers'; BWS[n]=BWS[b]
CNT = {f'{c}x {b}':(c,b) for c,b in RIG+LINK}
if __name__=='__main__': print(len(KIND)); import collections; print(collections.Counter(KIND.values()))
