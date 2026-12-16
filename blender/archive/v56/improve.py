p='v56/build.py'
s=open(p).read().replace('a=-.94+1.88*u;q=V((7.9-3.25*cos(a),19.55+3.25*sin(a),-2.53-.44*sin(pi*u)));target=V((7.88,19.55,-3.03));lens=35','a=.15+.78*u;q=V((7.9-3.52*cos(a),19.55+3.12*sin(a),-2.37-.59*sin(.64*pi*u)));target=V((7.88,19.55,-3.08));lens=32').replace('target=V((9.8-12*u**4,36.6+21*u**4,6.2+3*u));lens=21','a=.36+1.13*exp(-((u-.51)/.258)**2)-.69*u**3;target=q+V((sin(a),cos(a),.26+.13*sin(pi*u)));lens=19')
open(p,'w').write(s)
