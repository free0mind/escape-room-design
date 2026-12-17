from portable import *
P=D['04']
for f in list((P/'手持与替件').glob('*.blend'))+[P/'演出换件台_02.blend']:pack(f)
