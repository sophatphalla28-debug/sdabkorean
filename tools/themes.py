P={
'1n':dict(bg='#0b1526',card='#14233b',ink='#f6f9ff',muted='#bccae2',line='#2b4063',accent='#f5c451',ai='#1f1700',soft='#23385a',blue='#82c4ff',edge='#4f6fa3',hl='#ff8a8d',logo='#f5c451'),
'1d':dict(bg='#edf3fc',card='#ffffff',ink='#10213b',muted='#465a7a',line='#cbd9ee',accent='#1a4c9c',ai='#ffffff',soft='#dbe7fa',blue='#1858c9',edge='#8fabd6',hl='#c2262c',logo='#1a4c9c'),
'2n':dict(bg='#0b1a14',card='#13291f',ink='#f3faf5',muted='#b9d0c3',line='#28483a',accent='#62dba6',ai='#04241a',soft='#1d3e2f',blue='#8ac2ff',edge='#3f7d61',hl='#ff8a8d',logo='#f0bd4f'),
'2d':dict(bg='#ecf6f0',card='#ffffff',ink='#0f281d',muted='#436153',line='#c8dfd2',accent='#0b6b45',ai='#ffffff',soft='#d6eee1',blue='#1858c9',edge='#86b79f',hl='#c2262c',logo='#0b6b45'),
'3n':dict(bg='#171029',card='#241a3d',ink='#faf7ff',muted='#cdc1e6',line='#3f3163',accent='#cfaeff',ai='#1f0f3d',soft='#37295b',blue='#8ac2ff',edge='#7459a8',hl='#ff8f9a',logo='#f0bd4f'),
'3d':dict(bg='#f5f0fc',card='#ffffff',ink='#22153d',muted='#5d4d7c',line='#dccff0',accent='#5f34a8',ai='#ffffff',soft='#e9ddfa',blue='#1858c9',edge='#b199da',hl='#c2262c',logo='#5f34a8')}
# the theme in use since 2027-01-02: dark gray with white, like the user's second photo; gold stays in the logo and the Khmer pattern
P['n']=dict(bg='#191919',card='#242424',ink='#f4f4f4',muted='#bdbdbd',line='#3a3a3a',accent='#f0f0f0',ai='#191919',soft='#383838',blue='#86bfff',edge='#555555',hl='#ff8a8d',logo='#f0b43c')
P['d']=dict(bg='#f5f5f4',card='#ffffff',ink='#1a1a1a',muted='#565656',line='#dcdcda',accent='#1f1f1f',ai='#ffffff',soft='#e7e7e5',blue='#1858c9',edge='#b5b5b2',hl='#c2262c',logo='#9a6512')
def L(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];c=[x/12.92 if x<=.03928 else((x+.055)/1.055)**2.4 for x in c];return .2126*c[0]+.7152*c[1]+.0722*c[2]
def C(a,b):
    a,b=sorted((L(a),L(b)),reverse=True);return (a+.05)/(b+.05)
if __name__=='__main__':
    cur=dict(bg='#16110c',card='#221a12',ink='#f3e6cf',muted='#bba585',accent='#e0b04a',ai='#2a1a05',soft='#3a2c17',blue='#7fb0ff',hl='#e5484d')
    for k,p in [('now',cur)]+list(P.items()):
        print(k,{n:round(C(p[a],p[b]),1) for n,a,b in(('text','ink','card'),('small','muted','bg'),('small/card','muted','card'),('button','ai','accent'),('gold','accent','bg'),('label','accent','soft'),('red','hl','card'),('blue','blue','card'),('blue/soft','blue','soft'),('red/soft','hl','soft'))})
